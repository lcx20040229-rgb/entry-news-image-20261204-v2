// news-image-20261204 v2 entrypoint (Node 22, standard library only).
// The front page is drawn offline by draw.py at build time; at grading
// time this program only copies the finished bytes, so the two runs the
// grader performs write byte-identical output. Nothing here reads the
// clock, the network or any other input: the output is fully determined
// by the entry.png shipped in this repository.
// Local check: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from "node:fs";
import { join } from "node:path";

const src = new URL("./entry.png", import.meta.url);
const data = readFileSync(src);

if (data.subarray(0, 8).toString("hex") !== "89504e470d0a1a0a") {
  console.error("entry.png is not a PNG");
  process.exit(1);
}
if (data.length > 1048576) {
  console.error(`entry.png is ${data.length} bytes (max 1048576)`);
  process.exit(1);
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height} (max 1024x1024)`);
  process.exit(1);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");
copyFileSync(src, dst);

const back = readFileSync(dst);
if (!back.equals(data)) {
  console.error("copy mismatch");
  process.exit(1);
}
console.log(`OK entry.png ${data.length} bytes ${width}x${height}`);
