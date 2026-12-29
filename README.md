# pons

A bridge between two records: one that finds where authors clash, and one in which people say who reads a word how.

When two authors of a shared record disagree, the record cannot show whether they mean the same by the word they use. Somebody
has to be asked. This repository holds a working paper on what follows from that, the programs that check it, one small trial, a
demonstration for the browser, and a program that lays the two records side by side.

The records are [registrum](https://github.com/Feyerabend/registrum), a shared register for authors who may not have seen each
other's entries, and [precize](https://github.com/Feyerabend/precize), a signed audit of a contested word. Neither is changed, and nothing
here writes in them.

## På svenska: hjälp till att prova sidan

Det finns en liten sida med två frågor som du gärna får prova: [öppna den här](https://feyerabend.github.io/pons/demo/sv.html). Det tar
ungefär två minuter, och inga förkunskaper behövs. Berätta gärna sedan vad du tyckte:

- Fick du länken av någon, så svara den personen.
- Annars kan du [svara här på GitHub](https://github.com/Feyerabend/pons/issues/new?template=svar.md). Det kräver ett konto, och svaret blir
  offentligt.

*(In English: an invitation to try the Swedish version of the demonstration and say what one thinks of it.)*

## Contents

- `paper/`: *Meaning the same*, the working paper, as a PDF and in LaTeX.
- `demo/`: [try it in the browser](https://feyerabend.github.io/pons/demo/). Two minutes on two woods, and from there a playground with
  all twelve. Nothing has to be installed, and no agent is called. The two minutes are also [in Swedish](https://feyerabend.github.io/pons/demo/sv.html).
- `package/`: `pons`, a program and a small MCP server. Both only read. See [package/README.md](package/README.md).
- `checks/`: the programs behind the paper's statements. See [checks/README.md](checks/README.md).
- `personas/`: the trial with the twelve woods: the plan, the key, the programs, and what the agents wrote. See
  [personas/README.md](personas/README.md).

## Where it stands

A working paper and an early version. The trial was small: one case, invented authors played by agents, one reader in each arm. A plain
glossary, written by authors with their entries before them, helped the reader as much as the bridge did. Corrections, where
the paper expects the bridge to matter most, have not been tried.

## To run it

Put this repository beside `registrum` and `precize`, or point at them with the environment variables `REGISTRUM` and `PRECIZE`. The
programs in `checks/` need Python 3.10 and registrum. `package/` and `personas/` need Python 3.11, both repositories, and what
precize needs (`pip install "mcp>=2.3" "cryptography>=42"`).

## Use of AI

The text and the programs were written by Claude Opus 5.6, made by Anthropic, at the author's request and from the author's earlier
texts. The paper says more about this at its end.

## License

The code is under the MIT License (`LICENSE`). The paper and the other texts are under Creative Commons Attribution 4.0 (CC BY 4.0).
