"""A register: its acts as text that can be quoted, and what it shows when entries read a word differently."""
import functools
import hashlib
import itertools
import json
import re
from pathlib import Path

from registrum.content import content, negation_of
from registrum.core import LIVE, REG, RESIDUE, Authority, Record, Refused, fmt_pair
from registrum.service import Service, build

CITES = ("entry", "issuing_entry")  # the two fields by which an entry cites another
SAYS = {"register": "registers", "give_up": "gives up", "undertake": "undertakes", "eliminate": "eliminates", "attend": "attends to",
        "infer_from_absence": "says no, from absence, to", "eliminate_from_absence": "eliminates, from absence,",
        "reestablish": "re-establishes", "withdraw": "withdraws", "notice": "notices", "uptake": "takes up", "retract": "retracts"}
WAY = "_PONSREADING"  # put after a word, with a number, while a way of reading it is tried; never shown
MOST = 9  # uses of the word about one object: nine can be read in 21,147 ways, ten in 115,975


class TooMany(ValueError):
    pass


def load(path):
    """The acts of a register's file, in order. An entry that registrum itself refuses means that it is not a register."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    acts = (data.get("specs") or data.get("entries")) if isinstance(data, dict) else None
    if not isinstance(acts, list) or not all(isinstance(a, dict) for a in acts):
        raise ValueError(f"{path} is not a register: it has no list of entries")
    if data.get("model"):
        raise ValueError(f"{path} has a model of its own (W and V), which this program does not take into account")
    odd = {a.get("kind") for a in acts} - set(SAYS)
    if odd:
        raise ValueError(f"{path} is not a register: unknown acts {sorted(map(str, odd))}")
    refused = replay(acts)[2]
    if refused:
        i, why = min(refused.items())
        raise ValueError(f"{path}: registrum refuses entry [{i}]: {why}")
    return acts


def says(i, a):
    """An entry in words."""
    what = f"{a['object']}⟨{a['content']}⟩" if "object" in a else f"[{a['entry']}]" if "entry" in a else a.get("licence") or a["content"]
    return f"[{i}] {a['author']} {SAYS[a['kind']]} {what}"


def lines(acts):
    """The register as a text, one entry to a line: entry n is on line n + 1. Each line ends in a hash of the entry, of its
    author's entry before it and of the entry it cites, so that a quotation of the whole line fits this register alone."""
    last, at, out = {}, [], []
    for i, a in enumerate(acts):
        body = {"log": a["author"], "prev": last.get(a["author"]), "act": {k: at[int(v)] if k in CITES else v for k, v in a.items()}}
        h = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        last[a["author"]] = h
        at.append(h)
        out.append(f"{says(i, a)} · sha256 {h}")
    return out


def replay(acts):
    """The acts on a new record. What registrum refuses is left out, and so is an act that cites one left out.
    Returns the record, the number each entry on it had among the acts, and what was refused and why."""
    rec, at, refused = Record(), {}, {}
    for i, act in enumerate(acts):
        act = dict(act)
        if any(int(act[k]) not in at for k in CITES if k in act):
            refused[i] = "it cites an entry that is not there"
            continue
        for k in CITES:
            if k in act:
                act[k] = at[int(act[k])]
        try:
            at[i] = rec.append(build(act), act).idx
        except (Refused, ValueError) as x:
            refused[i] = str(x)
    return rec, {v: k for k, v in at.items()}, refused


def plain(s):
    return re.sub(WAY + r"\d+", "", s)


def pair(p):
    """The object and the content of a pair, as they were spelt."""
    return tuple(plain(fmt_pair(p))[:-1].split("⟨", 1))


def shows(acts):
    """What the register shows at the end: {(kind, object, content)}, where kind is disagreement, agreement or settled."""
    rec, _, _ = replay(acts)
    kept = rec.effective()[0]
    view = Service()
    view.rec = rec
    out = {("disagreement", c["object"], plain(c["contents"][0]).lstrip("~"))
           for c in view.locate()["object_held_under_a_content_and_its_negation"]}
    out |= {("disagreement", *pair(p)) for p in rec.pairs(kept) if rec.pair_verdict(p, kept) == RESIDUE}
    by, gone = {}, set()
    for i in kept:
        for p in rec.items[i].act.deposits:
            by.setdefault(p, set()).add(rec.items[i].act.author)
        gone |= set(rec.items[i].act.gives_up)
    held = {p: who for p, who in by.items() if rec.pair_verdict(p, kept) == REG}
    spelt = {pair(p) for p in held}
    # what is still open, or still held under another reading, is not settled
    out |= {("settled", *pair(p)) for p in gone if pair(p) not in spelt and rec.pair_verdict(p, kept) != RESIDUE}
    for p, who in held.items():
        x, c = pair(p)
        if len(who) > 1 and ("disagreement", x, c.lstrip("~")) not in out:
            out.add(("agreement", x, c))
    return out


