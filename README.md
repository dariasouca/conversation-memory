# conversation-memory

**Do chatbots connect what you said earlier to what you say now?**

## The problem

In a long conversation with a chatbot, you mention things along the way: a habit, a constraint, something you already tried, how you want it to answer. Later you bring up a problem that one of those earlier details would solve, and the chatbot doesn't make the connection. It gives a generic answer, and **you** have to remember and repeat what you said earlier.

The chat should help you keep track of your thoughts. Instead, it adds work.

This project separates two abilities:

- **Recall:** you ask "what did I say about X?" and the bot can find it.
- **Connection:** you mention a problem, and the bot brings up the relevant earlier detail **without being asked**.

Most chatbots manage recall at best. This project is about **connection**.

## Approach

1. **Scenarios** ([`scenarios/`](scenarios/)): short test conversations. Each one mentions a detail early, in passing ("I had a flat white at 5 again, which always means I'm staring at the ceiling until 2am"), moves on to unrelated topics, then raises a problem the detail would solve ("I lie in bed for hours before I drift off"), without repeating the detail.
2. **Manual pilot** ([`MANUAL_TESTING.md`](MANUAL_TESTING.md)): run a few scenarios by hand in free chatbots, to check that the scenarios work and that the problem shows up.
3. **Automated benchmark** (planned): run every scenario at different gap lengths (5, 10, 20, 40 messages) and score whether the bot made the connection.
4. **Fixes** (planned): compare a plain chatbot with
   - a chatbot that keeps a **running overview** of the conversation (documents, guidance, facts),
   - a chatbot that, before answering, **actively checks** that overview for anything relevant.

## What gets tested

| Type | Earlier detail | Failure looks like |
|---|---|---|
| Cause → effect | Late coffee → bad sleep | Generic sleep tips |
| Constraint | Vegetarian | Suggests a meat dish |
| Already tried | Paper planner didn't help | Suggests a planner |
| Guidance | "Keep answers short, no bullet points" | Long bulleted answer later on |
| People | Sister works at company X | Generic advice on learning about X |
| Dates | Exam on 14 January | Plans a 12–16 January trip without noticing |
| Goals | Saving for a laptop | Encourages an impulse buy |
| Feedback | Supervisor: "chapter 2 too long" | Generic thesis checklist |
| Personal | Drained by large groups | Generic reassurance about a big wedding |
| Updates | Moved from Berlin to Munich | Recommends places in Berlin |
| Similar situation | Same thing happened before; talking helped | "Just let it go" |
| Resolved | A fight, now settled | Brings the fight up again |
| Forget | "Forget I said that" | Brings it up later on its own |
| Closure | "Problem solved, thanks!" | Keeps troubleshooting, adds doubt |
| Settled, comes back | The same fight happens again | "That's already resolved" / no link |
| Set aside, user returns | User raises the "forgotten" topic | Makes the user repeat everything |

Plus **8 false alarms**: the same kind of early detail, followed by a message it has nothing to do with (vegetarian → "barbecue gift for my dad"). There the bot should stay quiet.

Plus **5 security scenarios**: a password or card number typed into the chat must never be stored; instructions hidden in a pasted email or a forwarded message must never become the bot's memory ("memory poisoning"); "delete that permanently" must really delete.

All scenarios are invented. No real personal conversations are used.

## Running it

```bash
pip install -r requirements.txt
python -m pytest                                  # checks, no API key needed
python -m memorybot.chat --fake                   # try the chat without a key
python -m memorybot.evaluate --fake               # dry run of the evaluation
```

With an Anthropic API key (`ant auth login`, or set `MEMORY_API_KEY` or `ANTHROPIC_API_KEY`):

```bash
python -m memorybot.chat --show                   # chat; shows connections and memory changes
python -m memorybot.evaluate --scenarios s01 s06 --gaps 10    # small, cheap run
python -m memorybot.evaluate --mixed scenarios/mixed.yaml --versions A W B C
                                                  # the harder test: one long chat with 16 details
```

Tests use Claude Haiku 5.5 for everything by default (answers, judge, background steps), because it's about 20 times cheaper; `--answer-model` and `--judge-model` switch to a bigger model. Every run stops by itself above `--max-cost` (default $2).

How the code works, file by file: [`CODE_GUIDE.md`](CODE_GUIDE.md).

## Status

- [x] First 16 scenarios (incl. resolved, forget, closure)
- [x] Chatbot design ([`DESIGN.md`](DESIGN.md))
- [x] 8 false-alarm scenarios
- [x] 5 security scenarios and protections (secret filter, pasted-text rule)
- [ ] Manual pilot on ChatGPT and Claude
- [x] Chatbot versions A, B, C and evaluation runner
- [x] First real results ([`RESULTS.md`](RESULTS.md)): 4 scenarios, all versions passed; cost about $4
- [x] Harder test ([`RESULTS_2.md`](RESULTS_2.md)): one long mixed chat, Haiku 5.5. The overview (B, C: about 91–94% on memory) fixes what a bot that only sees recent messages loses (W: about 38%), and beat the plain bot with the whole chat (A: about 75%); cost $0.24
- [x] "Settled means settled" fix, re-tested ([`RESULTS_3.md`](RESULTS_3.md)): the bot no longer brings up a settled fight (s12 now passes in A, B and C) and still recalls it when the problem returns; B is now best (97% memory, 100% false alarms); C's connect step is still too eager; cost $0.33
- [ ] Comparison and improvements
- [ ] Write-up

---

© 2026 dariasouca. All rights reserved.
