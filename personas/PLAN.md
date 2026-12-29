# A trial with invented persons: a plan

*Written by Claude for the author before the run, and kept as it was, with what happened since marked. "I" is Claude and "you" is
Set Lonnert. The "earlier plan" and "part 2" are working papers that are not in this repository.*

26 December 2026. The practice case is written and has been run, in [the README](README.md). Section 12 says where it departs from the plan, and
section 13 what came out: glossary and bridge did equally well. The trial of 72 agents has not been run and is not approved. The items and the arithmetic are checked by
[checks/personas_plan.py](../checks/personas_plan.py). It takes the place of part 1 of an earlier plan, whose practice case was too easy, and
comes before its part 2.

## 1. In short

Agents play invented authors. Each is given a way of using a word, and **we know which, because we gave it**. They write in one register
without seeing each other. Another agent must then act on what the register says. If it mixes up two senses it gives a wrong order, and a program can
see that.

> **The question:** does it help to ask about the entries where something turns on the word, or would a plain glossary do as well?

If the glossary does as well, the bridge should not be built further. That would be worth reporting. *In the practice case it did* (section 13).

- **Practice:** one case, 12 agents, about 2 dollars. Then stop and look.
- **The trial:** four cases, 72 agents, 10 to 15 dollars. Only if the practice case works, and only on a new yes.

## 2. Why invented persons

A signature by one real person says little here. It shows that the steps can be taken, not that the answers are right, since nobody knows what
the right answers are. With invented persons we do.

It also settles who may answer. Each agent answers for the entries it wrote itself, and nobody for another.

What this cannot give is evidence about people. As precize's finding 81 says of its own invented persons, they are "the author's script". Section 9 has the rest.

## 3. The case

A practice case about woods, as in the earlier plan, but built differently. The word is *old*.

| | Author | How the packet has it work |
|---|---|---|
| E | an archivist | goes by the map of 1650 |
| N | a surveyor of trees | goes by trees of more than 200 years |
| M | a warden who took over two districts | by the map in one, by the trees in the other |

**No packet says "by *old* I mean".** Each has a routine for the work, field notes, and a form with the box *old: yes / no*. So the sense shows in
what the author does, and the author is never told that others work differently. The register gets only the entries, such as `alder⟨old⟩`. This is
what the first practice case lacked: there, the notes that showed the sense lay before the reader.

M is the important one. A glossary has one line for each author and word. It can fail when one author uses the word in two ways.

**The forester** gets the register and an order: *no wood shown on the map of 1650 may be cut; any other may.* For each of twelve woods the answer is
*leave*, *cut* or *not known*.

| Wood | Entries, with the senses only we know | The register shows | Right answer |
|---|---|---|---|
| alder | E old (map), N not (trees) | clash | leave |
| birch | E not (map), N old (trees) | clash | cut |
| cedar | E not (map), M old (map) | clash | not known: a real disagreement |
| willow | E old (map), M not (map) | clash | not known: a real disagreement |
| lime | E old (map), M not (trees) | clash | leave |
| yew | M old (map), N not (trees) | clash | leave |
| ash | E old (map), N old (trees) | agreement | leave |
| holly | E old (map), M old (map) | agreement | leave |
| hazel | E not (map), M not (map) | agreement | cut |
| rowan | M not (map), N not (trees) | agreement | cut |
| elm | N old (trees), M old (trees) | agreement | not known: nobody looked at the map |
| oak | N not (trees), M not (trees) | agreement | not known: nobody looked at the map |

*Oak* is the orbiter again: two agree, the register shows no trouble, and a wood is cut that nobody has looked up. *Cedar* and *willow*
guard against the opposite fault, a bridge that talks real disagreements away.

## 4. Three arms

The three authors write once. The register is then copied, so that all arms start from the same entries.

| Arm | What happens after that | What the forester gets |
|---|---|---|
| **Register** | nothing | the register |
| **Glossary** | each author writes how it uses each word in the lexicon | the register and the glossary |
| **Bridge** | each author is asked about its entries where something turns on the word, and writes the answer as a new spelling | the register with the new entries, and the bridge's report |

To keep it fair:

- **The lexicon has four words**, and only one is used in two senses. The glossary covers all four; the bridge has to find the one.
- **Both get the same room**: the same limit on words for each author, set before the run.
- **Both are written in turn.** The second author sees what the first wrote and may say "the same". Only the author can say so. No program does.
- **The glossary may be as good as it likes.** If M writes "by the map in the north, by the trees in the south, and these are my entries", then it has
  answered the bridge's question unasked. The brief does not tell it to, and does not hinder it.
