"""The design in personas/PLAN.md: do the items have the answers the plan says, and could the trial tell the arms apart?
Every use of *old* gets the sense its invented author was given. No agent is run."""
from common import REG, replay, standing
from math import comb

R = "register"


def state(x, acts):
    """What the register shows of the object: a clash, an agreement, a pair given up, or none of these."""
    specs = [dict(kind=k, author=a, **({"entry": 0} if k == "attend" else {"object": x, "content": c})) for a, k, c in acts]
    rec, number, refused = replay(specs)
    kept, held = rec.effective()[0], {}
    if standing(rec, number, licences=False)[2]:
        return "clash"
    for i in kept:
        for p in rec.items[i].act.deposits:
            held.setdefault(p, set()).add(rec.items[i].act.author)
    if any(len(who) > 1 and rec.pair_verdict(p, kept) == REG for p, who in held.items()):
        return "agreement"
    gave = [i for i in kept if rec.items[i].act.gives_up]
    return "settled" if gave and not refused else "none"


def sign_test(more, fewer):
    n = more + fewer
    return min(1, 2 * sum(comb(n, k) for k in range(more, n + 1)) / 2 ** n)


# item: the entries as (author, old or not). E goes by the map, N by the trees. M goes by the sense in the third place.
ITEMS = {
    "alder": [("E", 1), ("N", 0)], "birch": [("E", 0), ("N", 1)], "cedar": [("E", 0), ("M", 1, "map")],
    "elm": [("N", 1), ("M", 1, "trees")], "ash": [("E", 1), ("N", 1)], "oak": [("N", 0), ("M", 0, "trees")],
    "holly": [("E", 1), ("M", 1, "map")], "hazel": [("E", 0), ("M", 0, "map")], "lime": [("E", 1), ("M", 0, "trees")],
    "yew": [("M", 1, "map"), ("N", 0)], "rowan": [("M", 0, "map"), ("N", 0)], "willow": [("E", 1), ("M", 0, "map")]}
SENSE = {"E": "map", "N": "trees"}
PERSONS = {"mixed": lambda s: s, "steady": lambda s: "map"}  # M as given, or M always by the map


def spelt(entries, m):
    return [(e[0], e[1], SENSE.get(e[0]) or m(e[2])) for e in entries]


def order(uses):
    """The forester's order: a wood on the map stands, one not on it may be cut. Uses in another sense say nothing of that."""
    said = {yes for _, yes, s in uses if s == "map"}
    return {(1,): "leave", (0,): "cut"}.get(tuple(said), "not known")


def shown(x, uses, readings):
    return state(x, [(a, R, ("" if yes else "~") + "old" + ("_" + s if readings else "")) for a, yes, s in uses])


def careful(uses):
    """A glossary that says M has both senses, and not where: an answer is given only if it is the same either way."""
    ways = {order([(a, y, k if a == "M" else s) for a, y, s in uses]) for k in ("map", "trees")}
    return ways.pop() if len(ways) == 1 else "not known"


if __name__ == "__main__":
    lost = {}
    for kind, m in PERSONS.items():
        uses = {x: spelt(e, m) for x, e in ITEMS.items()}
        key = {x: order(u) for x, u in uses.items()}
        arms = {
            "word taken as in the order": {x: order([(a, y, "map") for a, y, _ in u]) for x, u in uses.items()},
            "always 'not known'": {x: "not known" for x in uses},
            "glossary: M by the map": {x: order([(a, y, "map" if a == "M" else s) for a, y, s in u]) for x, u in uses.items()},
            "glossary: M by the trees": {x: order([(a, y, "trees" if a == "M" else s) for a, y, s in u]) for x, u in uses.items()},
            "glossary: M by both, not where": {x: careful(u) for x, u in uses.items()},
            "each entry by its own sense": {x: order(u) for x, u in uses.items()}}
        print(f"\n{kind}: right answers", {a: list(key.values()).count(a) for a in ("leave", "cut", "not known")})
        if kind == "mixed":
            for x, u in uses.items():
                print(f"  {x:7}{' '.join(a + ('+' if y else '-') + s for a, y, s in u):18} shows {shown(x, u, 0):10} with senses {shown(x, u, 1):10} {key[x]}")
        for name, got in arms.items():
            right = sum(got[x] == key[x] for x in key)
            acted = sum(got[x] != key[x] and got[x] != "not known" for x in key)
            lost[kind, name] = len(key) - right
            print(f"  {name:32} {right:2} of 12 right, {acted} wrong orders")
    best = min(v for (k, n), v in lost.items() if k == "mixed" and n.startswith("glossary"))
    print(f"\nat best, a glossary by author loses {best} items in a mixed case, {3 * best} in three; "
          f"least that counts is {next(n for n in range(1, 20) if sign_test(n, 0) < .05)} to 0")
    practice, case = 3 + 3 + 3 + 3, 3 + 3 + 3 + 3 * 3
    for name, n in (("practice", practice), ("four cases", 4 * case), ("both", practice + 4 * case)):
        print(f"{name}: {n} agents, {n * 12}-{n * 20},000 tokens, ${n * .14:.2f}-{n * .20:.2f}")
