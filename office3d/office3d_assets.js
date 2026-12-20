/* D-124 office3d_assets.js — prosedurel geometri + CanvasTexture ONLY. Resim/CDN/harici model YOK.
   Olcek: insan ~1.75, masa ust yuzeyi 0.75, sandalye oturma 0.45. Karakter Group orijini AYAKLARDA. */
import * as THREE from "three";
import { DESK_H, SEAT_Y, THIGH, SHIN, HIP_STAND, DESK_W, DESK_D, seatOf, UARM, FARM } from "./office3d_anim.js";

const std = (color, rough = 0.6, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0.04, ...extra });
const WHITE = () => std(0xf8fafc), GREY = () => std(0xdfe6f0, 0.7), DARK = () => std(0x64748b, 0.5);

function mesh(geo, mat, x, y, z, parent) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  parent.add(m);
  return m;
}
const box = (w, h, d, mat, x, y, z, p) => mesh(new THREE.BoxGeometry(w, h, d), mat, x, y, z, p);
const cyl = (rt, rb, h, mat, x, y, z, p, seg = 16) => mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat, x, y, z, p);

function canvasTex(w, h, draw) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/* ---------- masa: ust yuzey y=0.75; monitor +z kenarda, ekran -z'ye (karaktere) bakar ---------- */
export function makeDesk(scene, [x, z]) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.userData.kind = "desk";
  box(DESK_W, 0.05, DESK_D, WHITE(), 0, DESK_H - 0.025, 0, g);
  for (const [lx, lz] of [[-0.74, -0.34], [0.74, -0.34], [-0.74, 0.34], [0.74, 0.34]])
    box(0.06, DESK_H - 0.05, 0.06, GREY(), lx, (DESK_H - 0.05) / 2, lz, g);
  box(0.62, 0.38, 0.04, DARK(), 0, DESK_H + 0.32, 0.26, g);          // monitor
  box(0.08, 0.14, 0.08, GREY(), 0, DESK_H + 0.07, 0.28, g);          // monitor ayagi
  box(0.42, 0.02, 0.14, GREY(), 0, DESK_H + 0.01, -0.08, g);         // klavye
  scene.add(g);
  return g;
}

/* ---------- sandalye: oturma ust yuzeyi y=0.45; sirtlik -z (karakterin arkasi) ---------- */
export function makeChair(scene, desk) {
  const s = seatOf(desk), g = new THREE.Group();
  g.position.set(s.x, 0, s.z);
  g.userData.kind = "chair";
  box(0.46, 0.05, 0.46, GREY(), 0, SEAT_Y - 0.025, 0, g);
  box(0.46, 0.5, 0.05, GREY(), 0, SEAT_Y + 0.3, -0.24, g);
  cyl(0.03, 0.03, SEAT_Y - 0.08, DARK(), 0, (SEAT_Y - 0.08) / 2 + 0.03, 0, g, 8);
  cyl(0.24, 0.24, 0.03, DARK(), 0, 0.015, 0, g, 5);
  scene.add(g);
  return g;
}

/* ---------- bolme: ince duvar 0.06 kalinlik, 1.2 yukseklik, prosedurel grid dokusu ---------- */
let gridTex = null;
export function makePartition(scene, x, z, len, rotY = 0) {
  gridTex = gridTex || canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = "#eef2f8"; c.fillRect(0, 0, w, h);
    c.strokeStyle = "#c9d5e6"; c.lineWidth = 2;
    for (let i = 0; i <= w; i += 16) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.moveTo(0, i); c.lineTo(w, i); c.stroke(); }
  });
  const m = box(len, 1.2, 0.06, std(0xffffff, 0.8, { map: gridTex }), x, 0.6, z, scene);
  m.rotation.y = rotY;
  m.userData.kind = "partition";
  return m;
}

/* ---------- props: bitki, beyaz tahta, yuvarlak masa, tabure ---------- */
export function makePlant(scene, x, z) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.userData.kind = "prop:plant";
  cyl(0.22, 0.17, 0.4, std(0xe2e8f0, 0.8), 0, 0.2, 0, g);
  const leaf = std(0x22c55e, 0.7);
  for (const [lx, ly, lz, r] of [[0, 0.75, 0, 0.32], [0.14, 0.62, 0.08, 0.22], [-0.12, 0.66, -0.06, 0.24]])
    mesh(new THREE.IcosahedronGeometry(r, 0), leaf, lx, ly, lz, g);
  scene.add(g);
  return g;
}

export function makeWhiteboard(scene, x, z, rotY) {
  const g = new THREE.Group();
  g.position.set(x, 0, z); g.rotation.y = rotY;
  g.userData.kind = "prop:whiteboard";
  const tex = canvasTex(256, 160, (c, w, h) => {
    c.fillStyle = "#ffffff"; c.fillRect(0, 0, w, h);
    c.strokeStyle = "#cbd5e1"; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
    c.fillStyle = "#3b82f6"; c.font = "bold 22px system-ui, sans-serif"; c.fillText("SPRINT", 18, 36);
    c.strokeStyle = "#94a3b8"; c.lineWidth = 3;
    for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(18, 62 + i * 22); c.lineTo(140 + (i % 2) * 60, 62 + i * 22); c.stroke(); }
  });
  box(1.8, 1.1, 0.05, std(0xffffff, 0.4, { map: tex }), 0, 1.45, 0, g);
  for (const lx of [-0.8, 0.8]) box(0.05, 0.9, 0.05, GREY(), lx, 0.45, 0, g);
  scene.add(g);
  return g;
}

