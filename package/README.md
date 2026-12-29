# pons: a register beside an audit

A small program that only reads. It takes a register made with **registrum** and an audit
made with **precize**, and writes to the screen. It never writes in either, and it makes no file.

A register says who holds what, and shows where authors clash. It does not ask whether they mean the same by a word. An
audit does, for one word, and there only a person names who goes by which reading. This program puts the two side by side.

## Three commands

```bash
python3 -m pons text REGISTER.json
```

The register as text, one entry to a line, each with a hash. Put it among the audit's sources as `register.txt`, and
precize can quote it: entry *n* is on line *n* + 1. A quotation that is not in it is refused by precize.

```bash
python3 -m pons lexicon AUDIT_FOLDER CASE_FOLDER
```

The lexicon of a registrum case, with the readings from the audit. Each word that the audit has marked is followed by its
readings, each with a spelling of its own (`planet_7da77bec`), what it says, and who holds it. All authors get the same list.
`--brief` gives the whole brief with the new lexicon in it. What was left out is said on standard error.

```bash
python3 -m pons report REGISTER.json AUDIT_FOLDER WORD
```

For each disagreement, agreement and give-up in the register: which entries must read the word alike for it to stay so, and
which reading each goes by, says who, on what ground. It says what has not been said and who has been asked. It draws
no conclusion.

## The same as an MCP server

```bash
python3 -m pons serve FOLDER [FOLDER ...]
```

A server for a reader, over stdin and stdout. It has four tools: `books` lists the registers, audits and cases in the folders,
and `register_text`, `word_report` and `word_list` are the three commands above (`word_list` is `lexicon`).

- **It can write nothing.** No tool writes, and signing is not here either: that is done by a person, with `precize-person`.
- **It reads only what is in the folders it was started with.** A name that leads out of them, also through a link, is refused,
  and so is anything in a hidden folder.
- **A long answer comes in parts,** and says how to ask for the next.
- **It is for readers.** It shows the whole register, so an author still writing in an isolated record must not have it.
- **The first report on a word can be slow.** On a real register of Pluto it took half a minute, since every way of reading the
  word is tried. The same report again comes at once.

To add it to a client, with the paths changed to yours:

```json
{"mcpServers": {"pons": {
  "command": "/path/to/python3",
  "args": ["-m", "pons", "serve", "/path/to/registers", "/path/to/audits"],
  "env": {"PYTHONPATH": "/path/to/pons/package", "REGISTRUM": "/path/to/registrum", "PRECIZE": "/path/to/precize"}
}}}
```

The Python has to have `mcp` and `cryptography`, which precize needs too.

## What it needs

Python 3.11, registrum, and precize with what precize needs. Run it from this folder, and point at the two repositories:

```bash
export REGISTRUM=/path/to/registrum PRECIZE=/path/to/precize
```

Without these two it uses the installed packages.

## Where it differs from the prototypes

The prototypes were loose programs, and are not kept here. On what they could deal with, the answers are the same. In addition:

- **Lexicon.** A reading or a holder that has been taken back is left out; the prototype listed it. A holder signed for without
  a key is marked. A reading whose words would break the brief is refused. Written twice, the lexicon is the same.
- **Report.** A quotation that does not fit this register is listed, and what the audit says of it is left out; the
  prototype trusted the line number. An entry that spells the word after a reading is listed at the end, since the register
  takes `planet` and `planet_7da77bec` for two contents and shows nothing between them.
- **More than nine uses of the word about one object** are not tried, and the report says so. Nine take some seconds.

## What it does not do

- It gives no lexicon by date. A reading from 2006 is shown to an author of 1930 too.
- It does not take a register with a model of its own (`W` and `V`); it refuses it.
- It finds the word a mark is of from the first words in quotation marks in the mark. Where that is wrong, say it with
  `--mark REF=CONTENT`.
- Readings are copied whole. In precize's own audits they can be a paragraph long, and make a long lexicon.
- The package is not on PyPI, and the name it would have there, `pons-mcp` in `pyproject.toml`, is not decided.

## Tests

```bash
python3 tests/check.py
```

With names after it, only those parts are run: `lexicons`, `reports`, `faults`, `reads_only`, `served`.

Against registrum's and precize's own checks: a lexicon passes `case.check`, precize takes a quotation of each line and refuses a
false one, and no file is changed. The server is started and spoken to through the `mcp` package's own client. It has been tried
once in Claude Code, on 29 December 2026, with one question about three of the twelve woods: it was connected, all calls went through, and the
answer agreed with the key. It has not been tried in other programs, nor as an installed package.

On 26 December 2026 it was also run against the prototypes, on 21 registers and 13 made-up audits, and gave the same answers. That
comparison needs the first program for the report, and is no longer kept here.
