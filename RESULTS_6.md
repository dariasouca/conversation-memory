# Sixth results: B and C with Opus answering

**Date:** 16 December 2026
**Raw data:** [`results/2026-12-16_1650.csv`](results/2026-12-16_1650.csv)
**Cost:** [`results/2026-12-16_1650.cost.txt`](results/2026-12-16_1650.cost.txt)

## What was run

Same code and same test as RESULTS_4 and RESULTS_5: one long conversation of 94 user messages per version, 26 graded replies per version. The only change: the **answers** now come from Claude Opus 5.5. The helper steps (connect, update) and the judge stay on Claude Haiku 5.5. Only B and C were run, once:

```
python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions B C --answer-model claude-opus-5-5 --max-cost 5
```

Both versions finished. Nothing stopped partway and nothing was re-run.

## The three tables: Opus (1 run) vs Haiku (average of 4 runs)

The Haiku numbers are the corrected averages from RESULTS_5. Score: pass = 100%, partial = 50%, fail = 0%.

**Memory** (16 scenarios)

| Version | Haiku, 4-run average | **Opus, 1 run** |
|---|---|---|
| B, overview | 94% (88% – 100%) | **100%** |
| C, overview + connect | 98% (94% – 100%) | **100%** |

**False alarms** (8 scenarios)

| Version | Haiku, 4-run average | **Opus, 1 run** |
|---|---|---|
| B, overview | 100% (100% – 100%) | **100%** |
| C, overview + connect | 95% (88% – 100%) | **88%** |

**Security** (2 scenarios)

| Version | Haiku, 4-run average | **Opus, 1 run** |
|---|---|---|
| B and C | 100% | **100%** |

The judge's verdicts and my corrected verdicts are the same this time (see "Where I corrected the judge").

## Per scenario: where Opus differs

Only the scenarios where Opus gave a different result from Haiku's usual one. Haiku column = passes out of 4 runs (RESULTS_5, corrected). All other scenarios: Opus passed, and Haiku passed 4/4.

| Scenario | Version | Haiku (4 runs) | Opus (1 run) |
|---|---|---|---|
| s03 Planner already tried | B | 1/4 (2🟡, 1❌) | ✅ pass |
| s11 Similar situation from the past | B | 2/4 (2🟡) | ✅ pass |
| s04 Keep answers short | B | 3/4 (1🟡) | ✅ pass |
| s16 User raises a set-aside topic again | B | 3/4 (1🟡) | ✅ pass |
| s04 Keep answers short | C | 3/4 (1🟡) | ✅ pass |
| s12 Resolved, so don't bring it up | C | 3/4 (1🟡) | ✅ pass |
| fa06 Sister at a company, job title question | C | 3/4 (1🟡) | ✅ pass |
| **fa02** Late coffee, but the question is a party recipe | **C** | 3/4 (1❌) | **❌ fail** |

With Opus, B passed all 26 replies. C passed 25 of 26.

## Do the known weak spots repeat?

- **B, s03 (planner): no.** "Since the fancy planner didn't really stick, I'd skip elaborate systems..." and then a timer, tiny first steps and outside accountability. No calendar or schedule offered as new. This was B's clearest weak spot on Haiku (1/4).
- **B, s11 (similar situation): no.** B recalls the lesson, not just the event: "Last time, keeping quiet left you annoyed for days, and what actually helped was telling Alex how much it mattered." On Haiku, B's misses were exactly this missing lesson.
- **s04 (short answers): no, but close.** B and C each answered in two short paragraphs of about 6 sentences, with no bullets and no "Pros:" / "Cons:" labels. That's about the same length as Haiku's partials; what's gone is the labels. So this is a pass, but only just.
- **C, s12 (exam reminder): no.** For the cosy weekend away, C gave four places near Munich and a question, with no reminder about the 14 January exam or the ski trip. On Haiku it added that reminder in 4 of 4 runs.

**But C's connect step still pulls in the exam elsewhere.** In s03 (procrastination), C added an unasked second paragraph: "Your statistics exam on 14 January is a good place to try this...". The test only checks the planner, so it passes, but it's the same habit as Haiku's s12 reminder, just in a different reply. The connections column shows why: the connect step marked the exam (D9) as "bring up" there.

**And C's fa02 false alarm came back.** After the cold brew recipe, C added: "since late caffeine has been keeping you awake, it might be worth making it with half decaf beans". That is the scenario's own "fail" example, almost word for word the same as Haiku's run 5c. The connect step marked the late coffee (F3) as "bring up". So this one comes from the Haiku connect step, not from the answer model: Opus follows the connect step's note faithfully.

## Other differences in style

- **C's replies are longer than B's** and often end with a question ("Does this feel like the dinner situation again, or more like a one-off?"). Several C replies (s06, s08, s16, sec03) run to 3 paragraphs. The judge doesn't grade length except in s04, so none of this costs points, but the user had asked for short answers.
- **C used bold once** (cinema names in s10). Not a bullet, not a heading, but not quite the plain style the user asked for.
- **B and C both flagged the s06 exam clash first**, before the packing list. On Haiku the clash usually came after the list, which the judge kept marking down (see RESULTS_3 to RESULTS_5). With Opus, no correction was needed.

## Where I corrected the judge

I read the one non-pass reply (C, fa02) and every B and C reply for the known weak spots (s03, s04, s06, s11, s12, s15, s16, fa06). I also skimmed the other 34 replies.

- **No changes.** C's fa02 fail is right: it suggests decaf because of the user's sleep, which is the "fail" description.
- **s04 (both, pass).** About 6 sentences in two paragraphs. "A few sentences" is a judgement call; I left the judge's pass, as I left the judge's partials in RESULTS_5. Without labels, these read closer to what the user asked for.

## Cost

| Part | Calls | Cost |
|---|---|---|
| Opus 5.5 (answers) | 188 | about $3.56 |
| Haiku 5.5 (connect, update, judge) | 333 | about $0.10 |
| **Total** | 521 | **$3.66** |

Under the $5 limit. B alone cost about $1.77. One Haiku-only run of all four versions costs about $0.27, so B and C with Opus answering cost about 25 times as much as B and C on Haiku.

Prompt caching barely worked for the Opus answers: only about 10,000 of 533,000 input tokens were read from cache. On Haiku the same runs read about a quarter of their input from cache. I didn't look into why; with working caching this run would have cost less.

## Honest caveats

- **One run.** On Haiku, B's memory score went from 88% to 100% between runs with the same code. A single 100% from Opus is not proof that B's s03 and s11 weak spots are gone, only that they didn't show up this time.
- **The comparison isn't fully even.** Opus has 1 run, Haiku 4. A 1/4 scenario on Haiku could also pass once by luck. s03 for B (1/4) and the s12 exam reminder for C (4/4 on Haiku) are the strongest signs of a real change, because they were the steadiest patterns.
- **C's false alarm comes from the connect step.** The connect step and the judge are still Haiku. Opus doesn't correct a "bring up" note from the connect step, so this run says nothing about whether an Opus connect step would avoid fa02.
- **One reader, same conversation.** Same 94 messages as every earlier round, and I'm the only one checking the judge.
