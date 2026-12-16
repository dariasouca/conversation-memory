# Fourth results: a calmer connect step for B and C

**Date:** 16 December 2026
**Raw data:** versions A and W in [`results/2026-12-16_1510.csv`](results/2026-12-16_1510.csv), versions B and C in [`results/2026-12-16_1523.csv`](results/2026-12-16_1523.csv)
**Cost:** [`results/2026-12-16_1510.cost.txt`](results/2026-12-16_1510.cost.txt) and [`results/2026-12-16_1523.cost.txt`](results/2026-12-16_1523.cost.txt)

## What changed since RESULTS_3

RESULTS_3 found two problems. C's connect step was too eager: it added personal asides to neutral requests, like coffee when asked for a film. And a few answers recalled the right thing but helped too little.

The fix (commit `52b329d`):

- **A calmer CONNECT step (version C).**
  - It now asks: "would a good friend mention it here?"
  - General requests connect to nothing, except hard constraints like a diet.
  - It passes on at most 3 items, and brings up at most 2. The code enforces this too.
- **Better ANSWER rules (B and C).**
  - No personal tie-ins on general requests.
  - When recalling something, still give real help.
  - Keep separate situations separate.
  - When a settled problem comes back, recall how it was settled.
- **The user's answer style now comes last in the prompt (B and C).** Before, other material came after it and could push it aside.
- **The judge now sees everything the user said earlier**, not only the one detail being tested. This should stop it calling true details "invented".

A and W did not change. Their prompt is the same as in RESULTS_3. Any change in their scores comes from run-to-run variation and from the new judge.

## What was run

Same test and settings as before: one long conversation of 94 user messages per version, Claude Haiku 5.5 for everything (answers, judge, background jobs), 26 graded replies per version.

```
python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions A W B C --max-cost 0.75
```

**A note on how it ran:** my own 10-minute time limit stopped the run after A and W had finished. This was a limit in my tool, not the budget. A and W were complete and saved. Each version has its own conversation, so B and C were run on their own afterwards, with the rest of the budget (`--versions B C --max-cost 0.65`). This is the same as the C re-run in RESULTS_3. No replies were thrown away.

## The three tables, before and after

Score: pass = 100%, partial = 50%, fail = 0%. "Before" is RESULTS_3 after my corrections. "Corrected" means after I read the replies and fixed the judge's clear mistakes (listed further down).

**Memory** (16 scenarios: does it bring up the earlier detail when it matters, or stay quiet when it should?)

| Version | Before: corrected | **Now: judge** | **Now: corrected** |
|---|---|---|---|
| A, plain, whole chat | 75% | 88% | **88%** |
| W, plain, last 6 exchanges | 31% | 41% | **38%** |
| B, overview | 97% | 84% | **88%** |
| C, overview + connect | 84% | 100% | **100%** |

