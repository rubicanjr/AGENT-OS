/* D-134 resolve hook: "three" -> ./_three_stub.mjs */
const STUB = new URL("./_three_stub.mjs", import.meta.url).href;
export async function resolve(spec, ctx, next) {
  if (spec === "three") return { url: STUB, shortCircuit: true, format: "module" };
  return next(spec, ctx);
}
