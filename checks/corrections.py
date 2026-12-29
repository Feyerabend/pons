"""Corrections that miss: two claims, one against them, and an act that takes the claim back, in every way of reading the word.
The Court's cases are real and the paper gives their sources. The entries are made up from them."""
from collections import Counter
from common import *

# (who, kind, content without its sign, denied?). The last has seen the other three. The others have seen nobody here,
# and it makes no difference if they have, since only the last act needs anything.
WORD = "jurisdictional"
COURT = [("Bain_1887", "register", False), ("Lamar_1916", "register", True),
         ("Fourth_Circuit_2001", "register", False), ("Cotton_2002", "give_up", False)]
AS_COTTON_SAYS = (0, 1, 1, 1)  # Bain's sense, and "what the term means today"


def sortings(n):
    """Every way of sorting n uses into groups."""
    def go(prefix, top):
        if len(prefix) == n:
            yield tuple(prefix)
            return
        for k in range(top + 2):
            yield from go(prefix + [k], max(top, k))
    return list(go([], -1))


def look(entries, sorting):
    """Is the last act kept, is there a clash, and which claims stand? A failed act is struck, as in the paper."""
    acts = [dict(kind=k, author=who, object="defect", content=("~" if no else "") + f"{WORD}_{s}")
            for (who, k, no), s in zip(entries, sorting)]
    last = len(acts) - 1
    full = acts[:last] + [dict(kind="attend", author=acts[last]["author"], entry=i) for i in range(last)] + acts[last:]
    rec, number, refused = replay(full)
    kept, _, clashes, _ = standing(rec, number, licences=False)
    performed = len(full) - 1 not in refused and len(full) - 1 in kept
    taken = {acts[last]["content"]} if performed else set()
    return performed, bool(clashes), [a["author"] for a in acts[:last] if a["content"] not in taken]


def count(entries):
    return Counter(look(entries, s)[:2] for s in sortings(len(entries)))


if __name__ == "__main__":
    for title, s in (("as written, one sense", (0, 0, 0, 0)), ("as Cotton says", AS_COTTON_SAYS),
                     ("the Fourth Circuit with Bain", (0, 1, 0, 1)), ("Cotton in a sense of its own, the others alike", (0, 0, 0, 1))):
        done, clash, stand = look(COURT, s)
        print(f"{title}: the overruling is {'performed' if done else 'struck'}, {'a clash' if clash else 'no clash'}, "
              f"still standing: {'; '.join(stand)}")
    c = count(COURT)
    names = {(True, False): "performed, no clash", (False, False): "struck, no clash",
             (False, True): "struck, and a clash", (True, True): "performed, and a clash"}
    print(f"\nof {sum(c.values())} ways:", ", ".join(f"{c[k]} {v}" for k, v in names.items()))
    three = [COURT[0], COURT[1], COURT[3]]
    print("without the Fourth Circuit, as Cotton says:", "performed" if look(three, (0, 1, 1))[0] else "struck")
    robinson = [dict(kind="register", author="Robinson_1960", object="time_limit", content=WORD),
                dict(kind="register", author="Eberhart_2005", object="time_limit", content="~" + WORD)]
    apart = [dict(robinson[0], content=WORD + "_1960"), dict(robinson[1], content=f"~{WORD}_today")]
    for title, acts in (("as written", robinson), ("with readings", apart)):
        rec, number, _ = replay(acts)
        print(f"Robinson and Eberhart, {title}:", "a clash" if standing(rec, number, licences=False)[2] else "nothing")
    want = {(True, False): 6, (False, False): 4, (False, True): 3, (True, True): 2}
    ok = dict(c) == want and look(COURT, AS_COTTON_SAYS)[:2] == (True, False) and not look(three, (0, 1, 1))[0]
    sys.exit(0 if ok else "not as the paper says")