export function makeRoundTable(scene, x, z) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.userData.kind = "prop:roundtable";
  cyl(0.6, 0.6, 0.05, WHITE(), 0, DESK_H - 0.025, 0, g, 24);
  cyl(0.05, 0.05, DESK_H - 0.05, DARK(), 0, (DESK_H - 0.05) / 2, 0, g, 8);
  cyl(0.3, 0.3, 0.03, DARK(), 0, 0.015, 0, g, 16);
  scene.add(g);
  return g;
}

export function makeStool(scene, x, z) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.userData.kind = "prop:stool";
  cyl(0.2, 0.2, 0.05, GREY(), 0, SEAT_Y + 0.15, 0, g, 16);
  cyl(0.03, 0.03, SEAT_Y + 0.12, DARK(), 0, (SEAT_Y + 0.12) / 2, 0, g, 8);
  cyl(0.18, 0.18, 0.03, DARK(), 0, 0.015, 0, g, 12);
  scene.add(g);
  return g;
}

/* ---------- "?" balonu (CanvasTexture sprite) ---------- */
export function makeBalloon() {
  const tex = canvasTex(128, 128, (c) => {
    c.fillStyle = "#f5c518";
    c.beginPath(); c.arc(64, 54, 42, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.moveTo(50, 90); c.lineTo(78, 90); c.lineTo(64, 116); c.closePath(); c.fill();
    c.fillStyle = "#3b2f00"; c.font = "bold 60px system-ui, sans-serif";
    c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("?", 64, 56);
  });
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  sp.scale.set(0.6, 0.6, 1);
  return sp;
}

/* ---------- karakter rig: Group orijini AYAKLARDA (y=0). kalca->uyluk->diz->baldir ---------- */
export function makeCharacter(scene, role, color) {
  const group = new THREE.Group(), hips = new THREE.Group();
  hips.position.y = HIP_STAND;
  const bodyMat = std(color, 0.45, { transparent: true }), headMat = std(0xffffff, 0.5, { transparent: true });
  const legMat = std(0x334155, 0.6, { transparent: true });
  const leg = (sx) => {
    const thigh = new THREE.Group(), knee = new THREE.Group();
    thigh.position.x = sx;
    mesh(new THREE.CapsuleGeometry(0.075, THIGH - 0.15, 4, 8), legMat, 0, -THIGH / 2, 0, thigh);
    knee.position.y = -THIGH;
    mesh(new THREE.CapsuleGeometry(0.065, SHIN - 0.13, 4, 8), legMat, 0, -SHIN / 2, 0, knee);
    thigh.add(knee); hips.add(thigh);
    return [thigh, knee];
  };
  const [thighL, kneeL] = leg(-0.1), [thighR, kneeR] = leg(0.1);
  const torso = new THREE.Group();
  const torsoBaseY = 0;
  const body = mesh(new THREE.CapsuleGeometry(0.2, 0.32, 6, 16), bodyMat, 0, 0.32, 0, torso);
  const head = mesh(new THREE.SphereGeometry(0.15, 20, 16), headMat, 0, 0.73, 0, torso);   // tepe 0.87+0.73+0.15=1.75
  /* D-223: omuz+dirsek menteseli kollar; torso cocugu (egimle birlikte tasınır). Uzuv orjinleri MENTESEDE. */
  const arm = (sx) => {
    const shoulder = new THREE.Group(), elbow = new THREE.Group();
    shoulder.position.set(sx, 0.55, 0);
    mesh(new THREE.CapsuleGeometry(0.055, UARM - 0.11, 4, 8), bodyMat, 0, -UARM / 2, 0, shoulder);
    elbow.position.y = -UARM;
    mesh(new THREE.CapsuleGeometry(0.05, FARM - 0.10, 4, 8), bodyMat, 0, -FARM / 2, 0, elbow);
    mesh(new THREE.SphereGeometry(0.05, 8, 8), bodyMat, 0, -FARM - 0.02, 0, elbow);        // el
    shoulder.add(elbow); torso.add(shoulder);
    return [shoulder, elbow];
  };
  const [shoulderL, elbowL] = arm(-0.24), [shoulderR, elbowR] = arm(0.24);
  const balloon = makeBalloon();
  balloon.position.y = 1.15;
  balloon.visible = false;
  torso.add(balloon); hips.add(torso); group.add(hips);
  body.userData.role = head.userData.role = role;
  group.userData = { role, kind: "character" };
  scene.add(group);
  return { group, hips, torso, torsoBaseY, thighL, thighR, kneeL, kneeR, body, head, balloon, legMat, role,
           shoulderL, shoulderR, elbowL, elbowR };
}

/* [CAPABILITY_GAP: low_poly_only] prosedurel primitifler; detayli model/doku yok (bilincli; T12 lisans) */
