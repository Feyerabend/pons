"""Writes woods.js, what the playground shows, from the trial's files (personas/round-1), and cases.json, what the Python program says of
random ways to read the entries, for check.mjs. Run it again if the trial's files change. No agent is run."""
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = HERE.parent / "personas" / "round-1"
sys.path[:0] = [str(HERE.parent / "checks"), str(HERE.parent / "package"), str(HERE.parent / "personas")]
import common  # noqa: F401  (finds registrum)
from pons import registers as reg

SHORT = {"R1": "trees on the map of 1650", "R5": "a trunk with over 200 rings",
         "R2": "water on the path in May", "R3": "cattle in since the autumn",
         "R4": "no gap in the fence"}


def answers():
    """({reading: [word, sentence]}, {entry: reading}) as the three agents gave them."""
    readings, held = {}, {}
    for f in sorted((ROUND / "audits").glob("*/[EMN]*.jsonl")):
        for e in map(json.loads, f.read_text(encoding="utf-8").splitlines()):
            if e["act"] == "precize":
                readings[e["id"]] = [f.parent.name, e["body"]]
            elif e["act"] == "holder":
                held[int(re.search(r"q(\d+)", e["object"])[1])] = e["value"].split(":")[1]
    return readings, held


def forester():
    """{wood: answer} from the forester who had the bridge's report."""
    text = (ROUND / "forester-bridge.jsonl").read_text(encoding="utf-8")
    return dict(re.findall(r"(\w+) \| (leave|cut|not known) \|", text.replace("\\n", "\n")))


if __name__ == "__main__":
    acts = json.loads((ROUND / "records" / "woods.json").read_text(encoding="utf-8"))["specs"]
    assert all(a["kind"] == "register" for a in acts)
    readings, held = answers()
    notes = {}
    for name in ("edda", "marit", "nils"):
        notes[name.title()] = {m[1].lower(): m[2] for m in re.finditer(r"^- (\w+)\. (.*)$", (HERE.parent / "personas" / "packets" / f"{name}.md").read_text(encoding="utf-8"), re.M)}
    entries = [dict(author=a["author"], wood=a["object"], word=a["content"].lstrip("~"), yes=not a["content"].startswith("~"),
                    note=notes[a["author"]][a["object"]].replace("*", "")) for a in acts]
    data = dict(entries=entries, readings={r: dict(word=w, short=SHORT[r], full=b) for r, (w, b) in sorted(readings.items())}, recorded=held, forester=forester())
    (HERE / "woods.js").write_text("// Made by export.py from personas/round-1. Do not edit.\nvar WOODS = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")

    rnd, cases = random.Random(1), []
    for n in range(400):
        read = {i: rnd.randrange(3) for i in range(len(acts))}
        spelt = acts
        for w in sorted({e["word"] for e in entries}):
            spelt = reg.read_as(spelt, w, {i: g for i, g in read.items() if entries[i]["word"] == w})
        got = {"disagreement": set(), "agreement": set()}
        for kind, x, c in reg.shows(spelt):
            got[kind].add(f"{x} {re.match('[a-z]+', c.lstrip('~'))[0]}")
        cases.append(dict(read=read, **{k: sorted(v) for k, v in got.items()}))
    plain = {k: sorted(f"{x} {c.lstrip('~')}" for kind, x, c in reg.shows(acts) if kind == k) for k in ("disagreement", "agreement")}
    (HERE / "cases.json").write_text(json.dumps(dict(plain=plain, cases=cases)), encoding="utf-8")
    print(len(entries), "entries,", len(held), "answers,", len(cases), "cases;", data["forester"], [i for i in range(len(entries)) if i not in held])
