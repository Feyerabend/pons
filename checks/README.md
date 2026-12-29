# The checks behind the paper

Six small programs, and `common.py`, which they share. They need Python 3.10 and nothing else but registrum, which they look for beside this
repository (`../../registrum`), or where the environment variable `REGISTRUM` points. They read it and do not change it.

| Program | What it asks |
|---|---|
| `the_word.py` | Which entries must read a word alike for a disagreement to be one? |
| `readings.py` | Do the statements in the paper hold on random records, when each use of a word is spelt after its reading? |
| `links.py` | When one sense is narrower than another, or excludes it: is comparing the claims two by two enough to find what cannot all be true? |
| `cases.py` | What does the register show of eight real disputes, as written and with each side's reading spelt out? |
| `corrections.py` | An overruling of 2002 and one that was not made in 2005, with made-up entries: what stands, in every way of reading the word? |
| `personas_plan.py` | Do the items in the [plan of the trial](../personas/PLAN.md) have the answers it says, and could the trial tell the arms apart? |

```bash
python3 the_word.py
```

On a machine with ten cores each takes less than a minute. `python3 the_word.py --all` tries every way of reading every use of a word
instead of a sample, and took about three minutes.

Each prints what it found. All but `cases.py` also exit with an error if their main result no longer holds.