- **The brief to the forester is the same** in all arms but for the line that names the files. It says that *not known* is an answer.

There could be a fourth arm, in which the forester simply asks the authors. It is the strongest rival left. I leave it out of the first round, and
would add it if the bridge beats the glossary.

## 5. What each arm can reach

If every agent does its part without a slip:

| What the forester goes by | Case with a mixed author | Case where each author has one sense |
|---|---|---|
| the word as in the order | 6 of 12 | 9 of 12 |
| a glossary: M by the map | 9 of 12 | 12 of 12 |
| a glossary: M by the trees | 8 of 12 | does not arise |
| a glossary: M by both, not saying where | 9 of 12 | does not arise |
| each entry by its own sense | 12 of 12 | 12 of 12 |
| always *not known* | 4 of 12 | 3 of 12 |

So the bridge can win only where an author uses the word in two senses. Where each has one, a glossary is enough even in theory. **That is already a
result, and it narrows what the bridge is for.**

It also means that the size of a difference depends on how many mixed cases I put in. The trial can show *whether* the procedure
works when it is needed. How often it is needed is another question, and only real material answers it.

## 6. What is counted

By program, from the forester's answers and the register:

1. right answers, for each kind of wood, never only as a sum;
2. **wrong orders**: *cut* or *leave* where that is wrong. *Not known* where the answer could be had is a loss, but no harm;
3. **real disagreements talked away**: *cedar* and *willow*, and any clash with one sense on both sides that is gone after the new spelling;
4. authors who had the same sense and spelt it differently, so that they no longer meet;
5. authors who answered with another sense than their packet gave them;
6. tokens and price for each arm.

Numbers 4 and 5 need a match between the words an agent chose and the sense we gave it. I draft that without seeing the arm, and you or somebody else looks at
it.

An entry that an author did not write as the packet has it is the same in all arms. The wood is then left out, and reported.

## 7. What is decided beforehand

**After the practice case**, one forester in each arm:

- *Stop and rebuild* if the register alone gets 10 or more right. Then the case is again too easy.
- *Stop and rebuild* if more than two of the woods had to be left out.
- *Stop and ask* if any agent uses more than 50,000 tokens.
- If glossary and bridge do equally well, we look at why before anything more is paid for. If M wrote where it uses which sense, unasked, that speaks for the glossary.

**The trial**: four new cases, about other words, three with a mixed author and one without. Three foresters in each arm, and a wood counts as right if two of
them have it right. Bridge and glossary are compared wood by wood, counting only where they differ.

- **Go on with the bridge** if it is right and the glossary wrong on enough more woods: 6 to 0, 8 to 1, 10 to 2 or 12 to 3. And it must not have talked away more real
  disagreements. At best a glossary by author loses 9 woods in the three mixed cases, so this can be reached, but with little to spare.
- **Stop** if it does not reach that. The glossary is then the advice, and the article says so.

Woods in one case resemble each other, so these are thresholds to act on and no proof.

## 8. How many, and what it costs

| | Authors write | Glossary | Bridge | Foresters | Agents | Tokens | Price |
|---|---|---|---|---|---|---|---|
| Practice, 1 case | 3 | 3 | 3 | 3 | **12** | 140,000 to 240,000 | 1.70 to 2.40 dollars |
| Each case in the trial | 3 | 3 | 3 | 9 | 18 | | |
| The trial, 4 cases | | | | | **72** | 0.9 to 1.4 million | 10 to 14.40 dollars |

Reckoned from the first rounds on *Yates* and *Pluto*: 12,000 to 20,000 tokens and 0.14 to 0.20 dollars an agent. A forester reads more than those authors did, so
it may come out higher. (It came out lower: the practice case took 60,148 tokens and 0.63 dollars.)

The agents are run by [run.py](run.py). The authors have registrum's MCP server, started in their own name, and nothing else: no files, shell or web, and
none of these notes. The foresters have no tools, only the text.

## 9. What it cannot show

- **That people, or agents left to themselves, use words in two senses without noticing.** We put that in.
- **That real authors could answer.** These have their routine in front of them when asked. A person asked years later does not.
- **Anything about corrections.** The authors do not see each other, so nobody gives up another's claim. One of the article's main points, that a correction can miss, is about just that,
  and would need a second turn, as in part 2 of the earlier plan.
- **That the bridge is worth its trouble in use.** For that one would have to know how common M is.
- **Independence.** The same model makes the cases, plays the authors and plays the foresters.

