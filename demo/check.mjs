// node check.mjs: compares bridge.js with the Python program (cases.json) and with the trial (woods.js).
import fs from "node:fs";
import vm from "node:vm";
const at = f => new URL(f, import.meta.url), ctx = vm.createContext({});
for (const f of ["woods.js", "bridge.js"]) vm.runInContext(fs.readFileSync(at(f), "utf8"), ctx);
const { WOODS: W, BRIDGE: B } = ctx, { plain, cases } = JSON.parse(fs.readFileSync(at("cases.json"), "utf8"));
const boxes = [...new Set(W.entries.map(e => `${e.wood} ${e.word}`))].map(k => [k, B.box(W.entries, ...k.split(" "))]);
const same = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(ok ? "ok  " : "BAD ", what); };

say(["disagreement", "agreement"].every(k => same(boxes.filter(([, b]) => B.written(b) === k).map(([n]) => n), plain[k])), "as written, as Python has it");
let n = 0;
for (const c of cases) for (const k of ["disagreement", "agreement"])
  n += same(boxes.filter(([, b]) => B.written(b) === k && B.shown(b, c.read) === "real").map(([x]) => x), c[k]);
say(n === 2 * cases.length, `${cases.length} random readings: ${n} of ${2 * cases.length} lists as Python has them`);

// With answers left out: the same as going through what the missing ones could be, a sense of their own among them.
let m = 0, tried = 0;
for (const [, b] of boxes.filter(([, b]) => b.length > 1)) for (let k = 0; k < 9; k++) {
  const read = {}, v = [k % 3, Math.floor(k / 3)];
  b.forEach(([i], j) => { if (v[j]) read[i] = "ab"[v[j] - 1]; });
  const seen = new Set();
  for (const p of ["a", "b", "own1"]) for (const q of ["a", "b", "own2"])
    seen.add(B.shown(b, { [b[0][0]]: read[b[0][0]] ?? p, [b[1][0]]: read[b[1][0]] ?? q }));
  tried++; m += B.shown(b, read) === (seen.size === 1 ? [...seen][0] : "undecided");
}
say(m === tried, `${m} of ${tried} with answers left out`);

const f = Object.entries(W.forester).filter(([w, a]) => B.forester(B.box(W.entries, w, "old"), W.recorded, "R1") === a).length;
say(f === 12, `the forester of the trial: ${f} of 12`);
process.exit(bad ? 1 : 0);
