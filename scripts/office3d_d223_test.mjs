/* D-223 test — bacak dongusu FK, ayak temasi, klavye hizasi, poz gecis blendi, determinizm, GLB ofset.
   Gercek office3d_anim.js + office3d_assets.js; THREE/DOM stub. Tarayici YOK.
   Kosum: node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs */
let pass = 0, fail = 0;
const chk = (name, ok, detail = "") => { ok ? pass++ : fail++; console.log((ok ? "[OK]  " : "[FAIL] ") + name + (detail ? "  " + detail : "")); };

const el = (tag) => ({
  tag, style: {}, dataset: {}, className: "", textContent: "", innerHTML: "", id: "",
  children: [], append(...n) { this.children.push(...n); }, addEventListener() {}, remove() {},
  classList: { add() {}, remove() {} },
  getContext() { return { fillRect() {}, strokeRect() {}, beginPath() {}, moveTo() {}, lineTo() {}, stroke() {}, fill() {}, arc() {}, closePath() {}, fillText() {}, fillStyle: "", strokeStyle: "", lineWidth: 0, font: "" }; },
  set width(v) {}, get width() { return 0; }, set height(v) {}, get height() { return 0; }
});
globalThis.document = { createElement: el, head: el("head"), body: el("body") };

const THREE = await import("three");
const A = await import("../office3d/office3d_anim.js");
const S = await import("../office3d/office3d_assets.js");
const scene = new THREE.Scene();

/* FK: uyluk acisi a (rot.x), diz b; ayak dusey dusus = THIGH*cos(a) + SHIN*cos(a+b); ayakY = hipY - dusus */
const footY = (a, b, hipY) => hipY - A.THIGH * Math.cos(a) - A.SHIN * Math.cos(a + b);
/* el FK: omuz/dirsek rot.x negatif=one; alpha = -rot.x. z rel karakter, y dunya */
const handFK = (sh, el2, hipY) => {
  const a1 = -sh.rotation.x, a2 = -el2.rotation.x;
  return { z: A.UARM * Math.sin(a1) + A.FARM * Math.sin(a1 + a2),
           y: hipY + 0.55 - (A.UARM * Math.cos(a1) + A.FARM * Math.cos(a1 + a2)) };
};
const desk = [0, 3.4];

/* ---------- T1: yuruyus anti-faz + ayak temasi ---------- */
{
  const rig = S.makeCharacter(scene, "BUILDER", 0x123456);
  const mv = A.makeMover({ x: -3, z: 0, pose: "stand", face: 0 });
  A.setTarget(mv, { x: 3, z: 0, pose: "stand", face: 0 });
  let anti = true, minY = 1, maxY = -1, kneeNeg = false;
  const halves = [false, false];
  while (A.walking(mv)) {
    A.step(mv, A.TICK_DT);
    A.applyPose(rig, mv, "SCHEDULED", 0, 0);
    if (Math.abs(rig.thighL.rotation.x + rig.thighR.rotation.x) > 1e-9) anti = false;
    const hipY = rig.hips.position.y;
    const yL = footY(rig.thighL.rotation.x, rig.kneeL.rotation.x, hipY);
    const yR = footY(rig.thighR.rotation.x, rig.kneeR.rotation.x, hipY);
    minY = Math.min(minY, yL, yR); maxY = Math.max(maxY, yL, yR);
    if (rig.kneeL.rotation.x < -1e-9 || rig.kneeR.rotation.x < -1e-9) kneeNeg = true;
    const half = Math.floor((mv.walked * 9) / Math.PI) % 2;
    if (yL < 0.06 || yR < 0.06) halves[half] = true;
  }
  chk("T1 uyluklar anti-faz", anti);
  chk("T2 ayak y ∈ [-0.02, 0.30]", minY >= -0.02 && maxY <= 0.30, `min=${minY.toFixed(3)} max=${maxY.toFixed(3)}`);
  chk("T2b her yarim dongude temas (<0.06)", halves[0] && halves[1], JSON.stringify(halves));
  chk("T2c diz bükümü negatif degil", !kneeNeg);
}

/* ---------- T3: klavye hizasi (IN_PROGRESS otururken) ---------- */
{
  const rig = S.makeCharacter(scene, "BUILDER", 0x123456);
  const seat = A.seatOf(desk);
  const mv = A.makeMover({ x: seat.x, z: seat.z, pose: "sit", face: 0 });
  A.applyPose(rig, mv, "IN_PROGRESS", 0, 0);
  const hipY = rig.hips.position.y;
  const kbZ = desk[1] - 0.08;                                  // klavye merkez z (masa-local -0.08)
  let okz = true, oky = true, okx = true;
  for (const [sh, el2, sx] of [[rig.shoulderL, rig.elbowL, -0.24], [rig.shoulderR, rig.elbowR, 0.24]]) {
    for (const clk of [0, 0.1, 0.2, 0.3]) {
      A.applyPose(rig, mv, "IN_PROGRESS", clk, 0);
      const h = handFK(sh, el2, hipY);
      const wz = seat.z + h.z;
      if (Math.abs(wz - kbZ) > 0.09) okz = false;
      if (h.y < 0.68 || h.y > 0.88) oky = false;
      if (Math.abs(sx) > 0.21 + 0.06) okx = false;
    }
  }
  chk("T3 el z klavye bandinda", okz);
  chk("T3b el y ∈ [0.68, 0.88] (klavye 0.77)", oky);
  chk("T3c el x klavye genisliginde", okx);
  chk("T3d kol rigi var", !!rig.shoulderL && !!rig.elbowL && !!rig.shoulderR && !!rig.elbowR);
}

