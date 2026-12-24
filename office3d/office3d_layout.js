/* D-205: Share the preview's placement data, keep the live role and mover. */
import * as THREE from "three";
import { applyPose, makeMover, targetFor, DESK_H, HIP_STAND, SEAT_Y, SEAT_BACK, TYPE_EL } from "./office3d_anim.js";

// D-248: roles whose rigid GLB gets an in-memory skeleton.
export const SKINNED_ROLES = new Set(["BUILDER"]);
export const MAX_VERTICES = 200000;
const X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1);
const smooth = (a, b, v) => THREE.MathUtils.smoothstep(v, a, b);

/* Reads every mesh in the space of `space`. Returns null when the model cannot be skinned. */
function readMeshes(actor, space) {
  space.updateWorldMatrix(true, true);
  const inverse = space.matrixWorld.clone().invert();
  const parts = [], box = new THREE.Box3(), v = new THREE.Vector3();
  let count = 0;
  actor.traverse((node) => {
    if (!node.isMesh) return;
    const { position, normal } = node.geometry.attributes;
    count += position?.count ?? 0;
    if (count <= MAX_VERTICES) parts.push({ node, source: position, normal, matrix: inverse.clone().multiply(node.matrixWorld) });
  });
  if (!count || count > MAX_VERTICES) return null;
  for (const part of parts) {
    if (!part.source) return null;
    part.points = new Float32Array(part.source.count * 3);
    for (let i = 0; i < part.source.count; i++) {
      v.fromBufferAttribute(part.source, i).applyMatrix4(part.matrix);
      if (!Number.isFinite(v.x + v.y + v.z)) return null;
      box.expandByPoint(v);
      v.toArray(part.points, i * 3);
    }
  }
  const height = box.max.y - box.min.y;
  if (height < 1.2 || height > 2.3 || Math.abs(box.min.y) > 0.05) return null;
  return { parts, height, floor: box.min.y, center: (box.min.x + box.max.x) / 2 };
}

/* The outermost points on one side between hip and shoulder locate the hand; its centre is the mean of the points around them. */
function findHand({ parts, height: h, floor, center }, side) {
  const found = [];
  for (const { points } of parts)
    for (let i = 0; i < points.length; i += 3) {
      const x = (points[i] - center) * side, y = (points[i + 1] - floor) / h;
      if (x > 0.1 * h && y > 0.36 && y < 0.86) found.push([x, points[i + 1], points[i + 2]]);
    }
  if (found.length < 8) return null;
  found.sort((a, b) => b[0] - a[0]);
  const tip = found.slice(0, Math.max(4, Math.ceil(found.length * 0.03)));
  const mean = (list) => [0, 1, 2].map((k) => list.reduce((sum, p) => sum + p[k], 0) / list.length);
  const at = mean(tip);
  const near = found.filter((p) => Math.hypot(p[0] - at[0], p[1] - at[1], p[2] - at[2]) < 0.04 * h);
  const [x, y, z] = mean(near.length ? near : tip);
  return new THREE.Vector3(center + x * side, y, z);
}

// D-256: along the arm (shoulder 0, hand 1) each bone takes over from the previous one. The two groups meet at the elbow.
const KNOTS = [0.12, 0.27, 0.42, 0.62, 0.76, 0.88], SLICES = 24;

/* Below the armpit the empty space between sleeve and shirt separates them. Per height slice: distance from the arm line to the
   middle of that space. Slices without one (above the armpit) reuse the nearest value; null when the model has no space at all. */
