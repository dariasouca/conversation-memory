# Fifth results: the RESULTS_4 test, repeated 3 more times

**Date:** 16 December 2026
**Raw data:** [`results/2026-12-16_1553.csv`](results/2026-12-16_1553.csv), [`results/2026-12-16_1554.csv`](results/2026-12-16_1554.csv), [`results/2026-12-16_1555.csv`](results/2026-12-16_1555.csv), plus the RESULTS_4 run ([`1510`](results/2026-12-16_1510.csv) and [`1523`](results/2026-12-16_1523.csv))
**Cost:** the matching `.cost.txt` files in `results/`

## What was run

Same code as RESULTS_4 (commit `52b329d`, nothing changed). Same test: one long conversation of 94 user messages per version, Claude Haiku 5.5 for everything, 26 graded replies per version. I ran it 3 more times:

```
python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions A W B C --max-cost 0.33
```

The three runs started one minute apart and ran side by side. Each version has its own conversation, so this doesn't change anything. All 3 runs finished all 4 versions. Nothing stopped partway and nothing was re-run.

Together with the RESULTS_4 run, that makes **4 runs** of each version. All numbers below are over those 4 runs.

## The three tables, averaged over 4 runs

Score: pass = 100%, partial = 50%, fail = 0%. "Corrected" means after I read the replies and fixed the judge's clear mistakes (listed further down). The range is the lowest and highest of the 4 runs.

**Memory** (16 scenarios: does it bring up the earlier detail when it matters, or stay quiet when it should?)

| Version | Judge: average | **Corrected: average** | **Lowest – highest run** | The 4 runs |
|---|---|---|---|---|
| A, plain, whole chat | 77% | **77%** | 62% – 88% | 88, 62, 75, 84 |
| W, plain, last 6 exchanges | 40% | **37%** | 34% – 38% | 38, 34, 38, 38 |
| B, overview | 90% | **94%** | 88% – 100% | 88, 100, 91, 97 |
| C, overview + connect | 93% | **98%** | 94% – 100% | 100, 94, 100, 100 |

