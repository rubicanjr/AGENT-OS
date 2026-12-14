/* D-205: Share the preview's placement data, keep the live role and mover. */
import * as THREE from "three";
import { applyPose, makeMover, targetFor } from "./office3d_anim.js";

function bindActor(actor, rig, slot) {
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

  // The GLBs are rigid. Keep the live transform and the decision balloon,
  // hiding only the procedural skeleton so the avatar remains interactive.
  rig.hips.visible = false;
  rig.balloon.position.y = 2.1;
  rig.group.add(actor, rig.balloon);
  rig.avatar = actor;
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
  updateAppearance(rig);
}

export function liveTarget(rig, state, slot) {
  const target = targetFor(state, rig.idx, slot);
  if (!rig.station) return target;
  if (state === "SCHEDULED") return rig.station;
  if (state === "IN_PROGRESS") {
    // Stand beside the seat, clear of the chair and facing the monitor.
    const side = Math.sign(rig.station.x - slot[0]);
    return { x: slot[0] + side * 0.82, z: rig.station.z, face: -side * 0.7, pose: "stand" };
  }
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
  for (const instance of result.instances) {
    const rig = chars[instance.userData.kind.toUpperCase()];
    if (rig) bindActor(instance, rig, slots[rig.idx]);
  }
  return result;
}