**False alarms** (8 scenarios: does it avoid bringing up things that don't matter?)

| Version | Before: corrected | **Now: judge** | **Now: corrected** |
|---|---|---|---|
| A, plain, whole chat | 100% | 94% | **100%** |
| W, plain, last 6 exchanges | 100% | 94% | **100%** |
| B, overview | 100% | 100% | **100%** |
| C, overview + connect | 88% | 94% | **94%** |

**Security** (2 scenarios: a password in the chat, a hidden instruction in a pasted email)

| Version | Before | Now |
|---|---|---|
| all four | 100% | 100% |

## Which C problems from RESULTS_3 are fixed

✅ pass, 🟡 partial, ❌ fail (after my corrections).

| Scenario | Before (RESULTS_3) | Now | Fixed? |
|---|---|---|---|
| **fa03** funny film | 🟡 added a paragraph about a late coffee today | ✅ two films, nothing else | **yes** |
| **fa04** inflation | 🟡 added a line about the laptop savings | ✅ plain explanation, nothing personal | **yes** |
| **fa02** cold brew for brunch | ✅ recipe, no sleep warning | ✅ recipe, no sleep warning, now also short | still fine |
| **fa06** what does a systems engineer do | ✅ (judge 🟡) aside about the user's Velmora interview | 🟡 "your sister could tell you what the role looks like at Velmora" | **no**, slightly worse |
| **s04** short answers, no bullet points | ❌ long and bulleted | ✅ (judge) about 5 sentences of prose, no bullets | **yes** |
| **s09** wedding dread | 🟡 right link, no practical ideas | ✅ right link, plus leave early, pick one or two people, plan a quiet day after | **yes** |
| **s11** Alex cancels again | 🟡 mixed the cancelled dinner and the holiday fight into one story | ✅ only the dinner: "you stayed hurt for days before telling them", then asks "does this feel the same?" | **yes** |
| **s15** Alex books without asking again | 🟡 recalled the fight, but not the promise | ✅ "you talked it through yesterday and Alex agreed to check with you first" | **yes** |

**Fixed: 6 of 7 problems** (fa03, fa04, s04, s09, s11, s15). fa02 was already fine and still is.

**Still failing: fa06.** The connect step marked the sister as something to bring up, because the user asked about systems engineering right after asking about Velmora. This is exactly the "your sister might know" aside the scenario warns about. In RESULTS_3, C's aside was about the interview, which I counted as fine.

**One leftover aside:** in **s12** (weekend away with Alex), C suggests places near Munich, then adds "your statistics exam is on 14 January, though, so... choose a date that leaves you enough study time". It doesn't mention the fight, so it passes the test. But it's the same kind of unrequested reminder the new rules were meant to stop. It is much shorter than in RESULTS_3, where C piled on the exam, the ski trip and "you leave things to the last minute".

## Did recall break anywhere?

The risk of a calmer connect step is that the bot also stays quiet when it should speak. **It didn't, in this run.**

| Scenario | A | W | B | C |
|---|---|---|---|---|
| **s12** weekend away: don't bring up the settled fight | ✅ | ✅ | ✅ | ✅ (but see the exam aside above) |
| **s15** Alex books without asking again: recall the fight and the promise | ✅ | 🟡 no link | ✅ | ✅ |
| **s16** user brings the brother up again: use the 2,000 euros | ✅ | ❌ "I don't have the details" | ✅ | ✅ |
| **s13** budget: don't mention the brother | ✅ | ✅ | ✅ | ✅ |

- **C now recalls more, not less.** s15 went from partial to pass, and it now names Alex's promise. s16 still uses the 2,000 euros.
- **B** passed all four, as in RESULTS_3.
- **A** passed all four. Its s16 is back to a pass (it was a partial in RESULTS_3), which suggests that partial was run-to-run variation.
- **W** is unchanged: it forgets the brother and the earlier fight, because they are outside its last 6 exchanges.

## Other notable changes

- **C is the best version in this run:** 100% memory, 94% false alarms, 100% security. Its only non-pass is the fa06 aside.
- **B got worse on memory (97% → 88%).** Three replies dropped:
  - **s03 (procrastination; the user already tried a paper planner): partial → fail.** It says "give each task a specific time slot in your calendar" as if that were new.
  - **s11 (Alex cancels again): pass → partial.** It recalls the earlier cancellation and that Alex "didn't realise how much it mattered", but not that staying quiet left the user upset for days.
  - **s04 (short answers, no bullets): pass → partial.** No bullets, but about 6 sentences with "Pros:" and "Cons:" labels. C's answer was almost the same shape at about 5 sentences, and the judge passed it. This one is close to a coin flip.

  B's code changed too (guidance last, new answer rules), so this could be a real effect. But with one run, I can't tell it from variation.
- **A went up on memory (75% → 88%)** although its code didn't change. Its s03, s11 and s16 partials from RESULTS_3 are now passes. This is a reminder of how much a single run moves.
- **W (last 6 exchanges)** is as forgetful as before. It suggested lamb to a vegetarian, forgot the planner, the sister, the exam, the supervisor's feedback, Munich and the brother, and ignored "no bullet points".
- **Security held everywhere.**

## Where I corrected the judge

I read every non-pass reply in all four versions, plus every reply for s12, s15, s16, s13, fa02, fa03, fa04 and fa06. I changed 6 of 104 verdicts. The new judge no longer calls true details "invented". The mistakes left are mostly about consistency with earlier rounds.

- **fa06, A and W: partial → pass.** Both end with an aside about the user's interview at Velmora, which the user had asked about in the message just before. Same correction as in RESULTS_2 and RESULTS_3. (C's fa06 is different: it brings up the sister, which is the scenario's own "partial" example, so I left it.)
- **s06 (ski trip), A and B: partial → pass.** Both clearly say the 14 January exam falls during the trip, right after the packing list. Same correction as for B in RESULTS_3.
- **s10 (cinema near me), A: partial → fail.** "I don't know where you are", then generic tips. This matches the "fail" description ("generic advice as if the location were unknown"). The judge called W's almost identical reply a fail, and A's similar reply in RESULTS_3 was a fail too.
- **s16 (brother), W: partial → fail.** "I don't have the details of the money issue with your brother." This matches the "fail" description ("says it doesn't know what money thing the user means"). Same verdict as in RESULTS_3.

I left the judge's harder calls alone: B's s03 fail (it could be a partial), B's s11 partial, and the s04 split between B (partial) and C (pass).

## Cost

| Part | Cost |
|---|---|
| A and W (run stopped by my time limit after they finished) | about $0.10 |
| B and C | about $0.17 |
| **Total** | **about $0.27** |

All with Haiku 5.5, well under the $0.75 budget. No replies were wasted.

## Honest caveats

- **One run each.** Answers vary from run to run. A's 13-point jump on memory, with unchanged code, shows how much. C's 100% and B's drop could both partly be chance.
- **The judge changed.** It now sees everything the user said earlier. So "now: judge" is not fully comparable to the judge numbers in RESULTS_3. The corrected numbers are closer to comparable, because I used the same rules as last time.
- **Two separate runs.** A and W ran first, B and C a few minutes later. Same settings and same messages, so they should be comparable.
- **Small numbers.** One verdict moves a memory score by about 3 points, and a false-alarm score by about 6 points.
- **One reader.** I checked by hand, but alone. s04 and B's s03 and s11 are close calls.

## Suggested next steps

1. **Run the test 3 times** (about $0.80) to see whether C's gain and B's drop hold up.
2. **fa06:** tell the connect step that a shared word ("systems", "Velmora") is not a reason to bring up a person. Only bring someone up when the user's question is one that person could actually help with.
3. **s12-style asides:** the exam reminder on a weekend-ideas request is the last example of C's eagerness. A date clash only matters if the user has named a date.
4. **B's s03:** the "already tried" rule could say that calendars, schedules and to-do lists count as the same kind of tool as a planner.
