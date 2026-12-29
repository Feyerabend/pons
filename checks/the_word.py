"""Does a disagreement turn on a word? For each pair a trial record leaves open, and each clash, every way the entries
about that object could read a word in it: only who reads it as whom, so no list of readings is needed.
With --all, every way that every entry using the word could read it (about three minutes)."""
from common import *
import random
from functools import partial

ATOM = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"


def groupings(n):
    """Every way of putting n things in groups: (0, 0, 1) puts the first two together and the third by itself."""
    def go(done, groups):
        if len(done) == n:
            yield tuple(done)
            return
        for g in range(groups + 1):
            yield from go(done + [g], max(groups, g + 1))
    yield from go([], 0)


def uses(acts, word, obj=None):
    """The entries that use the word, all of them or those about one object."""
    return [i for i, a in enumerate(acts) if re.search(ATOM.format(word), a.get("content", "")) and obj in (None, a.get("object"))]


def read_as(acts, word, reading):
    """The acts, with each entry's use of the word spelt after the reading that entry goes by."""
    out = [dict(a) for a in acts]
    for i, r in reading.items():
        out[i]["content"] = re.sub(ATOM.format(word), f"{word}_r{r}", out[i]["content"])
    return out


def unsettled(acts):
    """What is open or clashes at the end, spelt as it was before the readings were put on; and the acts refused."""
    rec, number, refused = replay(acts)
    _, pairs, clashes, _ = standing(rec, number, licences=False)
    found = {p for p, _ in pairs} | {f"{x}⟨{' / '.join(cs)}⟩" for x, cs in clashes}
    return {re.sub(r"_r\d+(?![A-Za-z0-9_])", "", p) for p in found}, refused


def must_agree(acts, word, what):
    """The entries about the object that must read the word alike if `what` is to be open; in how many of the ways it is;
    and whether their reading it alike is also enough."""
    at = uses(acts, word, what.split("⟨")[0])
    ways = {g: what in unsettled(read_as(acts, word, dict(zip(at, g))))[0] for g in groupings(len(at))}
    pairs = [(i, j) for i in range(len(at)) for j in range(i) if all(g[i] == g[j] for g, open_ in ways.items() if open_)]
    enough = all(open_ == all(g[i] == g[j] for i, j in pairs) for g, open_ in ways.items())
    return sorted({at[i] for p in pairs for i in p}), sum(ways.values()), len(ways), enough


def holds(record, word, what, need, way):
    """In this way of reading every use of the word: is `what` open just when the entries in `need` read it alike?"""
    acts = acts_of(record)
    reading = dict(zip(uses(acts, word), way))
    return (what in unsettled(read_as(acts, word, reading))[0]) == (len({reading[i] for i in need}) == 1)


def the_rest(record, word, what, need, every):
    """Do the entries about other objects change it? Every way, or 200 at random with `need` alike and 200 without."""
    at = uses(acts_of(record), word)
    if every:
        ways = list(groupings(len(at)))
    else:
        rnd = random.Random(3)
        ways = [[rnd.randrange(len(at)) for _ in at] for _ in range(400)]
        for w in ways[:200]:
            for i in need:
                w[at.index(i)] = w[at.index(need[0])]
    return sum(spread(partial(holds, record, word, what, need), ways)), len(ways)


def agreements(path):
    """The pairs that two or more authors have registered and nobody disputes at the end: not given up, open or in a clash."""
    rec, number, _ = replay(acts_of(path))
    kept, by = rec.effective()[0], {}
    for i in kept:
        for p in rec.items[i].act.deposits:
            by.setdefault(p, set()).add(rec.items[i].act.author)
    clash = {f"{x}⟨{c}⟩" for x, cs in standing(rec, number, licences=False)[2] for c in cs}
    return [fmt_pair(p) for p, who in by.items() if len(who) > 1 and rec.pair_verdict(p, kept) == REG and fmt_pair(p) not in clash]