def undertaken(acts):
    """The disagreements the register does not show, and would if what is undertaken, and not taken back, were registered:
    for each, the claims in it that are only undertaken, with the entries that undertake them. An undertaking counts here
    as a registration would: a later give-up by someone who has seen it settles it, and one by someone who has not
    leaves it open. It is left out if its author has registered the pair too, unless the author had seen that given up
    when undertaking it: then the undertaking is all there is of the claim."""
    rec, number, _ = replay(acts)
    kept = rec.effective()[0]
    claims = {}

    def registered(i, p):
        """Has the author of entry i registered the pair, and not seen it given up since when writing i?"""
        given_up = [j for j in rec.items[i].down & kept if p in rec.items[j].act.gives_up]
        return any(p in rec.items[k].act.deposits and not any(rec.less(k, j) for j in given_up)
                   for k in rec.share(rec.items[i].act.author) if k in kept)

    for i in kept:
        a = rec.items[i].act
        if a.undertakes and a.retracts is None and rec.licence_verdict(Authority(a.author, *a.undertakes), kept) == LIVE \
                and not registered(i, a.undertakes):
            claims.setdefault(a.undertakes, set()).add(i)

    def verdict(p):
        """The pair's standing, with the undertakings read as registrations."""
        gone = {i for i in kept if p in rec.items[i].act.gives_up and p not in rec.items[i].act.deposits}
        last = rec.maximal(gone | {i for i in kept if p in rec.items[i].act.deposits} | claims.get(p, set()))
        return RESIDUE if len({i in gone for i in last}) == 2 else REG if last and last[0] not in gone else None

    out, shown = {}, shows(acts)
    pairs = rec.pairs(kept) | set(claims)
    for (x, c), who in claims.items():
        item = ("disagreement", x, plain(c).lstrip("~"))
        if item in shown or rec.pair_verdict((x, c), kept) == REG:
            continue
        stands = verdict((x, c))
        if stands == RESIDUE or stands == REG and any(
                y == x and (d == negation_of(c) or c == negation_of(d)) and verdict((y, d)) == REG for y, d in pairs):
            out.setdefault(item, {}).setdefault(plain(c), set()).update(number[i] for i in who)
    return out


def with_undertaken(acts):
    return shows(acts) | set(undertaken(acts))


def concern(acts, x, c):
    """The entries that write the content, or its negation, of the object."""
    return [i for i, a in enumerate(acts) if a.get("object") == x and content(a["content"]).lstrip("~") == c.lstrip("~")]


def atom(word):
    return re.compile(rf"(?<![A-Za-z0-9_]){re.escape(word)}(?![A-Za-z0-9_])")


def uses(acts, word, x):
    """The entries about the object that use the word."""
    return [i for i, a in enumerate(acts) if a.get("object") == x and atom(word).search(a["content"])]


def groupings(n):
    """Every way of putting n things in groups: (0, 0, 1) puts the first two together and the third by itself."""
    def go(done, groups):
        if len(done) == n:
            yield tuple(done)
            return
        for g in range(groups + 1):
            yield from go(done + [g], max(groups, g + 1))
    yield from go([], 0)


def read_as(acts, word, reading):
    """The acts, with the word spelt after its reading in each entry that `reading` gives one."""
    out = [dict(a) for a in acts]
    for i, r in reading.items():
        out[i]["content"] = atom(word).sub(f"{word}{WAY}{r}", out[i]["content"])
    return out


@functools.lru_cache(maxsize=64)  # a server goes on for long, and a register can grow meanwhile
def _seen(acts, word, x, look):
    """What there is to see for each way of reading the word in the entries about the object. The items about one object share it."""
    acts = json.loads(acts)
    at = uses(acts, word, x)
    if len(at) > MOST:
        raise TooMany(f"{len(at)} entries about {x} use it, and more than {MOST} can be read in too many ways to try")
    return {g: look(read_as(acts, word, dict(zip(at, g)))) for g in groupings(len(at))}


def conditions(acts, word, item):
    """What it takes for the item to stay: [(entries that read the word alike, entries that do not read it as they do)].
    One of these is enough, and without any of them it is gone. Only the entries about the item's object are asked, in every
    way they can read the word. The second part is empty wherever sets of entries that read alike tell the whole story.
    They do not when an author gives up a claim and registers its denial: with one reading in both the first
    claim is settled, but if only the denial is about that reading, the two still clash."""
    at = uses(acts, word, item[1])
    look = shows if item in shows(acts) else with_undertaken  # an item the register does not show: with what is undertaken
    ways = {g: item in found for g, found in _seen(json.dumps(acts), word, item[1], look).items()}
    met = lambda g, s, t: len({g[i] for i in s}) == 1 and all(g[i] != g[s[0]] for i in t)
    some = lambda things: (s for n in range(len(things) + 1) for s in itertools.combinations(things, n))
    for otherwise in (False, True):
        found = []
        choices = [(s, t) for s in some(range(len(at))) if s
                   for t in (some([i for i in range(len(at)) if i not in s]) if otherwise else [()])]
        for s, t in sorted(choices, key=lambda c: len(c[0]) + len(c[1])):
            if not any(set(a) <= set(s) and set(b) <= set(t) for a, b in found) and all(stays for g, stays in ways.items() if met(g, s, t)):
                found.append((s, t))
        if all(stays == any(met(g, s, t) for s, t in found) for g, stays in ways.items()):
            return [([at[i] for i in s], [at[i] for i in t]) for s, t in found]
    raise ValueError(f"{item}: no such conditions tell the whole story")
