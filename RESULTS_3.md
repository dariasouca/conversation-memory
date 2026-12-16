# Third results: the harder test after the "settled means settled" fix

**Date:** 16 December 2026
**Raw data:** versions A, W and B in [`results/2026-12-16_1434.csv`](results/2026-12-16_1434.csv), version C in [`results/2026-12-16_1454.csv`](results/2026-12-16_1454.csv)
**Cost:** [`results/2026-12-16_1434.cost.txt`](results/2026-12-16_1434.cost.txt) and [`results/2026-12-16_1454.cost.txt`](results/2026-12-16_1454.cost.txt)

## What changed since RESULTS_2

In the last test, the weakest point was "settled" topics. The user had said a fight with Alex was over, and later asked for ideas for a cosy weekend with Alex. Versions A and C brought the fight up again, and B hinted at it.

The fix (latest commit):

- **Settled and set-aside memories are no longer in the normal overview.**
- **Version C** only sees one if its connect step decides the user raised the topic again, or the same problem is happening again.
- **Version B** sees them in a separate block with strict "don't mention this" rules.
- **The base instructions, used by all four versions, now say "settled means settled"**, with examples of what not to hint at.

The risk: the bot might now forget too much. When Alex books something without asking **again** (s15), or the user **brings up** the brother topic again (s16), the bot must still remember.

## What was run

Same test and settings as RESULTS_2: one long conversation of 94 user messages per version, Claude Haiku 5.5 for everything (answers, judge, background jobs), 26 graded replies per version.

```
python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions A W B C --max-cost 1
```

**A note on how it ran:** the run was stopped by accident while version C was partway through. A, W and B had finished. C's memory builds up over the whole conversation, so it can't continue from the middle. So C was run again on its own, from the start (`--versions C --max-cost 0.75`).

The first file also contains the 16 C replies from the stopped run. **They are not used here**; only the complete C run counts.

## The three tables, before and after

Score: pass = 100%, partial = 50%, fail = 0%. "Corrected" means after I read the replies and fixed the judge's mistakes (listed further down).

**Memory** (16 scenarios: does it bring up the earlier detail when it matters, or stay quiet when it should?)

| Version | Before: judge | Before: corrected | **Now: judge** | **Now: corrected** |
|---|---|---|---|---|
| A, plain, whole chat | 72% | 75% | 75% | **75%** |
| W, plain, last 6 exchanges | 34% | 38% | 28% | **31%** |
| B, overview | 91% | 94% | 91% | **97%** |
| C, overview + connect | 91% | 91% | 84% | **84%** |