function sleeveEdges({ parts, height: h, center }, side, arm) {
  const { shoulder, hand } = arm, top = shoulder.y, span = top - hand.y, slices = Array.from({ length: SLICES }, () => []);
  if (!(span > 1e-6)) return null;
  for (const { points } of parts)
    for (let i = 0; i < points.length; i += 3) {
      const t = (top - points[i + 1]) / span, ax = (points[i] - center) * side;
      if (ax > 0 && t >= 0 && t < 1) slices[Math.floor(t * SLICES)].push(Math.abs(shoulder.x - center) + t * (Math.abs(hand.x - center) - Math.abs(shoulder.x - center)) - ax);
    }
  const edges = slices.map((list) => {
    const inner = list.filter((d) => d > 0.012 * h && d < 0.13 * h).sort((a, b) => a - b);
    let best = 0.01 * h, at = null;
    for (let i = 1; i < inner.length; i++) if (inner[i] - inner[i - 1] > best) { best = inner[i] - inner[i - 1]; at = (inner[i] + inner[i - 1]) / 2; }
    return at;
  });
  const open = edges.map((d, i) => d === null ? -1 : i).filter((i) => i >= 0);
  if (!open.length) return null;
  // The further a slice is from open space, the wider the blend, so the armpit stretches over many vertices instead of one row.
  return edges.map((_, i) => {
    const near = open.reduce((a, b) => Math.abs(b - i) < Math.abs(a - i) ? b : a);
    return { d: edges[near], half: Math.min(0.045, 0.002 + 0.024 * Math.abs(near - i)) * h };
  });
}

function weigh(weights, x, y, joints, h) {
  const { hip, knee, arms, center, floor } = joints;
  const side = x < center ? 0 : 1, arm = arms[side], ax = Math.abs(x - center);
  const line = Math.abs(arm.shoulder.x - center) + THREE.MathUtils.clamp(
    (arm.shoulder.y - y) / Math.max(0.05 * h, arm.shoulder.y - arm.hand.y), 0, 1.2) *
    (Math.abs(arm.hand.x - center) - Math.abs(arm.shoulder.x - center));
  let from = 0.055 * h, to = 0.03 * h;
  if (arm.edges) {
    const at = THREE.MathUtils.clamp((arm.shoulder.y - y) / (arm.shoulder.y - arm.hand.y) * SLICES - 0.5, 0, SLICES - 1), i = Math.floor(at);
    const a = arm.edges[i], b = arm.edges[Math.min(i + 1, SLICES - 1)], edge = THREE.MathUtils.lerp(a.d, b.d, at - i);
    const half = THREE.MathUtils.lerp(a.half, b.half, at - i);
    from = edge + half; to = edge - half;
  }
  const inArm = smooth(line - from, line - to, ax) *
    smooth(arm.hand.y - 0.12 * h, arm.hand.y - 0.09 * h, y) * (1 - smooth(arm.shoulder.y + 0.03 * h, arm.shoulder.y + 0.06 * h, y));
  const along = (Math.hypot(x - arm.shoulder.x, y - arm.shoulder.y)) / arm.shoulder.distanceTo(arm.hand);
  const leg = 1 - smooth(hip - 0.05 * h, hip + 0.03 * h, y), rest = 1 - inArm;
  const shin = 1 - smooth(knee - 0.035 * h, knee + 0.035 * h, y);
  const right = smooth(center - 0.02 * h, center + 0.02 * h, x);
  const chest = smooth(hip, hip + 0.1 * h, y);
  weights.fill(0);
  weights[0] = rest * (1 - leg) * (1 - chest);
  weights[1] = rest * (1 - leg) * chest;
  weights[2] = rest * leg * (1 - right) * (1 - shin);
  weights[3] = rest * leg * (1 - right) * shin;
  weights[4] = rest * leg * right * (1 - shin);
  weights[5] = rest * leg * right * shin;
  let k = 0;
  while (k < 5 && along > KNOTS[k + 1]) k++;
  const next = k < 5 ? smooth(KNOTS[k], KNOTS[k + 1], along) : 0, first = 6 + side * 6;
  weights[first + k] = inArm * (1 - next);
  if (k < 5) weights[first + k + 1] = inArm * next;
}

