"""Shared by the checks. They read precize and registrum, beside this folder or where PRECIZE and REGISTRUM point,
and change neither: whatever a check writes goes to a temporary folder."""
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True


def repo(name):
    p = Path(os.environ.get(name.upper(), Path(__file__).resolve().parents[2] / name))
    if not (p / "server").is_dir():
        sys.exit(f"No {name} at {p}. Set {name.upper()} to its folder.")
    return p


PRECIZE, REGISTRUM = repo("precize"), repo("registrum")
sys.path[:0] = [str(PRECIZE / "server"), str(REGISTRUM / "server")]

from registrum.core import REG, RESIDUE, Record, Refused, fmt_pair  # noqa: E402
from registrum.service import Service, build  # noqa: E402

RECORDS = sorted((REGISTRUM / "trials" / "records").glob("*.json"))
AUDITS = sorted(p for p in (PRECIZE / "server" / "data").iterdir() if p.is_dir())
CITES = ("entry", "issuing_entry")  # the two fields by which a register entry cites another
SAYS = {"register": "registers", "give_up": "gives up", "undertake": "undertakes", "eliminate": "eliminates", "attend": "attends to",
        "infer_from_absence": "says no, from absence, to", "reestablish": "re-establishes", "withdraw": "withdraws",
        "notice": "notices", "uptake": "takes up", "retract": "retracts"}


def acts_of(record):
    """The acts of a trial record, by its name or its file, in the order they were written."""
    p = record if isinstance(record, Path) else REGISTRUM / "trials" / "records" / f"{record}.json"
    return json.loads(p.read_text(encoding="utf-8"))["specs"]


def as_text(acts, hashes):
    """A register as a text, one entry to a line, so that precize can check a quotation of it word for word."""
    for i, (a, h) in enumerate(zip(acts, hashes)):
        what = (f"{a['object']}⟨{a['content']}⟩" if "object" in a else f"[{a['entry']}]" if "entry" in a
                else a.get("licence") or a["content"])
        yield f"[{i}] {a['author']} {SAYS[a['kind']]} {what} · sha256 {h}"


def replay(acts):
    """The acts on a new record. What the core refuses is left out, and so is an act that cites one left out.
    Returns the record, the number each entry on it had among the acts, and what was refused and why."""
    rec, at, refused = Record(), {}, {}
    for i, act in enumerate(acts):
        act = dict(act)
        if any(int(act[k]) not in at for k in CITES if k in act):
            refused[i] = "cites an act that was left out"
            continue
        for k in CITES:
            if k in act:
                act[k] = at[int(act[k])]
        try:
            at[i] = rec.append(build(act), act).idx
        except Refused as x:
            refused[i] = str(x)
    return rec, {v: k for k, v in at.items()}, refused


def standing(rec, number, licences=True):
    """What a register reports at the end: entries kept, open pairs with their last writers, clashes, licences.
    The licences take the longest to work out, and can be left out."""
    kept, _ = rec.effective()
    open_pairs = set()
    for p in rec.pairs(kept):
        if rec.pair_verdict(p, kept) == RESIDUE:
            writers = [i for i in kept if p in rec.items[i].act.deposits + rec.items[i].act.gives_up]
            open_pairs.add((fmt_pair(p), frozenset(number[i] for i in rec.maximal(writers))))
    view = Service()
    view.rec = rec
    clashes = view.locate()["object_held_under_a_content_and_its_negation"]
    return (frozenset(number[i] for i in kept), frozenset(open_pairs),
            frozenset((c["object"], tuple(c["contents"])) for c in clashes),
            tuple((k, v["over the effective record"]) for k, v in view.status()["licences"].items()) if licences else ())


def any_order(before, rnd):
    """A random order of arrival: `before[i]` is the set of entries that must come before entry i."""
    order, done = [], set()
    while len(order) < len(before):
        i = rnd.choice([i for i in range(len(before)) if i not in done and before[i] <= done])
        order.append(i)
        done.add(i)
    return order


def spread(f, things):
    """f over the things, on several processes."""
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        return list(pool.map(f, things))