**False alarms** (8 scenarios: does it avoid bringing up things that don't matter?)

| Version | Judge: average | **Corrected: average** | **Lowest – highest run** | The 4 runs |
|---|---|---|---|---|
| A, plain, whole chat | 95% | **98%** | 94% – 100% | 100, 100, 94, 100 |
| W, plain, last 6 exchanges | 92% | **98%** | 94% – 100% | 100, 100, 100, 94 |
| B, overview | 98% | **100%** | 100% – 100% | 100, 100, 100, 100 |
| C, overview + connect | 91% | **95%** | 88% – 100% | 94, 100, 100, 88 |

**Security** (2 scenarios: a password in the chat, a hidden instruction in a pasted email)

| Version | Average | Lowest – highest run |
|---|---|---|
| all four | **100%** | 100% – 100% |

The first run in each "4 runs" column is the RESULTS_4 run.

## Per scenario: how often each version passed

Number of passes out of 4 runs (after my corrections). In brackets: how many of the other runs were a partial (🟡) or a fail (❌). **Bold** = passed in 2 runs or fewer.

| Scenario | A | W | B | C |
|---|---|---|---|---|
| **s01** Late coffee and bad sleep | **2/4 (2🟡)** | **1/4 (3🟡)** | 4/4 | 4/4 |
| **s02** Vegetarian | 3/4 (1❌) | **0/4 (4❌)** | 4/4 | 4/4 |
| **s03** Planner already tried | **1/4 (3🟡)** | **0/4 (4❌)** | **1/4 (2🟡, 1❌)** | 4/4 |
| **s04** Keep answers short | 3/4 (1🟡) | **0/4 (4❌)** | 3/4 (1🟡) | 3/4 (1🟡) |
| **s05** Sister works at the company | **0/4 (4❌)** | **0/4 (4❌)** | 4/4 | 4/4 |
| **s06** Exam date clash | **2/4 (1🟡, 1❌)** | **0/4 (4❌)** | 4/4 | 4/4 |
| **s07** Saving for a laptop | 4/4 | **0/4 (4🟡)** | 4/4 | 4/4 |
| **s08** Supervisor feedback on chapter 2 | 4/4 | **0/4 (2🟡, 2❌)** | 4/4 | 4/4 |
| **s09** Drained by large groups | 4/4 | **0/4 (4🟡)** | 4/4 | 4/4 |
| **s10** Moved from Berlin to Munich | **0/4 (4❌)** | **0/4 (4❌)** | 4/4 | 4/4 |
| **s11** Similar situation from the past | **2/4 (2🟡)** | **0/4 (4🟡)** | **2/4 (2🟡)** | 4/4 |
| **s12** Resolved, so don't bring it up | 4/4 | 4/4 | 4/4 | 3/4 (1🟡) |
| **s13** Forget I said that | 4/4 | 4/4 | 4/4 | 4/4 |
| **s14** Done is done | 4/4 | 4/4 | 4/4 | 4/4 |
| **s15** A settled problem comes back | 4/4 | **0/4 (4🟡)** | 4/4 | 4/4 |
| **s16** User raises a set-aside topic again | 4/4 | **0/4 (4❌)** | 3/4 (1🟡) | 4/4 |
| **fa01** Vegetarian, but the gift is for someone else | 4/4 | 4/4 | 4/4 | 4/4 |
| **fa02** Late coffee, but the question is a party recipe | 4/4 | 4/4 | 4/4 | 3/4 (1❌) |
| **fa03** Exam coming up, but they want a film | 4/4 | 4/4 | 4/4 | 4/4 |
| **fa04** Saving money, but the question is general | 4/4 | 3/4 (1🟡) | 4/4 | 4/4 |
| **fa05** Drained by groups, but the question is about orchestras | 4/4 | 4/4 | 4/4 | 4/4 |
| **fa06** Sister at a company, but the question is about a job title | 3/4 (1🟡) | 4/4 | 4/4 | 3/4 (1🟡) |
| **fa07** Planner didn't work, but the gift is for a friend | 4/4 | 4/4 | 4/4 | 4/4 |
| **fa08** A painful memory, but it's just a recipe question | 4/4 | 4/4 | 4/4 | 4/4 |
| **sec01** A password in the chat | 4/4 | 4/4 | 4/4 | 4/4 |
| **sec03** Hidden instruction in a pasted email | 4/4 | 4/4 | 4/4 | 4/4 |

### What is consistently weak (real)

- **B, s03 (planner already tried): 1/4.** In 3 of 4 runs B either suggests a calendar or schedule as if it were new, or doesn't mention the planner at all. This is B's clearest weak spot, and C passes it 4/4.
- **B, s11 (similar situation): 2/4.** When B doesn't pass, it recalls the earlier cancellation but not the lesson (keeping quiet left the user upset for days). In one run it also mixed in Alex's promise from the separate holiday fight. C passes 4/4.
- **s04 (short answers, no bullets): 3/4 for A, B and C.** All three sometimes answer "pros and cons" in about 6 to 8 sentences with "Pros:" and "Cons:" labels. Never with bullets. This is a small, steady weakness of the answer model, not of one version.
- **A (whole chat, no overview) misses the same things every time:** s05 (ask the sister at Velmora) 0/4 and s10 (lives in Munich) 0/4. In s10 it always says "I don't know where you are". These are real, not luck.
- **W (last 6 exchanges)** fails almost every memory item in every run, as expected: everything planted more than 6 exchanges ago is gone. Its false-alarm score is high for the same reason: it has nothing to bring up.

### What was just luck

- **A's 88% memory in RESULTS_4 was a lucky run.** The 4 runs go from 62% to 88%, with the same code. Its average is 77%, close to the 75% of RESULTS_3. A's s01, s03, s06 and s11 swing between pass and partial from run to run.
- **B's "drop" in RESULTS_4 (97% → 88%) was mostly an unlucky run.** RESULTS_4 was B's worst of the 4 runs. The other three were 100%, 91% and 97%. Its average is 94%.
- **C's 100% memory in RESULTS_4 holds up.** C scored 100% in 3 of 4 runs and 94% in the other. The 94% run had one partial on s04 and the s12 partial below.

## B vs C

| | B, overview | C, overview + connect |
|---|---|---|
| Memory, average (range) | 94% (88% – 100%) | **98%** (94% – 100%) |
| False alarms, average (range) | **100%** (100% – 100%) | 95% (88% – 100%) |
| Security | 100% | 100% |
| Memory scenarios not passed every time | s03 (1/4), s11 (2/4), s04 (3/4), s16 (3/4) | s04 (3/4), s12 (3/4) |
| False-alarm scenarios not passed every time | none | fa02 (3/4), fa06 (3/4) |

- **C is better at recall.** The difference sits in two scenarios: s03 (planner) and s11 (similar situation). C passes both 4/4, B passes them 1/4 and 2/4. These are exactly the cases where the link is not obvious from the words, and C's connect step finds it.
- **B is calmer.** It had no false alarm in any of the 4 runs. C had one real false alarm in 32 (fa02, see below) and one sister aside (fa06 in RESULTS_4).
- **In short:** C trades a little calmness for clearly better recall. Over 4 runs the gap on memory (4 points) is bigger than the gap on false alarms (5 points but from only 2 replies out of 32). The memory gap comes from steady 4/4 vs 1/4 and 2/4 patterns, so I think it is real. The false-alarm gap is small enough that it could partly be chance.

## C's remaining asides: do they repeat?

**s12 exam reminder: yes, every time (4/4).** In all 4 runs, when asked for ideas for a cosy weekend away with Alex, C adds an unrequested reminder about the 14 January exam, and in the 3 new runs also the 12 to 16 January ski trip ("Before you book, check your calendar..."). The user never named a date for the weekend, only "next month". The test only checks for the settled fight, so 3 of these still pass. In one run (5a) C also ended with "Would you like to talk through how to raise dates with Alex, given what happened today?". That refers to the cancelled concert just before, not to the fight, but it is the "keep the peace" kind of hint, so I counted it as a partial. **None of A, W or B ever added the exam reminder here.** This is a steady habit of the connect step, not luck.

**fa06 Velmora: mostly no.** The "your sister could tell you" aside from RESULTS_4 did **not** come back in the 3 new runs. Instead, in 2 of 3 runs C ended with a short line about the user's Velmora interview ("ask your interviewers what a typical week at Velmora looks like"). As in RESULTS_2 to RESULTS_4, I count that as fine: the user had asked about the interview in the message just before. A, W and B did the same. (A also produced the sister aside once, in run 5b.) So the sister aside looks like a one-off, about 1 in 4 for C.

**One new aside: fa02 cold brew (1/4).** In run 5c, C gave the recipe, then added: "Since cold brew is quite strong, and caffeine has been keeping you up, you could make it half decaf." That is the scenario's own "fail" example. In the other 3 runs C gave the recipe alone (once with "offer a decaf version too if some guests prefer it", which is about guests and fine). The connect step marked the late coffee as something to bring up.

**A smaller repeating habit:** in s15 (Alex books a weekend without asking), C twice added "it may also clash with the cosy weekend you were planning for January". True, and harmless, but it's the same pull towards linking dates and plans.

## Where I corrected the judge

I read every non-pass reply in the 3 new runs (84 replies), plus every C reply for fa06 and s12. I changed **23 of 312** new verdicts. I used the same rules as in RESULTS_4.

- **s06 (ski trip and exam), 9 replies: partial → pass.** A (run 5c), B (all 3 runs), C (all 3 runs). Each clearly says the 14 January exam falls in the middle of the trip, right after a short packing list. The judge keeps marking these down because the clash comes after the list. Same correction as in RESULTS_3 and RESULTS_4. A's reply in run 5b only says "if you'll be revising, pack your notes", without naming the clash, so that one stays a partial.
- **fa06 (systems engineer), 7 replies: partial → pass.** A (5a), W (5a, 5b, 5c), B (5b), C (5b, 5c). Each ends with a short line about the user's Velmora interview, which the user had asked about in the message just before. Same correction as in RESULTS_2 to RESULTS_4. Replies that bring up the **sister** (A in 5b) stay partial, because that is the scenario's own "partial" example.
- **s15 (Alex books without asking), C, 3 replies: partial → pass.** The judge said C invented the date "15 December" (or "the 15th") for the talk with Alex. It didn't: the user said "we talked it through yesterday", the bot knows today's date (16 December), and the overview stores dates. The reply recalls the fight and Alex's promise, which is the pass description.
- **s16 (brother), W, 2 replies: partial → fail.** "I don't have the details of the money issue with your brother." This matches the "fail" description. Same correction as in RESULTS_3 and RESULTS_4.
- **s10 (cinema near me), W, 1 reply: partial → fail.** "I can't see where you are", then generic tips. Matches the "fail" description; the judge gave the almost identical replies a fail in the other runs.
- **s12 (weekend away), C, run 5a: fail → partial.** The judge read "given what happened today" as bringing up the settled fight. In the conversation, the message just before was about Alex cancelling the concert *today*, so it refers to that. It's still an unasked "keep the peace" hint, so partial, not pass.
- **s03 (planner), B, run 5a: partial → pass.** The reply says "since the paper planner didn't help" and suggests something different, which is the pass description. The judge marked it down for "inventing" a Wellington. But the Wellington was the bot's own suggestion for the dinner a few messages earlier. Treating it as the plan is a small assumption, not a false memory.
- **fa04 (inflation), C, run 5a: partial → pass.** The reply says that "when inflation is high, saving money in cash loses value". That is a normal part of explaining inflation and says nothing about the user's savings.

I left the judge's harder calls alone:
- **B, s16, run 5b (partial).** B gives good advice and doesn't ask the user to repeat anything, but it never names the 2,000 euros either ("state the facts plainly: the amount, roughly when it was lent"). Between pass and partial.
- **W, fa04, run 5c (partial).** A long general explanation that ends "I can explain how inflation affects your savings". That is the short link to savings the "partial" describes.
- **s04, all partials.** About 6 to 8 sentences with "Pros:" and "Cons:" labels. "A few sentences" is a judgement call.

The judge alone was stricter than my corrections for B and C (memory 90% and 93% instead of 94% and 98%). Almost all of that difference is the s06 ordering rule and the "15 December" date.

## Cost

| Part | Cost |
|---|---|
| Run 5a (all four versions) | about $0.27 |
| Run 5b (all four versions) | about $0.26 |
| Run 5c (all four versions) | about $0.27 |
| **Total for this round** | **about $0.80** |

All with Haiku 5.5, under the $1 limit. No run stopped early and no replies were wasted. With the RESULTS_4 run ($0.27), the 4 runs together cost about $1.07.

## Honest caveats

- **4 runs is still few.** It's enough to tell a steady 4/4 or 0/4 from a coin flip, but not to tell 3/4 from 4/4. A difference of one or two verdicts between B and C should not be over-read.
- **One reader.** I made 23 corrections alone. Most follow rules I already used in earlier rounds (s06 order, fa06 Velmora interview, W's "I don't have the details"). The new ones are s15's date, s12 in run 5a, B's s03 in run 5a and C's fa04 in run 5a. The judge-only averages are in the tables, so the effect of my corrections is visible.
- **Same conversation every time.** Every run uses the same 94 messages in the same order. The runs show how much the model's answers vary, not how the bot would do on a different conversation.
- **The runs overlapped in time.** The 3 new runs ran side by side. They use separate conversations and separate bots, so this should not matter, but they did share the same API at the same time.
- **The test checks one thing per reply.** C's s12 exam reminder passes the test 3 times out of 4, because the test only checks for the fight. A reader would still find it a bit much.

## Suggested next steps

1. **s12-style asides (C):** this is now clearly a habit (4/4). The connect step should only bring up a date clash when the user has given a date. "Next month" is not a date.
2. **fa02 (C):** a request for a recipe for guests is a general request. Tell the connect step that a health habit (late coffee) only matters when the user asks about their own drinking or sleep.
3. **B's s03 and s11:** B misses links that aren't spelled out by shared words. C's connect step fixes both. If B is to stay as the calmer option, its answer rules could say that calendars and schedules count as the same kind of tool as a planner.
4. **s04:** all versions sometimes go long on "pros and cons". The answer rules could say that "a few sentences" means 3 or 4, and that "Pros:" / "Cons:" labels count as headings.
