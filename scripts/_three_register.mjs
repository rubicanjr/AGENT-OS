/* D-134 harness loader: bare "three" -> yerel stub. Yalniz test icin (browser importmap kullanir). */
import { register } from "node:module";
import { pathToFileURL } from "node:url";
register("./_three_hooks.mjs", pathToFileURL("./scripts/"));
