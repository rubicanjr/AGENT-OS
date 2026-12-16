// node build.mjs > office.html. The resulting document needs no HTTP server.
import { readFileSync } from "node:fs";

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
for (const [key, path] of Object.entries(sources)) {
  let source = read(path);
  // Data modules have no relative base. Resolve the viewer's two sibling imports.
  if (key === "assets") source = source.replace('"./office3d_anim.js"', '"animation"');
  if (key === "consoleUI") source = source.replace('"./office3d_chat.js"', '"chat"');
  if (key === "consoleUI" || key === "chat") {
    // Lexical test double scoped to these two UI modules, never the browser global.
    source = 'import { fixture as fetch } from "sample";\n' + source;
  }
  imports[key] = "data:text/javascript;base64," + Buffer.from(source).toString("base64");
}
const template = read("index.html");
process.stdout.write(template.replace("<!-- modules -->",
  '<script type="importmap">' + JSON.stringify({imports}) + '</script>'));
