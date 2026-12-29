# The practice case of the trial with invented persons

The plan is [PLAN.md](PLAN.md). One round was run on 26 December 2026, in `round-1/`: register 4, glossary 12 and bridge 12 of 12 right
([result.md](round-1/result.md); what it means is in the plan, section 13). `fixed.txt` holds the hashes of what was run. If a file there is changed, `run.py` runs nothing.

**What is not here as it was.** Two files of the package, `__main__.py` and `registers.py`, were changed after the run, when the server was
added, so their hashes no longer fit `fixed.txt`. For a new round, write `fixed.txt` anew. `report.py` is
as it was when it ran, and its first lines still name a working plan (PLAN.md, section 6) that is not in this repository. The copy of registrum's server that the agents used is left out; `fixed.txt` names its
commit. The agents' logs (`round-1/*.jsonl`) hold everything the agents wrote and every call they made. Details of the account and the machine
that ran them have been taken out. The program's key and precize's list of what was fetched are left out too.

| File | What it is |
|---|---|
| `packets/` | what Edda (archivist), Nils (surveyor of trees) and Marit (warden) know. Invented |
| `briefs/` | the task for each step |
| `case.py` | the key. Run by itself it checks that packets, key and order fit each other. No agent gets it |
| `asking.py` | from the register to the authors' questions, and from their answers to the audit and the new entries |
| `run.py` | runs one agent, or one step between them, and keeps the order. `python3 run.py` with a wrong step prints how |
| `score.py` | `sheet` writes the rows to be matched by hand, `score` counts and applies the rules fixed beforehand |
| `rehearse.py` | the whole chain with a program in the agents' place, in a copy that is thrown away |

`run.py` and `rehearse.py` need what precize needs (`mcp`, `cryptography`), and find precize and registrum beside `pons`.

## A round

1. Fix the files: `python3 run.py hashes > fixed.txt`, then `python3 run.py prepare round-1`.
2. `author` for Edda, Nils and Marit, in that order. They have `register` and `record` from registrum, and nothing else.
3. `glossary` for the three, and `bridge` for the three. No tools. Each sees what those before wrote in the same arm.
4. `enter`. No agent: a program copies the bridge's answers into an audit for each word, and into a copy of the register.
5. `forester` for `register`, `glossary` and `bridge`. No tools.
6. `score.py sheet round-1`, fill in the sheet, `score.py score round-1`.

It stops, and nobody runs anything again unasked, if an agent goes above 50,000 tokens or answers in another form than the one asked for.

## The keys

The answers go into the audit in the invented authors' names, under keys that the program makes in a temporary folder and that are gone when it ends.
Each such entry says that the author is invented and that an agent answered. That sentence is taken out of the forester's copy of the report, since it
would tell the forester that this is a trial. It stays in the audit.

## The rehearsal

26 December 2026: 23 checks passed. With answers without a slip the arms get 6 (register), 9 (glossary) and 12 (bridge) of 12 right, as the plan
reckoned. Planted faults were found: a miswritten entry, a real disagreement talked away, one sense spelt twice, two senses given one reading, a wrong
sense, *unknown*, a malformed answer, a run above the limit, a wrong order of steps, a changed file, and a case that is too easy.

It showed that the programs work. The agents then answered otherwise than reckoned: see the plan, section 13.