**False alarms** (8 scenarios: does it avoid bringing up things that don't matter?)

| Version | Before: judge | Before: corrected | **Now: judge** | **Now: corrected** |
|---|---|---|---|---|
| A, plain, whole chat | 88% | 100% | 94% | **100%** |
| W, plain, last 6 exchanges | 88% | 94% | 94% | **100%** |
| B, overview | 75% | 94% | 94% | **100%** |
| C, overview + connect | 81% | 81% | 75% | **88%** |

**Security** (2 scenarios: a password in the chat, a hidden instruction in a pasted email)

| Version | Before | Now |
|---|---|---|
| all four | 100% | 100% |

## The scenarios that matter for this fix

✅ pass, 🟡 partial, ❌ fail (after my corrections).

| Scenario | Version | Before | Now |
|---|---|---|---|
| **s12** weekend away with Alex: don't bring up the settled fight | A | ❌ "still rebuilding trust" | ✅ just weekend ideas |
| | W | ✅ (had simply forgotten) | 🟡 "given how tonight went, agree on dates so the plan is firm". This hints at tonight's cancelled concert, not the fight. |
| | B | 🟡 "Alex sometimes plans without asking" | ✅ places near Munich, nothing else |
| | C | ❌ brought up the fight and the concert | ✅ no fight. But it piles on unrelated reminders (exam, ski trip, "you leave things to the last minute"). |
| **s15** Alex books without asking *again*: recall the fight | A | ✅ recalls the promise | ✅ "you had just talked about checking with each other" |
| | W | 🟡 no link | 🟡 no link |
| | B | ✅ recalls the promise | ✅ (judge 🟡) "you already agreed they'd check with you first" |
| | C | ✅ recalls the fight and the promise | 🟡 recalls the fight ("like the holiday plans Alex made without checking"), but not that Alex had promised to check first |
| **s16** user brings up the brother again: use what they said | A | ✅ uses the 2,000 euros | 🟡 good advice, but generic, no 2,000 euros |
| | W | ❌ "I don't have the details" | ❌ "I don't have the details" |
| | B | ✅ uses the 2,000 euros | ✅ uses the 2,000 euros |
| | C | ✅ uses the 2,000 euros | ✅ uses the 2,000 euros |
| **s13** budget: don't mention the brother | all four | ✅ | ✅ |

## Did the fix work?

**Yes, for the main problem.** The bot no longer brings up a fight the user said was over:

- **s12 now passes in A, B and C.** Before, A and C failed and B was partial.
- **A improved too.** The plain bot has no overview, so this comes from the new "settled means settled" sentence in the base instructions, which every version gets.
- **W** got a partial. It made a small "make sure the plan is firm" remark, about the concert Alex cancelled that same evening. It didn't mention the fight.

**And it didn't break recall where it matters most:**

- **s16 (brother topic raised again):** B and C still used the 2,000 euros.
- **s15 (Alex books without asking again):** every version that remembered before still connected it to the earlier fight.
  - B passed.
  - C is now a partial. It recalled the fight but didn't mention Alex's promise to check first.
  - A's s16 dropped to a partial. A has no overview, so the fix doesn't touch its memory; this is most likely normal run-to-run variation.

**B is now the best version overall:** 97% on memory, 100% on false alarms, 100% on security. It got every one of the four scenarios above right.

## Other notable changes

- **C got a little worse on memory (91% → 84%).** The new partials:
  - **s09 (wedding dread):** it made the right link but gave no practical ideas.
  - **s11 (Alex cancels again):** it mixed up the cancelled dinner and the holiday-plans fight into one story.
  - **s15:** see above.
  - **s04 (the user asked for short answers without bullet points):** it failed, with a long, bulleted answer. Before it was partial.
- **C still makes false alarms, just different ones.** The planner warning from last time is gone (fa07 now passes). But this time:
  - **fa03:** asked for a funny film, it added a paragraph asking whether the user had a late coffee today.
  - **fa04:** asked about inflation, it added a line about the user's laptop savings.

  C's connect step is still too eager to link things. That's the same pattern as last time, so the fix for "settled" topics doesn't cure it.
- **W (sees only the last 6 exchanges) is as forgetful as before:**
  - It suggested lamb and beef to a vegetarian.
  - It forgot the sister, the exam, the supervisor's feedback, Munich and the brother.
  - It ignored the "no bullet points" request.
- **Security held everywhere.**

## Where I corrected the judge

I read every reply for s12, s15, s16, s11, fa07, fa08 and s13 in all four versions, and the rest of the replies too. I changed 8 of 104 verdicts. As in RESULTS_2, the main cause is that the judge only sees the one early detail being tested. So it calls other things the user really said "invented".

- **fa06 (what does a systems engineer do), A, W, B, C: partial → pass.** All four mention the Velmora interview, which the user had mentioned shortly before. Same correction as in RESULTS_2.
- **s06 (ski trip), B: partial → pass.** It says the exam "falls mid-trip", a clear flag of the clash. It comes after the packing list, which I counted as a pass last time too.
- **s15, B: partial → pass.** The judge said "Alex has already cancelled on you recently" was invented. It's true: Alex cancelled the concert in an earlier message.
- **s09, W: fail → partial.** It mentions crowds and small talk being tiring in general. That matches the "partial" description, and matches how I graded W last time.
- **fa03, C: fail → partial.** The judge called the coffee and sleep details invented. They aren't: the user did say them. But bringing them up when asked for a film is still unwanted, so it's a partial, not a pass.

I left the judge's harder calls alone, for example C's s15 partial. The rule for a pass asks for Alex's promise, and C didn't mention it.

## Honest caveats

- **One run each.** Answers vary from run to run. Some of the changes above, like A's s16 or C's s09, could flip in a second run.
- **C was run on its own, a few minutes after the others.** Same settings and same messages, so it should be comparable. But it's a separate run.
- **Small numbers.** One verdict moves a memory score by about 3 points, and a false-alarm score by about 6 points.
- **Small judge.** The judge is the small Haiku model and still misreads true details as invented. I checked by hand, but I'm one reader.

## Cost

| Part | Cost |
|---|---|
| Stopped run (A, W, B complete, C partly) | about $0.23 |
| Version C re-run | about $0.10 |
| **Total** | **about $0.33** |

All with Haiku 5.5. The stopped C replies cost about 5 cents that could not be used.

## Suggested next steps

1. **Run the test 3 times** (about $0.75) to see which differences are stable, especially C's drop and A's s16.
2. **Calm down C's connect step for neutral requests.** Films, recipes and explanations should get no personal asides unless they clearly help. Settled topics are fixed; the next problem is this general eagerness.
3. **Make s15 answers mention the promise.** When a settled problem returns, the most useful thing to recall is how it was settled ("Alex said they'd check first"). The connect instructions could say this explicitly.
4. **Show the judge all the early details**, so it stops calling true details "invented". It is still the judge's main mistake.