/* Builds a skeleton for a rigid standing GLB. Nothing in the scene changes unless it returns a result. */
export function buildSkin(actor, rig) {
  const body = readMeshes(actor, rig.group);
  if (!body) return null;
  const { height: h, floor, center } = body;
  const hip = floor + 0.52 * h, knee = floor + 0.28 * h;
  const hands = [-1, 1].map((side) => findHand(body, side));
  if (!hands[0] || !hands[1]) return null;
  const arms = hands.map((hand, i) => ({ hand, shoulder: new THREE.Vector3(center + (i ? 1 : -1) * 0.115 * h, floor + 0.81 * h, hand.z * 0.3) }));
  if (arms.some((arm) => arm.shoulder.distanceTo(arm.hand) < 0.2 * h)) return null;
  arms.forEach((arm, i) => {
    arm.elbow = arm.shoulder.clone().lerp(arm.hand, 0.53);
    arm.axis = arm.hand.clone().sub(arm.shoulder).normalize();
    arm.edges = sleeveEdges(body, i ? 1 : -1, arm);
  });

  const bone = (parent, x, y, z) => {
    const b = new THREE.Bone();
    b.userData.at = new THREE.Vector3(x, y, z);
    b.position.copy(b.userData.at).sub(parent?.userData.at ?? new THREE.Vector3());
    parent?.add(b);
    return b;
  };
  const hips = bone(null, center, hip, 0), torso = bone(hips, center, hip, 0);
  const legs = [-1, 1].map((side) => {
    const thigh = bone(hips, center + side * 0.055 * h, hip, 0);
    return [thigh, bone(thigh, center + side * 0.055 * h, knee, 0)];
  });
  const limbs = arms.map(({ shoulder, elbow }) => {
    // The extra bones only roll around the arm, so a turned palm is spread over the whole sleeve.
    const upper = bone(torso, ...shoulder.toArray()), fore = bone(upper, ...elbow.toArray());
    const roll = (parent) => bone(parent, ...parent.userData.at.toArray());
    return [upper, roll(upper), roll(upper), fore, roll(fore), roll(fore)];
  });
  const bones = [hips, torso, ...legs.flat(), ...limbs.flat()];
  const joints = { hip, knee, arms, center, floor }, weights = new Float32Array(bones.length);

  const avatar = new THREE.Group(), meshes = [];
  avatar.userData = { ...actor.userData };
  for (const { node, normal, matrix, points } of body.parts) {
    const geometry = node.geometry.clone();
    geometry.morphAttributes = {};
    geometry.setAttribute("position", new THREE.BufferAttribute(points, 3));
    if (normal) {
      const turned = new Float32Array(normal.count * 3), n = new THREE.Vector3();
      const turn = new THREE.Matrix3().getNormalMatrix(matrix);
      for (let i = 0; i < normal.count; i++) n.fromBufferAttribute(normal, i).applyMatrix3(turn).normalize().toArray(turned, i * 3);
      geometry.setAttribute("normal", new THREE.BufferAttribute(turned, 3));
    }
    const count = points.length / 3, index = new Uint16Array(count * 4), weight = new Float32Array(count * 4);
    for (let i = 0; i < count; i++) {
      weigh(weights, points[i * 3], points[i * 3 + 1], joints, h);
      const top = [...weights.keys()].sort((a, b) => weights[b] - weights[a]).slice(0, 4);
      const total = top.reduce((sum, k) => sum + weights[k], 0);
      if (!Number.isFinite(total) || total < 1e-6) return null;
      top.forEach((k, j) => { index[i * 4 + j] = k; weight[i * 4 + j] = weights[k] / total; });
    }
    geometry.setAttribute("skinIndex", new THREE.BufferAttribute(index, 4));
    geometry.setAttribute("skinWeight", new THREE.BufferAttribute(weight, 4));
    geometry.boundingBox = null;
    geometry.boundingSphere = null;
    const mesh = new THREE.SkinnedMesh(geometry, node.material);
    mesh.name = node.name;
    mesh.castShadow = node.castShadow;
    mesh.receiveShadow = node.receiveShadow;
    mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(center, floor + h / 2, 0), h);
    meshes.push(mesh);
    avatar.add(mesh);
  }

  // Bind while detached: both trees are in group space, and a failure here leaves the scene untouched.
  avatar.updateMatrixWorld(true);
  hips.updateMatrixWorld(true);
  const skeleton = new THREE.Skeleton(bones);
  for (const mesh of meshes) mesh.bind(skeleton);
  rig.group.remove(actor);
  rig.group.add(avatar, hips);
  rig.group.updateWorldMatrix(true, true);
  return { avatar, meshes, bones, sync: () => syncSkin(rig, avatar, { hips, torso, legs, limbs, arms, hip, knee }) };
}

const Q = () => new THREE.Quaternion();

