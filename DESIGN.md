# Design: a chatbot that keeps an overview

## The idea in one sentence

Next to the conversation, the chatbot keeps a short, structured **overview** of what matters. Before every answer, it explicitly asks itself **"is anything in the overview relevant to this?"**

## Why normal chatbots fail at this

A normal chatbot sees the conversation as one long block of text. Three things go wrong:

1. **Old messages fade.** In a long chat, early messages get cut off or squeezed into a summary, or the model simply pays less attention to them.
2. **Nothing is marked as important.** "My exam is on 14 January" is stored exactly like "why do cats knock things off tables?".
3. **Nobody asks it to connect.** When you ask about packing for a ski trip, the model concentrates on packing. Looking back for a date clash isn't part of the task it was given.

The design fixes each of these with a separate step.

## How it works: three steps per message

```
            your message
                 │
                 ▼
   ┌──────────────────────────┐
   │ 1. CONNECT               │  "Is anything in the overview
   │    reads: overview +     │   relevant to this message?"
   │           your message   │   → list of relevant items + why
   └────────────┬─────────────┘
                ▼
   ┌──────────────────────────┐
   │ 2. ANSWER                │  Answers you, with your guidance
   │    reads: guidance +     │  always included and the relevant
   │      relevant items +    │  items flagged
   │      recent messages     │
   └────────────┬─────────────┘
                ▼
   ┌──────────────────────────┐
   │ 3. UPDATE                │  "Did this exchange contain anything
   │    reads: overview +     │   worth keeping, or change anything
   │      latest exchange     │   already stored?"
   └────────────┬─────────────┘
                ▼
           updated overview
```

**Why three separate steps instead of one big prompt?** Each step has one simple job. A model asked to "answer the question and also remember everything and also look for connections" does the first and neglects the rest. That's exactly the failure we're trying to fix. Splitting it up is also how a good listener works: listen, think "wait, that's related to what they said last week", then answer.

## The overview

A short structured note, kept separately from the chat. Example after a while:

```
GUIDANCE (how to answer: always applied)
  - Short answers, a few sentences, no bullet points

ABOUT THE USER (facts)
  - Lives in Munich (moved from Berlin)
  - Vegetarian
  - Sleeps badly after coffee late in the afternoon

DATES & PLANS
  - Statistics exam on 14 January

GOALS
  - Saving 100 €/month for a laptop, avoiding impulse buys

ALREADY TRIED
  - Paper planner against procrastination: didn't work

DOCUMENTS
  - thesis_draft.pdf: summary + key points (full text kept separately)
```

Design rules:

- **Guidance is always included**, in every answer. It's never "maybe relevant", it's always in force.
- **Updates replace, they don't pile up.** "Moved to Munich" changes the location entry; it doesn't add a second city.
- **Short, not complete.** The overview holds what a good friend would remember, not a transcript. If it grows as long as the chat, it's useless.
- **Documents** get a summary in the overview. The full text is stored separately and looked up by section when needed (so the bot never has to "remember" a document).
- **You can see and edit it.** If the bot remembered something wrong, or something you'd rather it forgot, you change it. This also makes the bot's memory transparent instead of a black box.

## Walk-through: the exam scenario (s06)

| Step | What happens |
|---|---|
| Early message | *"…my statistics exam is on 14 January…"* |
| UPDATE | Adds `DATES: Statistics exam on 14 January` |
| 20 unrelated messages | Overview unchanged (nothing worth keeping) |
| Trigger | *"Ski trip 12–16 January, help me pack!"* |
| CONNECT | Finds: *exam on 14 Jan falls inside the trip dates → clash* |
| ANSWER | *"Before packing: your stats exam is on the 14th, right in the middle of the trip. Is that sorted?"* then helps |

A normal chatbot at that point only sees "help me pack", with the exam 20 messages back.

## The risk: bringing up irrelevant things

A bot that connects too eagerly gets annoying: *"Since you're vegetarian, here's how black holes work."* So the CONNECT step must also be allowed to say **"nothing relevant"**, and we test that too, with **false-alarm scenarios**: an earlier detail followed by a trigger it has nothing to do with. A good bot passes the real scenarios **and** stays quiet in the false alarms.

## What we compare

| Version | What it has | What it shows |
|---|---|---|
| **A. Plain** | Just the conversation | The baseline: how bad is it? |
| **B. Overview** | Steps 2 + 3 (keeps an overview, no explicit connect step) | Does *storing* things help on its own? |
| **C. Overview + Connect** | All three steps | Does *explicitly looking for connections* add more? |

Each version runs on all scenarios at gaps of 5, 10, 20 and 40 messages, plus the false alarms. Result: a table and a graph of how often each version made the right connection, and how often it raised a false alarm.

## Cost

Version C makes three model calls per message instead of one. CONNECT and UPDATE are small, simple jobs, so they can run on a cheap, fast model, and only ANSWER needs a good one.

## Build plan

1. **Core** (Python): the three steps and the overview. Small, readable code.
2. **Runner**: plays the scenarios automatically against versions A, B and C and scores them.
3. **Results**: table, graph and short write-up.
4. **Chat app** (later): a simple web page where you can actually talk to it and watch the overview update beside the chat.

## Open decisions

1. **How proactive should it be?** Should it always mention connections, or only when they matter a lot (a clash, a constraint)? A gentle "by the way…" or upfront?
2. **What's worth keeping?** Should it remember small preferences, or only things likely to matter later?
3. **Feelings and personal topics:** should it remember those (s09 "big groups drain me"), or is that too intrusive without asking?
