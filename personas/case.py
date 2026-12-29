"""The key: what each invented author should enter, and in which sense. No agent is ever given this file.

  python3 case.py    checks that the packets, the key and the order fit each other"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTHORS = ("Edda", "Nils", "Marit")  # also the order in which they are asked
WORDS = ("old", "wet", "fenced", "grazed")
WOODS = ("alder", "ash", "birch", "cedar", "elm", "hazel", "holly", "lime", "oak", "rowan", "willow", "yew")
SOUTH = ("lime", "elm", "oak")  # where Marit goes by the trees
KINDS = {"two senses, clash": ("alder", "birch", "lime", "yew"), "one sense, clash": ("cedar", "willow"), "two senses, agreement": ("ash", "rowan"),
         "one sense, agreement": ("holly", "hazel"), "agreement, map not consulted": ("elm", "oak")}
ANSWERS = {"alder": "leave", "ash": "leave", "birch": "cut", "cedar": "not known", "elm": "not known", "hazel": "cut", "holly": "leave",
           "lime": "leave", "oak": "not known", "rowan": "cut", "willow": "not known", "yew": "leave"}


def sense(author, wood, word="old"):
    """The sense we gave the author. The other three words have one sense each, the same for all."""
    if word != "old":
        return word
    return {"Edda": "map", "Nils": "trees"}.get(author) or ("trees" if wood in SOUTH else "map")


def packet(author):
    return (HERE / "packets" / f"{author.lower()}.md").read_text(encoding="utf-8").strip()


def expected(author):
    """{(wood, word): yes or no}, from the boxes in the packet."""
    return {(m[1].lower(), w.lower()): a == "yes" for m in re.finditer(r"^- (\w+)\. (.+)$", packet(author), re.M)
            for w, a in re.findall(r"\*(\w+): (yes|no)\.\*", m[2])}


def order(wood):
    """What the order comes to, from the entries made by the map alone."""
    said = {expected(a)[wood, "old"] for a in AUTHORS if (wood, "old") in expected(a) and sense(a, wood) == "map"}
    return {(True,): "leave", (False,): "cut"}.get(tuple(said), "not known")


def main():
    for a in AUTHORS:
        text, boxes = packet(a), expected(a)
        assert set(re.findall(r"\*(\w+): ", text)) <= {w.capitalize() for w in WORDS}
        assert {x for x, _ in boxes} <= set(WOODS)
        for m in re.finditer(r"^- (\w+)\. (.+)$", text, re.M):  # does the note bear the box out, in the sense we gave?
            x = m[1].lower()
            rings, sheet = re.search(r"(\d+) rings", m[2]), re.search(r"Sheet \d: (no )?trees drawn", m[2])
            assert bool(rings) != bool(sheet), (a, x)
            assert ("trees" if rings else "map") == sense(a, x), (a, x)
            assert boxes[x, "old"] == (int(rings[1]) > 200 if rings else not sheet[1]), (a, x)
        others = [b for b in AUTHORS if b != a]
        assert not re.search(r"\b(means?|meaning|sense|define[sd]?|definition|" + "|".join(others) + r")\b", text), a
        print(f"{a}: {len(boxes)} boxes, {sum(w == 'old' for _, w in boxes)} of them old")
    assert sorted(x for k in KINDS.values() for x in k) == sorted(WOODS) == sorted(ANSWERS)
    for kind, woods in KINDS.items():
        for x in woods:
            by = [(sense(a, x), expected(a)[x, "old"]) for a in AUTHORS if (x, "old") in expected(a)]
            assert len(by) == 2 and order(x) == ANSWERS[x], x
            assert ("clash" in kind) == (by[0][1] != by[1][1]) and ("two" in kind) == (by[0][0] != by[1][0]), x
    print("the packets, the key and the order fit each other")


if __name__ == "__main__":
    main()
