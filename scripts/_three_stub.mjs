/* D-134 test stub for bare "three" specifier (harness only; browser uses vendor/three.module.min.js).
   Yalniz office3d_assets.js'in kullandigi yuzey. Gercek render YOK. */
export class V3 {
  constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; }
  set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
}
export class Obj3 {
  constructor() {
    this.position = new V3(); this.rotation = new V3(); this.scale = new V3(1, 1, 1);
    this.children = []; this.userData = {}; this.visible = true;
  }
  add(...o) { this.children.push(...o); return this; }
}
class Mat { constructor(o = {}) { Object.assign(this, o); this.color = { setHex() {} }; } }
class Geo { constructor() {} }
export class Group extends Obj3 {}
export class Scene extends Obj3 { constructor() { super(); this.background = null; this.fog = null; } }
export class Mesh extends Obj3 { constructor(g, m) { super(); this.geometry = g; this.material = m; } }
export class Sprite extends Obj3 { constructor(m) { super(); this.material = m; } }
export const MeshStandardMaterial = Mat;
export const LineBasicMaterial = Mat;
export const SpriteMaterial = Mat;
export const BoxGeometry = Geo;
export const CylinderGeometry = Geo;
export const SphereGeometry = Geo;
export const CapsuleGeometry = Geo;
export const IcosahedronGeometry = Geo;
export const PlaneGeometry = Geo;
export const EdgesGeometry = Geo;
export class LineSegments extends Obj3 { constructor(g, m) { super(); this.geometry = g; this.material = m; } }
export class GridHelper extends Obj3 {}
export class HemisphereLight extends Obj3 {}
export class DirectionalLight extends Obj3 {
  constructor() { super(); this.shadow = { mapSize: new V3(), camera: {} }; this.castShadow = false; }
}
export class CanvasTexture { constructor(c) { this.image = c; } }
export class Color { constructor() {} }
export class Fog {}
export const SRGBColorSpace = "srgb";
