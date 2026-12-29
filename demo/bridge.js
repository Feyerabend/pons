// What the register shows, as written and with the readings. Used by play.html and, against the Python program, by check.mjs.
// `read` is {number of the entry: reading}. An entry that is not there has not been answered for, and may go by anything.
"use strict";
var BRIDGE = {
  // [[number, entry], ...] about one box for one wood
  box(entries, wood, word) { return entries.map((e, i) => [i, e]).filter(([, e]) => e.wood === wood && e.word === word); },

  // As written: every entry reads the word alike.
  written(box) {
    if (new Set(box.map(([, e]) => e.yes)).size > 1) return "disagreement";
    return new Set(box.map(([, e]) => e.author)).size > 1 ? "agreement" : "alone";
  },

  // With the readings: real if some pair is known to read the word alike, verbal if every pair is known not to, otherwise undecided.
  shown(box, read) {
    const kind = this.written(box);
    if (kind === "alone") return "alone";
    const pairs = [];
    for (const [i, a] of box) for (const [j, b] of box)
      if (i < j && (kind === "disagreement" ? a.yes !== b.yes : a.author !== b.author)) pairs.push([read[i], read[j]]);
    if (pairs.some(([p, q]) => p !== undefined && p === q)) return "real";
    return pairs.every(([p, q]) => p !== undefined && q !== undefined) ? "verbal" : "undecided";
  },

  // The order protects what is on the map. An answer is given only if it is the same however the unanswered entries turn out.
  forester(box, read, map) {
    const open = box.filter(([i]) => read[i] === undefined), got = new Set();
    for (let n = 0; n < 2 ** open.length; n++) {
      const says = new Set(box.filter(([i]) => read[i] === map || open.some(([j], k) => j === i && n >> k & 1)).map(([, e]) => e.yes));
      got.add(says.size !== 1 ? "not known" : says.has(true) ? "leave" : "cut");
    }
    return got.size === 1 ? [...got][0] : "not known";
  }
};