# One small case for each of the card's verdicts. w|A is the word in reading A; as written, the bar and the A are left out.
VERDICTS = {
    "1a pseudo-disagreement": [("Ann", "register", "x", "w|A"), ("Bo", "register", "x", "~w|B")],
    "1b pseudo-agreement": [("Ann", "register", "x", "w|A"), ("Bo", "register", "x", "w|B")],
    "2 real disagreement": [("Ann", "register", "x", "w|A"), ("Bo", "register", "x", "~w|A")],
    "3 equivocation": [("Ann", "register", "x", "w|A"), ("Ann", "register", "y", "w|B")],
    "4 rule and property part": [("Ann", "register", "x", "p"), ("Bo", "register", "x", "~q")],
    "5 pseudo-alternatives": [("Ann", "register", "x", "p"), ("Bo", "register", "x", "q")]}


def shown(case, readings):
    """What the register shows of a case: clashes, and pairs held by two; or nothing."""
    acts = [dict(kind=k, author=a, object=x, content=re.sub(r"\|(\w)", r"_\1" if readings else "", c)) for a, k, x, c in case]
    rec, number, _ = replay(acts)
    clash = [f"clash {x}⟨{' / '.join(cs)}⟩" for x, cs in standing(rec, number, licences=False)[2]]
    held = {}
    for a in acts:
        held.setdefault(f"{a['object']}⟨{a['content']}⟩", set()).add(a["author"])
    return "; ".join(clash + [f"{p} held by two" for p, who in held.items() if len(who) > 1]) or "nothing"


if __name__ == "__main__":
    every, fine, quiet = "--all" in sys.argv, True, []
    for path in RECORDS:
        acts = acts_of(path)
        name, found = path.stem, sorted(unsettled(acts)[0])
        if not found:
            quiet.append(name)
        for what in found:
            for word in sorted(set(re.findall(r"[a-z]\w*", what.split("⟨", 1)[1]))):
                need, k, n, enough = must_agree(acts, word, what)
                right, tried = the_rest(path, word, what, need, every)
                fine &= enough and right == tried
                who = ", ".join(f"[{i}] {acts[i]['author']}" for i in need)
                print(f"{name}: {what} is open if {who} read `{word}` alike{', and only then' if enough else ''} ({k} of {n} ways)")
                print(f"  the {len(uses(acts, word))} entries that use the word, read in {tried} ways{'' if every else ' picked at random'}: so in {right}")
    print(f"nothing open and no clash at the end of the other {len(quiet)}: {', '.join(quiet)}")

    acts = acts_of("pluto-1")
    at = [i for i in uses(acts, "planet", "pluto") if acts[i]["kind"] in ("register", "give_up")]
    print(f"pluto-1, where the Commission's give-up [47] settled a clash on pluto⟨planet⟩; the ways {at} can read the word:")
    seen = {}
    for g in groupings(len(at)):
        found, refused = unsettled(read_as(acts, "planet", dict(zip(at, g))))
        back = any(p.startswith("pluto⟨planet") for p in found)
        seen.setdefault(f"{'the clash is back' if back else 'no clash'}, the give-up {'refused' if 47 in refused else 'performed'}", []).append(g)
    for what, ways in sorted(seen.items()):
        print(f"  {what}: {len(ways)} of {sum(map(len, seen.values()))}")

    shared = [p for path in RECORDS for p in agreements(path)]
    print(f"pairs that two or more authors have registered and nobody disputes at the end: {len(shared)} in the {len(RECORDS)} records, {len(set(shared))} of them different")
    print(f"  uranus⟨planet⟩ is one in: {', '.join(p.stem for p in RECORDS if 'uranus⟨planet⟩' in agreements(p))}")
    print("the card's verdicts in a register, made-up cases: as written | with the readings")
    for name, case in VERDICTS.items():
        print(f"  {name}: {shown(case, False)} | {shown(case, True)}")
    sys.exit(not fine)