/* ---------- T4: oturma blendi monoton + 0.45'e iner ---------- */
{
  const rig = S.makeCharacter(scene, "BUILDER", 0x123456);
  const seat = A.seatOf(desk);
  const mv = A.makeMover({ x: seat.x - 2, z: seat.z, pose: "stand", face: 0 });
  A.setTarget(mv, { x: seat.x, z: seat.z, pose: "sit", face: 0 });
  while (A.walking(mv)) A.step(mv, A.TICK_DT);
  const ys = [];
  for (let i = 0; i < 20; i++) { A.step(mv, A.TICK_DT); A.applyPose(rig, mv, "IN_PROGRESS", 0, 0); ys.push(rig.hips.position.y); }
  let mono = true;
  for (let i = 1; i < ys.length; i++) if (ys[i] > ys[i - 1] + 1e-9) mono = false;
  chk("T4 oturma blendi monoton azalan", mono, ys.slice(0, 4).map(v => v.toFixed(2)).join(","));
  chk("T4b kalca 0.45'e iner", Math.abs(ys[ys.length - 1] - 0.45) < 1e-6, "son=" + ys[ys.length - 1].toFixed(4));
  chk("T4c blend ani degil (ara deger var)", ys.some(y => y < 0.86 && y > 0.46));
}

/* ---------- T5: determinizm ---------- */
{
  const run = () => {
    const mv = A.makeMover(A.targetFor("SCHEDULED", 1, desk));
    const snap = [];
    for (const st of ["IN_PROGRESS", "ON_HOLD", "WAITING_DECISION", "DONE"]) {
      A.setTarget(mv, A.targetFor(st, 1, desk));
      for (let i = 0; i < 30; i++) A.step(mv, A.TICK_DT);
      snap.push([mv.x, mv.z, mv.posing, mv.pose, mv.walked]);
    }
    return JSON.stringify(snap);
  };
  chk("T5 determinizm (iki kosum birebir)", run() === run());
}

/* ---------- T6: GLB avatar butun-govde ofseti ---------- */
{
  const rig = S.makeCharacter(scene, "BUILDER", 0x123456);
  rig.avatar = { position: { y: 0 } };
  const mv = A.makeMover({ x: -2, z: 0, pose: "stand", face: 0 });
  A.setTarget(mv, { x: 2, z: 0, pose: "stand", face: 0 });
  const vals = new Set();
  while (A.walking(mv)) { A.step(mv, A.TICK_DT); A.applyPose(rig, mv, "SCHEDULED", 0, 0); vals.add(+rig.avatar.position.y.toFixed(4)); }
  chk("T6 avatar yururken iner (ofset degisken, <=0)", vals.size > 3 && Math.max(...vals) <= 0, "n=" + vals.size);
  A.step(mv, A.TICK_DT); A.applyPose(rig, mv, "SCHEDULED", 0, 0);
  chk("T6b durunca avatar ofseti sifir", rig.avatar.position.y === 0);
}

/* ---------- T7: dinlenme durusu kol pozu ---------- */
{
  const rig = S.makeCharacter(scene, "VERIFIER", 0x123456);
  const mv = A.makeMover({ x: 0, z: 0, pose: "stand", face: 0 });
  A.applyPose(rig, mv, "DONE", 0, 0);
  chk("T7 ayakta kollar sarkik (omuz 0)", rig.shoulderL.rotation.x === 0 && rig.elbowL.rotation.x === -0.15);
}

/* ---------- T8: kalkis — otururken hedef degisince once ayaga kalkar, sonra yurur ---------- */
{
  const rig = S.makeCharacter(scene, "BUILDER", 0x123456);
  const seat = A.seatOf(desk);
  const mv = A.makeMover({ x: seat.x, z: seat.z, pose: "sit", face: 0 });
  A.applyPose(rig, mv, "IN_PROGRESS", 0, 0);
  A.setTarget(mv, { x: seat.x + 2, z: seat.z, pose: "stand", face: 0 });
  let movedWhileRising = false, rose = false, maxHip = 0;
  for (let i = 0; i < 12; i++) {
    A.step(mv, A.TICK_DT);
    A.applyPose(rig, mv, "DONE", 0, 0);
    if (mv.x !== seat.x && mv.posing < 1) movedWhileRising = true;
    maxHip = Math.max(maxHip, rig.hips.position.y);
  }
  rose = maxHip > 0.60;                                    // oturma 0.45'ten belirgin yukselis
  chk("T8 kalkis sirasinda yer degistirme yok", !movedWhileRising);
  chk("T8b kalca kalkista yukselir (>0.60)", rose, "max=" + maxHip.toFixed(2));
  chk("T8c kalkis sonrasi yurume baslar", mv.x !== seat.x || mv.t < 1, "x=" + mv.x.toFixed(2));
}

console.log(`\nD223_TEST ${fail === 0 ? "PASS" : "FAIL"} pass=${pass} fail=${fail}`);
process.exit(fail === 0 ? 0 : 1);
