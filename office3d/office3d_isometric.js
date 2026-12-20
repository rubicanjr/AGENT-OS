/* D-212 a5e90ba camera and seats, using the D-205 server's pinned assets. */
import * as THREE from "three";
import { buildInterior, placeModel } from "./office3d_interior.js";
import { makeBalloon } from "./office3d_assets.js";
import { STATES } from "./office3d_anim.js";
import { ROLES, roleTask } from "./office3d_tasks.js";

const colors = [0x798895, 0x2567be, 0xd39813, 0xb95930, 0x29744e];
const target = new THREE.Vector3(-.32, .27, .31);

async function loadModels() {
  // Recheck even cached ES modules on each entry. serve.py validates the bytes.
  const modules = ["layout.js", "vendor/loaders/GLTFLoader.js", "vendor/utils/BufferGeometryUtils.js"];
  await Promise.all(modules.map(async file => {
    const response = await fetch("./layout/" + file, { method: "HEAD", cache: "no-store" });
    if (!response.ok) throw Error("AGENT_OS_3D_YERLESIM/" + file);
  }));
  const [{ GLTFLoader }, { MODELS, prepare }] = await Promise.all([
    import("./layout/vendor/loaders/GLTFLoader.js"), import("./layout/layout.js")
  ]);
  const loader = new GLTFLoader();
  loader.register(parser => {
    parser.textureLoader = new THREE.TextureLoader();
    return { name: "officeImages" };
  });
  const models = new Map();
  await Promise.all(Object.entries(MODELS).map(async ([kind, file]) => {
    try {
      const { scene } = await loader.loadAsync("./models/" + encodeURIComponent(file));
      const { bounds, size } = prepare(scene);
      const center = bounds.getCenter(new THREE.Vector3());
      scene.position.set(-center.x, -bounds.min.y, -center.z);
      scene.traverse(part => {
        if (part.isMesh && !part.material.map) throw Error("Doku eksik");
      });
      models.set(kind, { scene, size, file });
    } catch (error) {
      throw Error("superagent/09_visualization/" + file + " yüklenemedi", { cause: error });
    }
  }));
  return models;
}

function lighting(scene) {
  const sun = new THREE.DirectionalLight(0xfff6ef, 2);
  sun.position.set(6, 18, -8);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -16, right: 16, bottom: -16, top: 16, near: .2, far: 48 });
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.bias = -.00035;
  sun.shadow.normalBias = .016;
  const fill = new THREE.DirectionalLight(0xfffafa, .77);
  fill.position.set(8, 6, 12);
  scene.add(new THREE.HemisphereLight(0xf4f7ff, 0xeee5dc, 1.72), sun, fill);
}

function actor(scene, seat, role, models, pickable) {
  const anchor = new THREE.Group();
  seat.getWorldPosition(anchor.position);
  seat.getWorldQuaternion(anchor.quaternion);
  anchor.translateZ(-1);
  anchor.rotation.y = Math.PI * .20;
  scene.add(anchor);
  const kind = role.toLowerCase();
  const model = placeModel(anchor, kind, "y", 1.76, models);
  model.traverse(part => {
    if (!part.isMesh) return;
    part.userData.role = role;
    pickable.push(part);
  });
  const ring = new THREE.Mesh(new THREE.RingGeometry(.445, .512, 40), new THREE.MeshBasicMaterial());
  ring.rotation.x = -Math.PI / 2;
  ring.position.y = .021;
  const balloon = makeBalloon();
  balloon.position.y = 2.12;
  anchor.add(ring, balloon);
  return { role, model, file: models.get(kind).file, ring, balloon };
}

function release(scene) {
  const resources = new Set();
  scene.traverse(object => {
    if (object.isInstancedMesh) resources.add(object);
    if (object.shadow) resources.add(object.shadow);
    if (object.geometry && !object.isSprite) resources.add(object.geometry);
    if (object.material) {
      resources.add(object.material);
      for (const value of Object.values(object.material)) if (value?.isTexture) resources.add(value);
    }
  });
  for (const resource of resources) resource.dispose();
  scene.clear();
}