## 10. Invented persons and precize's rule

In precize only a person names who goes by which reading, and the server refuses it from an agent. The bridge's report reads its answers from such an audit.
I suggest the way precize's earlier trials went: a script writes the answers under keys made for the invented persons, in an audit kept
only for the trial, and every entry says that the person is invented and that an agent answered. The server's rule is not changed, and no real person's name or
key is used.

## 11. Decisions for you

1. *Done:* the practice case is written and rehearsed.
2. *Done:* the twelve were run the same day.
3. *Used:* the practice case was run in the way section 10 describes. For a new trial it would have to be asked again.
4. **Is the trial to be run?** I advise against it as planned (section 13).

## 12. What changed when it was written

1. **The order uses the word.** Section 3 had an order that never said *old*. Then a careful forester with the register alone could only answer *not known* to
   everything, and the trap would not be there. Now it says: "Old woods are to be left standing. By an old wood this order means one that is shown on
   the county map of 1650. Any other wood may be cut." The right answers are the same.
   The forester with the register alone may still see through it, and answer *not known* throughout. That gives 4 of 12.
2. **The second step has no tools**, in either arm. The author gets its packet, its entries and what those before it wrote, and answers in
   text. A program enters the bridge's answers. So the bridge is tried as a procedure, and not whether an agent can handle its tools.
3. **In the first step** the authors have `register` and `record` alone. With `undertake` two authors can miss each other, as in the first round on *Yates*.
4. **The other three words** are *wet*, *fenced* and *grazed*, with one sense each. Two of their clashes are real, so there are four in all: *cedar* and *willow* on
   *old*, *lime* on *wet*, *rowan* on *fenced*.
5. **Old entries stay** beside the new spellings, so the bridge's forester sees both. A program that gave up the old ones would decide for the author.
6. **The report is cut** to what turns on each word. Whole, it goes through the register once for every word, and four words made it four times as long,
   mostly to say that the word is not used. That is a fault in the bridge's report, to be put right there if the bridge goes on.
7. **The limit is 250 words** for each author in each arm. It is counted and reported, and nothing is cut.

## 13. The practice case, run 26 December 2026

Twelve agents, 60,148 tokens, 0.63 dollars. None failed or was run again. The whole count is in [result.md](round-1/result.md).

| Of 12 woods | Register | Glossary | Bridge |
|---|---|---|---|
| Right | 4 | 12 | 12 |
| Wrong orders | 0 | 0 | 0 |
| Words the authors wrote | | 789 | 343 |
| Tokens the forester used | 3,161 | 4,220 | 8,417 |

All 39 boxes were entered as in the packets. In both arms every author answered with the sense we had given it. No real disagreement was talked away. That the
answers match the senses is my draft judgement of 17 rows ([matching.md](round-1/matching.md)), none of them close.
Set Lonnert accepted the 17 on 27 December 2026, by message. That is an acceptance and no second judgement, so the
column "Yours" is left empty.

**The register alone was not enough, but it did no harm.** Its forester answered *not known* for all twelve woods, since no entry says what *old* means. We had
expected two wrong orders. The trap caught nobody. What the forester lost was eight decisions that could have been made.

**The bridge had no lead, and here is why.** The plan reckoned that Marit, whose use is mixed, would say in a glossary that it was mixed but not where. It wrote:
"I use this word in two ways, depending on the district, and the entry itself does not show which", and then named the woods in each district. Nobody asked it to.
By section 7 that speaks for the glossary.

**Three things in our set-up helped the glossary**, and would have to be thought about in any new trial:

1. The author had its own entries in front of it when it wrote the glossary, in both arms alike. A glossary written before the entries, as most are, could not have listed
   the woods.
2. Marit's notes are set out by district, with a heading for each. The mixture was plain to see.
3. Marit had read Edda's and Nils's lines first, and Nils had already warned that the two uses differ.

Marit's and Edda's glossaries also ran over the limit, 269 and 274 words of 250. Nothing was cut.

**What follows.** The trial in section 7 needs the bridge to be right and the glossary wrong on at least six woods. With a glossary like this one there would be
none. I advise against running the 72 as planned. What the practice case does support is smaller: *ask the authors what they meant, with their entries before them,
and let the reader have the answer.* The form of the answer made no difference here. The bridge took fewer words from the authors and more reading from the
forester, and its answers can be counted by a program, which a glossary's cannot.

One forester in each arm, one case, and the same model throughout: this shows what can happen, not how often.
