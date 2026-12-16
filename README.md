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

All scenarios are invented. No real personal conversations are used.

## Status

- [x] First 11 scenarios
- [x] Chatbot design ([`DESIGN.md`](DESIGN.md))
- [ ] False-alarm scenarios
- [ ] Manual pilot on ChatGPT and Claude
- [ ] Automated runner and scoring
- [ ] Memory fixes and comparison
- [ ] Write-up
