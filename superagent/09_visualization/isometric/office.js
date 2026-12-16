import * as T from "three";
import { STATES, applyPose, makeMover } from "animation";
import { buildInterior, person, placeModel, prepareModels } from "interior";
import { tasks, row } from "sample";
import { ui, pair, selectTask } from "consoleUI";

const byId = id => document.getElementById(id);
const canvas = byId("office");
const stage = byId("stage");
const colors = [0x798895,0x2567be,0xd39813,0xb95930,0x29744e];
const labels = ["Planlandı","Çalışıyor","Karar bekliyor","Beklemede","Tamamlandı"];
const scene = new T.Scene();
const camera = new T.PerspectiveCamera(12,1,1,200);
// Fit the six visible slab and wall corners of the 1296 × 868 reference.
const target = new T.Vector3(-.32,.27,.31);
const files = JSON.parse(byId("models").textContent);
try {
  if (Object.keys(files).length) {
    for (const task of tasks) {
      const kind = task.role.toLowerCase();
      if (!files[kind]) throw new Error("Rol modeli eksik · " + task.role);
      task.model = kind;
    }
  }
  await prepareModels(files);
} catch (error) {
  byId("notice").textContent = "Özel model veya doku açılamadı. " + error.message;
  throw error;
}
const seats = buildInterior(scene);
const ray = new T.Raycaster();
const pickable = [];
let selected = null;
let yaw, tilt, zoom, drag;
const reset = () => {
  yaw = 44.1*Math.PI/180;
  tilt = 35*Math.PI/180;
  zoom = 1;
};
reset();

const renderer = createRenderer();
function createRenderer() {
  try {
    return new T.WebGLRenderer({canvas,antialias:true,alpha:true});
  } catch (err) {
    byId("notice").textContent = "Bu önizleme WebGL 2 destekleyen bir tarayıcı gerektirir.";
    throw err;
  }
}

renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;
const sun = new T.DirectionalLight(0xfff6ef,2);
sun.position.set(6,18,-8);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-16,right:16,bottom:-16,top:16,near:.2,far:48});
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.bias = -.00035;
sun.shadow.normalBias = .016;
const fill = new T.DirectionalLight(0xfffafa,.77);
fill.position.set(8,6,12);
scene.add(new T.HemisphereLight(0xf4f7ff,0xeee5dc,1.72),sun,fill);

function draw() {
  camera.position.setFromSphericalCoords(92,Math.PI/2-tilt,yaw).add(target);
  camera.lookAt(target);
  camera.zoom = zoom;
  camera.updateProjectionMatrix();
  renderer.render(scene,camera);
}

function fit() {
  const w = stage.clientWidth, h = stage.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w,h,false);
  camera.aspect = w/h;
  const height = Math.max(21.55,32.1/camera.aspect);
  camera.fov = 2*Math.atan(height/184)*180/Math.PI;
  draw();
}

const actors = tasks.map((task,i) => {
  const seat = seats[i];
  const anchor = new T.Group();
  seat.getWorldPosition(anchor.position);
  seat.getWorldQuaternion(anchor.quaternion);
  scene.add(anchor);
  const rig = person(anchor,task.role,colors[STATES.indexOf(task.state)],i);
  if (task.model) {
    // The D-205 meshes are static, so stand them behind the chair.
    anchor.translateZ(-1);
    anchor.rotation.y = Math.PI*.20;
    rig.group.remove(rig.hips);
    rig.group.add(rig.balloon);
    rig.balloon.position.y = 2.12;
    placeModel(rig.group,task.model,"y",1.76);
  }
  const marker = new T.Mesh(new T.RingGeometry(.445,.512,40),new T.MeshBasicMaterial());
  marker.rotation.x = -Math.PI/2;
  marker.position.y = .021;
  anchor.add(marker);
  rig.group.traverse(part => {
    if (!part.isMesh) return;
    part.userData.task = task;
    pickable.push(part);
  });
  const button = document.createElement("button");
  button.addEventListener("click", () => choose(task));
  byId("tasks").append(button);
  return {rig,marker,button};
});

function repaint() {
  actors.forEach(({rig,marker,button},i) => {
    const task = tasks[i], index = STATES.indexOf(task.state);
    const color = colors[index];
    rig.body.material.color.set(color);
    marker.material.color.set(color);
    marker.scale.setScalar(selected === task ? 1.32 : 1);
    const pose = task.model ? "stand" : "sit";
    applyPose(rig, makeMover({x:0,z:0,face:0,pose}),task.state,0,i);
    if (task.state === "ON_HOLD") rig.torso.rotation.z = .19;
    const dot = document.createElement("i");
    dot.style.background = "#" + marker.material.color.getHexString();
    const title = document.createElement("b");
    title.textContent = labels[index];
    button.replaceChildren(dot,task.id+" · "+task.role,title);
    button.title = task.model ? files[task.model].name + " · " + task.state : task.state;
    button.setAttribute("aria-pressed",String(selected === task));
  });
  renderer.shadowMap.needsUpdate = true;
  draw();
}