/* Copies the live rig pose (D-223) onto the bones. The seated hip drops to knee height, so the feet stay down. */
function syncSkin(rig, avatar, { hips, torso, legs, limbs, arms, hip, knee }) {
  const sit = THREE.MathUtils.clamp((HIP_STAND - rig.hips.position.y) / (HIP_STAND - SEAT_Y), 0, 1);
  const walking = rig.mover.t < 1 && !rig.mover.waitStand;
  // A walking body is upright; without this, arriving after a seated state would replay the sit-to-stand blend.
  if (walking) rig.mover.posePrev = "stand";
  avatar.position.y = 0;
  hips.position.y = walking ? hip + rig.hips.position.y - HIP_STAND : hip - sit * (hip - knee);
  torso.rotation.set(rig.torso.rotation.x, 0, rig.torso.rotation.z);
  legs[0][0].rotation.x = rig.thighL.rotation.x; legs[0][1].rotation.x = rig.kneeL.rotation.x;
  legs[1][0].rotation.x = rig.thighR.rotation.x; legs[1][1].rotation.x = rig.kneeR.rotation.x;
  const typing = !walking && rig.state === "IN_PROGRESS" && rig.mover.pose === "sit" ? sit : 0;
  [[rig.shoulderL, rig.elbowL], [rig.shoulderR, rig.elbowR]].forEach(([shoulder, elbow], i) => {
    const [upper, , , fore] = limbs[i], arm = arms[i];
    const out = i ? 1 : -1, hang = Math.atan2((arm.hand.x - arm.shoulder.x) * out, arm.shoulder.y - arm.hand.y);
    // The models stand with spread arms: let them hang, then swing.
    upper.quaternion.setFromAxisAngle(X, typing ? 0 : shoulder.rotation.x)
      .multiply(Q().setFromAxisAngle(Z, -out * Math.max(0, hang - 0.16)));
    fore.quaternion.setFromAxisAngle(X, typing ? 0 : elbow.rotation.x);
    for (const k of [1, 2, 4, 5]) limbs[i][k].quaternion.identity();
    if (!typing) return;
    const a = arm.elbow.clone().sub(arm.shoulder), b = arm.hand.clone().sub(arm.elbow), la = a.length(), lb = b.length();
    const seatDrop = hip - knee, tap = (elbow.rotation.x - TYPE_EL * typing) * 0.12;
    const goal = new THREE.Vector3(hips.userData.at.x + (i ? 0.13 : -0.13), DESK_H + 0.06 - tap + seatDrop, SEAT_BACK - 0.08).sub(arm.shoulder);
    const reach = THREE.MathUtils.clamp(goal.length(), Math.abs(la - lb) + 1e-3, la + lb - 1e-3), dir = goal.clone().normalize();
    // The elbow points outward and slightly down, which keeps the forearm above the desk top.
    const pole = new THREE.Vector3(out * 0.9, -0.44, 0), down = pole.addScaledVector(dir, -pole.dot(dir)).normalize();
    const cos = (la * la + reach * reach - lb * lb) / (2 * la * reach), sin = Math.sqrt(Math.max(0, 1 - cos * cos));
    const upperDir = dir.clone().multiplyScalar(cos).addScaledVector(down, sin);
    const foreDir = dir.clone().multiplyScalar(reach).addScaledVector(upperDir, -la).normalize();
    // The elbow only bends. The palm (forward at rest) turns down through the thumb-up side, a fifth of the way per bone.
    const q1 = Q().setFromUnitVectors(a.normalize(), upperDir), bend = Q().setFromUnitVectors(b.normalize(), foreDir.clone().applyQuaternion(q1.clone().invert()));
    const palm = Z.clone().applyQuaternion(bend).applyQuaternion(q1).projectOnPlane(foreDir).normalize();
    const floorward = new THREE.Vector3(0, -1, 0).projectOnPlane(foreDir).normalize();
    const twist = Math.atan2(palm.clone().cross(floorward).dot(foreDir), palm.dot(floorward)) * out;
    const turn = (twist < -Math.PI / 2 ? twist + 2 * Math.PI : twist) * out * typing;
    upper.quaternion.slerp(q1, typing);
    fore.quaternion.slerp(bend, typing);
    const roll = (share) => Q().setFromAxisAngle(arm.axis, turn * share);
    fore.quaternion.multiply(roll(0.6));
    [[1, 0.2], [2, 0.4], [4, 0.2], [5, 0.4]].forEach(([k, share]) => limbs[i][k].quaternion.copy(roll(share)));
  });
}

