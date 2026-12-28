"use strict";
const { readFileSync } = require("node:fs");
const { initial, renderPixels, validateSettings } = require("./engine.cjs");

const { w, h, settings = initial() } = JSON.parse(process.argv[2]);
const inputs = readFileSync(0);
const n = w * h;
const count = inputs.length / (n * 4);
if (count !== 3 && count !== 6) throw Error("Invalid input length");
const buffer = {
  w, h,
  arrays: Array.from({ length: count }, (_, i) => inputs.subarray(i * n * 4, (i + 1) * n * 4)),
  out: { data: new Uint8ClampedArray(n * 4) },
  mask: new Uint8Array(n),
  rim: new Uint8Array(n),
  cover: new Uint8Array(n),
  weights: "",
};
process.stdout.write(Buffer.from(renderPixels(buffer, validateSettings(settings)).data));
