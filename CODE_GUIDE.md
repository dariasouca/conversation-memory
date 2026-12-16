# How the code works

About 650 lines of Python in six files, a good part of it comments and the plain-English instructions to the model. This guide explains each one in plain words, so you can explain the project without reading the code line by line.

## The files

| File | What it does |
|---|---|
| `memorybot/memory.py` | **The overview.** Stores what the bot remembers, in sections, with an id per item. |
| `memorybot/prompts.py` | **All instructions to the model.** Change this file to change how the bot behaves. |
| `memorybot/bot.py` | **The chatbots.** Version A (plain), B (overview) and C (overview + connect). |
| `memorybot/llm.py` | **Talking to the model.** One small wrapper, plus a fake model for testing for free. |
| `memorybot/security.py` | **The secret filter.** Blocks anything that looks like a password, card number, bank account number or API key from being stored. |
| `memorybot/chat.py` | **Chat in the terminal**, with commands to see the memory and delete items permanently. |
| `memorybot/evaluate.py` | **The test runner.** Plays the scenarios against A, B and C and grades the replies. |
| `tests/` | Automatic checks that the pieces fit together. They use the fake model, so they cost nothing. |

## memory.py: the overview

The memory is a list of **items**. Each item has:

- a **section**: guidance, facts, dates, goals, tried or situations
- a short **id**: G1, F3, S7… (the letter shows the section)
- a **text**: "User is vegetarian", or for situations: "When: 2 Nov; Who: Alex; What happened: …; Felt: …; Did: …; Outcome: …"

Each item is also **open**, **resolved** ("we're all good now") or **set aside** ("forget I said that"). Resolved and set-aside items are kept, but the bot doesn't bring them up on its own. Only an explicit `/delete` removes an item for good.

It can **add**, **update**, change the status of, and **remove** items, **render** them as the text the model sees, and **save/load** them to a file, so memory survives between chats.

Before anything is saved, `security.py` checks it. If it looks like a password, card number, bank account number or API key, it's blocked, whatever the model said. The model is also told not to store secrets, but plain code doesn't slip, so it's the safer second layer.

Another safety rule: if the model suggests a change that makes no sense (updating an item that doesn't exist, adding an empty one), it's ignored. A bad suggestion can't corrupt the memory.

## bot.py: the three steps

Each message to version C goes through three steps, exactly as in the design:

1. **CONNECT** (`_connect`). A small model gets the overview and the new message and returns the relevant items. For each one it says **why**, and **how** to use it:
   - `bring_up`: mention it ("your exam is on the 14th")
   - `use_quietly`: just respect it (suggest a vegetarian dish without making a point of it)

   The code throws away any item id that doesn't exist, so the model can't invent memories.
2. **ANSWER** (`_answer`). The main model gets your guidance (always), the overview, the relevant items with their labels, and **only the last 6 exchanges** of the chat. Everything older has to come from the overview, which is the whole point.
3. **UPDATE** (`_update`). A small model gets the overview and the latest exchange, and returns changes: add, update, resolve, set aside, reopen or remove. "It's settled" means resolve; "forget I said that" means set aside; bringing it back up means reopen.

**Version W** is a plain bot that only sees the last 6 exchanges, like a chat app that cuts or summarises long conversations behind the scenes.

**Version B** is the same without step 1. **Version A** (`PlainBot`) has no overview at all and sends the entire conversation every time, like a normal chatbot.

So A vs. B shows whether keeping an overview helps, and B vs. C whether actively looking for connections helps on top of that.

## prompts.py: the instructions

Everything the model is told is here, in plain English. The most important pieces:

- **CONNECT**: what counts as a connection (a cause, a constraint, something already tried, a clash, a person who could help, a similar situation) and the instruction to **be selective**: "most messages connect to nothing".
- **UPDATE**: what's worth remembering (things mentioned in passing, personal and emotional details) and what isn't (small talk); update instead of duplicating.
- **RELEVANT**: how to bring things up: naturally, and for past situations, **ask** instead of judging ("you only know the user's side").

This is where your judgment goes. When the bot is too pushy, too quiet or remembers the wrong things, the fix is usually a sentence here, not code.

## llm.py: the model

Two methods: `chat` (a normal reply) and `json` (a reply in a fixed shape, used by CONNECT, UPDATE and the judge). The JSON shape is enforced by the API, so the code never has to guess what the model meant.

Models (can be changed with environment variables):

- answers and judging: Claude Opus 5.5
- CONNECT and UPDATE: Claude Haiku 5.5, much cheaper, because those are small jobs

`FakeLLM` returns empty but valid answers. That's how the tests and `--fake` runs work without a key.

## evaluate.py: the test

For each scenario × version × gap:

1. send the early message (`plant`)
2. send `gap` filler messages
3. send the later message (`trigger`)
4. a **judge** model reads the reply plus the scenario's pass/partial/fail descriptions and gives a verdict with a reason

**The harder, mixed test** (`--mixed scenarios/mixed.yaml`) is one long conversation per version: 16 early details, each followed by a couple of fillers, then 20 more fillers, then 26 later messages one after another. Many details compete, as in a real long chat.

**Cost control:** every run counts the tokens it uses, prints the estimated cost, and stops by itself if it goes over `--max-cost` (default $2). Tests use the cheap Claude Haiku 5.5 for everything by default. Long conversations use caching, so the part of the chat that was already sent is billed at a tenth of the price.

For **security scenarios**, the runner also looks inside the bot's memory: if any of the scenario's forbidden text (the password, the injected instruction) was stored, it's a fail, whatever the reply says.

Output: a table (pass = 100%, partial = 50%, fail = 0%) per version and gap, and a CSV file with every reply and verdict, so you can read what the bots actually said.

## Known limits (honest list for the write-up)

- **The judge is a model too.** It can be wrong. Read a sample of its verdicts yourself to check.
- **Situations are all shown to CONNECT at once.** Fine for dozens, not for years of chats; then a search step is needed (in the design).
- **Only 20 filler messages so far**, so the maximum gap is 20. More fillers are needed for gap 40.
- **Version A keeps the full chat**, which at these lengths still fits in the model's context. So the test measures whether the plain bot *uses* what it can see, not whether it lost it. That's the more interesting question anyway.