function choose(task) {
  selected = task;
  byId("selection").hidden = !task;
  if (task) {
    const model = task.model ? " · " + files[task.model].name : "";
    byId("role").textContent = task.id + " · " + task.role + model;
    byId("state").value = task.state;
  }
  selectTask(task ? row(task) : null);
  repaint();
}

for (const state of STATES) byId("state").add(new Option(state,state));
byId("state").onchange = event => {
  if (!selected) return;
  selected.state = event.target.value;
  choose(selected);
};
byId("close").onclick = () => choose(null);
ui.task.addEventListener("change",() => choose(tasks.find(t => t.id === ui.task.value)));
byId("chatText").placeholder = "durum veya sağlık";
byId("chatLog").firstChild.textContent = "Örnek görevler için “durum” veya “sağlık” yazın.";
document.querySelector(".chat-hint").textContent = "Yalnızca önizleme verileri kullanılır.";
ui.btnC.textContent = "Yenile";
ui.dot.hidden = true;
ui.dot.after("YEREL ÖRNEK");
ui.did.readOnly = true;

function panel(active) {
  for (const key of ["chat","console"]) {
    document.body.classList.toggle(key,key === active);
    byId(key).setAttribute("aria-expanded",String(key === active));
  }
  if (active === "chat") byId("chatText").focus();
}
for (const key of ["chat","console"]) {
  byId(key).onclick = () => panel(document.body.classList.contains(key) ? null : key);
}

function clean(value) {
  document.body.classList.toggle("clean",value);
  byId("hint").hidden = true;
  fit();
}
byId("clean").onclick = () => clean(true);
byId("restore").onclick = () => clean(false);
window.addEventListener("keydown",event => {
  if (event.key === "Escape") {
    panel(null);
    clean(false);
  }
});
byId("reset").onclick = () => { reset(); draw(); };

function magnify(factor) {
  zoom = T.MathUtils.clamp(zoom*factor,.65,3);
  draw();
}
byId("in").onclick = () => magnify(1.2);
byId("out").onclick = () => magnify(1/1.2);
canvas.onwheel = event => {
  event.preventDefault();
  magnify(Math.exp(-event.deltaY*.001));
};

function hit(event) {
  const rect = canvas.getBoundingClientRect();
  const x = 2*(event.clientX-rect.left)/rect.width-1;
  const y = 1-2*(event.clientY-rect.top)/rect.height;
  ray.setFromCamera({x,y},camera);
  const actor = ray.intersectObjects(pickable,false)[0];
  if (!actor) return;
  // The interior is batched directly under the scene. Glass and shadows let the ray through.
  const blocked = ray.intersectObjects(scene.children,false).some(({object,distance}) =>
    distance < actor.distance && object.isMesh && object.material.depthWrite
  );
  if (!blocked) return actor.object.userData.task;
}

canvas.onpointerdown = event => {
  drag = {x:event.clientX,y:event.clientY,yaw,tilt};
  canvas.setPointerCapture(event.pointerId);
  byId("hint").hidden = true;
};
canvas.onpointermove = event => {
  if (drag) {
    yaw = drag.yaw - (event.clientX-drag.x)*.006;
    tilt = T.MathUtils.clamp(drag.tilt+(event.clientY-drag.y)*.005,.16,1.48);
    draw();
    return;
  }
  const task = hit(event), hint = byId("hint");
  hint.hidden = !task;
  canvas.style.cursor = task ? "pointer" : "grab";
  if (task) {
    hint.textContent = task.id + " · " + task.role + " · " + task.state;
    hint.style.left = Math.min(innerWidth-300,event.clientX+12)+"px";
    hint.style.top = (event.clientY-36)+"px";
  }
};
canvas.onpointerup = event => {
  if (drag && Math.hypot(event.clientX-drag.x,event.clientY-drag.y)<4) {
    if (document.body.classList.contains("clean")) clean(false);
    else choose(hit(event));
  }
  drag = null;
};
canvas.onlostpointercapture = () => { drag = null; };
canvas.onpointerleave = () => { byId("hint").hidden = true; };
new ResizeObserver(fit).observe(stage);
fit();
repaint();
byId("notice").hidden = true;
await pair("preview");