export function bindActor(actor, rig, slot, seatShift = 0) {
  rig.seatShift = seatShift;
  const { x, z } = actor.position;
  rig.station = { x, z, pose: "stand", face: actor.rotation.y };
  actor.position.set(0, 0, 0);
  actor.rotation.y = 0;
  rig.targets = [];
  actor.traverse((node) => {
    if (!node.isMesh) return;
    node.userData.role = rig.role;
    rig.targets.push(node);
  });

  // The GLBs are rigid. SKINNED_ROLES get a skeleton below. Keep the live transform and the decision balloon,
  // hiding only the procedural skeleton so the avatar remains interactive.
  rig.hips.visible = false;
  rig.balloon.position.y = 2.1;
  rig.group.add(actor, rig.balloon);
  rig.avatar = actor;
  if (SKINNED_ROLES.has(rig.role)) {
    try {
      const skin = buildSkin(actor, rig);
      if (skin) {
        for (const mesh of skin.meshes) mesh.userData.role = rig.role;
        rig.targets = skin.meshes;
        rig.avatar = skin.avatar;
        rig.sync = skin.sync;
      }
    } catch (error) {
      console.warn("İskelet kurulamadı, model tek parça kalır", rig.role, error);
    }
  }
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.39, 0.48, 48),
    new THREE.MeshBasicMaterial({ color: rig.body.material.color.clone() })
  );
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = 0.025;
  rig.group.add(ring);
  rig.statusRing = ring;
  // The first Bridge poll can finish before the models load.
  rig.mover = makeMover(liveTarget(rig, rig.state, slot));
  applyPose(rig, rig.mover, rig.state, 0, rig.idx);
  rig.sync?.();
  updateAppearance(rig);
}

export function liveTarget(rig, state, slot) {
  const target = targetFor(state, rig.idx, slot);
  if (!rig.station) return target;
  if (state === "SCHEDULED") return rig.station;
  if (state === "IN_PROGRESS" && !rig.sync) {
    // Stand beside the seat, clear of the chair and facing the monitor.
    const side = Math.sign(rig.station.x - slot[0]);
    return { x: slot[0] + side * 0.82, z: rig.station.z, face: -side * 0.7, pose: "stand" };
  }
  if (state === "IN_PROGRESS") target.z -= rig.seatShift;
  return target;
}

export function updateAppearance(rig) {
  if (!rig.avatar) return;
  rig.avatar.userData.state = rig.state;
  rig.statusRing.material.color.copy(rig.body.material.color);
}

export async function loadLayout(scene, furniture, chars, slots) {
  const [{ GLTFLoader }, layout] = await Promise.all([
    import("./layout/vendor/loaders/GLTFLoader.js"),
    import("./layout/layout.js"),
  ]);
  const loader = new GLTFLoader();
  const models = {};
  await Promise.all(Object.entries(layout.MODELS).map(async ([kind, name]) => {
    try {
      const gltf = await loader.loadAsync("./models/" + encodeURIComponent(name));
      models[kind] = layout.prepare(gltf.scene);
    } catch (error) {
      console.warn("GLB yüklenemedi", name, error);
    }
  }));
  // No preview rigs: resolve by role name, independent of object insertion order.
  const result = layout.applyLayout(scene, furniture, {}, slots, models);
  // The GLB chair stands further back than the procedural one, and the GLB desk has no keyboard.
  const shift = models.chair ? 0.2 : 0;
  for (const instance of result.instances) {
    const rig = chars[instance.userData.kind.toUpperCase()];
    if (!rig) continue;
    const slot = slots[rig.idx];
    bindActor(instance, rig, slot, shift);
    if (!rig.sync || !models.desk || !models.monitor) continue;
    const keyboard = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.02, 0.14), new THREE.MeshStandardMaterial({ color: 0x374151, roughness: 0.6 }));
    keyboard.position.set(slot[0], DESK_H + 0.01, slot[1] - 0.08 - shift);
    keyboard.castShadow = keyboard.receiveShadow = true;
    scene.add(keyboard);
  }
  return result;
}
