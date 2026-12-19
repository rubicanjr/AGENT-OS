// node build.mjs > office.html. The resulting document needs no HTTP server.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";

const read = path => readFileSync(new URL(path, import.meta.url), "utf8");
const viewer = "../../../office3d/";
const sources = {
  three: viewer + "vendor/three.module.min.js",
  animation: viewer + "office3d_anim.js",
  assets: viewer + "office3d_assets.js",
  chat: viewer + "office3d_chat.js",
  consoleUI: viewer + "office3d_console.js",
  sample: "sample.js",
  interior: "interior.js",
  office: "office.js"
};

const imports = {};
const models = {};
function embedModule(key, source) {
  imports[key] = "data:text/javascript;base64," + Buffer.from(source).toString("base64");
}

// Run with --models from the Windows archive root. Only the D-205 revisions may be embedded.
if (process.argv.includes("--models")) {
  const inventory = read(viewer + "serve.py");
  const pins = new Map(Array.from(inventory.matchAll(/^    "([^"]+)": "([a-f0-9]{64})",$/gm),
    match => [match[1], match[2]]));
  function verified(folder, name) {
    const bytes = readFileSync(folder + "/" + name);
    if (createHash("sha256").update(bytes).digest("hex") !== pins.get(name)) {
      throw new Error("D-205 SHA-256 uyuşmazlığı · " + name);
    }
    return bytes;
  }
  const layout = "AGENT_OS_3D_YERLESIM";
  const utils = "vendor/utils/BufferGeometryUtils.js";
  embedModule("geometryUtils", verified(layout, utils));
  const loader = verified(layout, "vendor/loaders/GLTFLoader.js").toString("utf8");
  embedModule("gltf", loader.replace("../utils/BufferGeometryUtils.js", "geometryUtils"));

  // Read only the literal MODELS table of the pinned D-205 revision. Its room
  // coordinates belong to the Windows viewer, not the isometric floor plan.
  const source = verified(layout, "layout.js").toString("utf8");
  const table = source.match(/export const MODELS = \{([^}]+)\};/)?.[1];
  const entries = Array.from((table ?? "").matchAll(/(\w+):'([^']+\.glb)'/g));
  const names = new Set(entries.map(match => match[2]));
  if (entries.length !== 11 || names.size !== 11 || [...names].some(name => !pins.has(name))) {
    throw new Error("D-205 model tablosu eksik veya belirsiz");
  }
  for (const [, kind, name] of entries) {
    if (Object.hasOwn(models, kind)) throw new Error("Yinelenen model · " + kind);
    const bytes = verified("superagent/09_visualization", name);
    models[kind] = {name, data:bytes.toString("base64")};
  }
}

for (const [key, path] of Object.entries(sources)) {
  let source = read(path);
  // Data modules have no relative base. Resolve the viewer's two sibling imports.
  if (key === "assets") source = source.replace('"./office3d_anim.js"', '"animation"');
  if (key === "consoleUI") source = source.replace('"./office3d_chat.js"', '"chat"');
  if (key === "consoleUI" || key === "chat") {
    // Lexical test double scoped to these two UI modules, never the browser global.
    source = 'import { fixture as fetch } from "sample";\n' + source;
  }
  embedModule(key, source);
}
const template = read("index.html");
process.stdout.write(template.replace("<!-- modules -->",
  '<script type="importmap">' + JSON.stringify({imports}) + '</script>' +
  '<script type="application/json" id="models">' + JSON.stringify(models) + '</script>'));