export async function createIsometric() {
  const models = await loadModels();
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf4f6fb);
  const camera = new THREE.PerspectiveCamera(12, 1, 1, 200);
  const seats = buildInterior(scene, models);
  lighting(scene);
  const ray = new THREE.Raycaster();
  const pickable = [];
  const actors = ROLES.map((role, i) => actor(scene, seats[i], role, models, pickable));
  let yaw, tilt, zoom, dirty;

  function reset() {
    yaw = 44.1 * Math.PI / 180;
    tilt = 35 * Math.PI / 180;
    zoom = 1;
    dirty = true;
  }
  reset();

  function move(dx, dy, wheel = 0) {
    yaw -= dx * .006;
    tilt = THREE.MathUtils.clamp(tilt + dy * .005, .16, 1.48);
    zoom = THREE.MathUtils.clamp(zoom * Math.exp(-wheel * .001), .65, 3);
    dirty = true;
  }

  function update(board, selected) {
    for (const { role, ring, balloon, model } of actors) {
      const { row, choices } = roleTask(board, role, selected);
      model.userData.task = row?.[1];
      model.userData.state = row?.[0];
      ring.visible = !!row;
      if (row) ring.material.color.set(colors[STATES.indexOf(row[0])]);
      ring.scale.setScalar(row && selected?.[1] === row[1] ? 1.32 : 1);
      const count = row ? "" : String(choices.length);
      balloon.visible = row?.[0] === "WAITING_DECISION" || choices.length > 1 && !row;
      if (balloon.userData.count !== count) {
        const map = balloon.material.map;
        balloon.userData.question ??= map;
        if (map !== balloon.userData.question) map.dispose();
        if (row || choices.length <= 1) {
          balloon.material.map = balloon.userData.question;
        } else {
          const canvas = document.createElement("canvas");
          canvas.width = canvas.height = 128;
          const ctx = canvas.getContext("2d");
          ctx.fillStyle = "#1e3855";
          ctx.beginPath();
          ctx.arc(64, 64, 55, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = "white";
          ctx.textAlign = "center";
          ctx.font = "bold 56px sans-serif";
          ctx.fillText(count, 64, 83, 90);
          balloon.material.map = new THREE.CanvasTexture(canvas);
        }
        balloon.userData.count = count;
      }
    }
    dirty = true;
  }

  function draw(renderer) {
    if (!dirty) return;
    const top = document.getElementById("top").offsetHeight;
    const height = innerHeight - top - document.getElementById("bottom").offsetHeight;
    camera.aspect = innerWidth / height;
    camera.fov = 2 * Math.atan(Math.max(21.55, 32.1 / camera.aspect) / 184) * 180 / Math.PI;
    camera.position.setFromSphericalCoords(92, Math.PI / 2 - tilt, yaw).add(target);
    camera.lookAt(target);
    camera.zoom = zoom;
    camera.updateProjectionMatrix();
    // Keep the original composition inside the usable area between the two bars.
    camera.setViewOffset(innerWidth, height, 0, -top, innerWidth, innerHeight);
    renderer.render(scene, camera);
    dirty = false;
  }

  function hit(pointer) {
    ray.setFromCamera(pointer, camera);
    const first = ray.intersectObjects(pickable, false)[0];
    if (!first) return;
    const blocked = ray.intersectObjects(scene.children, false).some(({ object, distance }) =>
      distance < first.distance && object.isMesh && object.material.depthWrite);
    if (!blocked) return first.object.userData.role;
  }

  function dispose() {
    for (const { balloon } of actors) balloon.userData.question?.dispose();
    release(scene);
  }
  return { actors, reset, move, update, draw, hit, dispose };
}
