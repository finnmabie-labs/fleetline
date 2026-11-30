// Bundles src/ into a single dist/index.html. No dependencies on purpose.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const format = readFileSync("src/format.js", "utf8").replaceAll("export function", "function");
const app = readFileSync("src/app.js", "utf8").replace(/^import .*$/m, "");
const buildId = (process.env.GITHUB_SHA ?? "local").slice(0, 7);

const html = readFileSync("src/index.html", "utf8")
  .replace("__BUILD_ID__", buildId)
  .replace("__APP_JS__", `\n${format}\n${app}`);

mkdirSync("dist", { recursive: true });
writeFileSync("dist/index.html", html);
console.log(`built dist/index.html (${html.length} bytes, build ${buildId})`);
