// Self-check for the report header parser: node server/report-worker/test.mjs
import assert from "node:assert";
const src = await import("node:fs").then((fs) => fs.readFileSync(new URL("./src/index.js", import.meta.url), "utf8"));
const header = new Function(src.match(/function header[\s\S]*?\n}\n/)[0] + "; return header;")();
const body = "Blue360 report\nversion: 3.2.5\ndongle: 0A12:0001 CSR8510\n\nlog line: x\nversion: nope";
assert.equal(header(body, "version"), "3.2.5");
assert.equal(header(body, "dongle"), "0A12:0001 CSR8510");
assert.equal(header(body, "missing"), "");
console.log("ok");
