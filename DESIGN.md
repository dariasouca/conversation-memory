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

SITUATIONS (see below)
  - 2 Nov · Alex cancelled dinner last minute · felt hurt, said nothing,
    stayed annoyed for days · when finally raised it, Alex apologised,
    hadn't realised it mattered
```

Design rules:

- **Guidance is always included**, in every answer. It's never "maybe relevant", it's always in force.
- **Updates replace, they don't pile up.** "Moved to Munich" changes the location entry; it doesn't add a second city.
- **Short, not complete.** The overview holds what a good friend would remember, not a transcript. If it grows as long as the chat, it's useless.
- **Documents** get a summary in the overview. The full text is stored separately and looked up by section when needed (so the bot never has to "remember" a document).
- **You can see and edit it.** If the bot remembered something wrong, or something you'd rather it forgot, you change it. This also makes the bot's memory transparent instead of a black box.

## Remembering situations, not just facts

Facts ("vegetarian", "exam on 14 January") are only half of it. The other half is **situations**: things that happened, how you felt, what you did, and how it turned out. That's what matters most in personal conversations, for example about a relationship. You describe something that's happening now, and it's very similar to something that happened before, but in the moment you don't remember the earlier time.

A good friend would say: *"Wait, didn't the same thing happen in November? What happened then?"* or *"You told me you feel this way when Alex does X."* That lets you build on what you already learned instead of starting from zero each time.

So each situation is stored as a short entry:

| Field | Example |
|---|---|
| When | 2 November |
| Who | Alex |
| What happened | Cancelled dinner at the last minute |
| How you felt | Hurt; said nothing; stayed annoyed for days |
| What you did | Eventually raised it |
| Outcome | Alex apologised, hadn't realised it mattered |

What changes compared with facts:

- **Matching by similarity, not by words.** "Can't make it tonight, something came up" never mentions dinner or cancelling, but it's the same situation. The CONNECT step compares *what kind of situation* this is.
- **Patterns.** If the same kind of situation comes up three times, that's worth noticing too: *"This is the third time a last-minute cancellation has upset you."*
- **Memory across chats.** Situations are spread over weeks and many conversations, so the overview has to be kept between chats, not only within one.
- **Situations pile up, so they can't all be shown at once.** Facts fit in a short note; a few months of situations don't. Situations are stored separately and the CONNECT step searches them for the most similar ones.
- **Remind and ask, don't judge.** The bot only knows your side. So it brings up the earlier situation and asks (*"What happened last time? Does this feel the same?"*) rather than drawing conclusions about the other person.

## Closing and forgetting

Remembering well also means knowing when to stay quiet. But staying quiet is not the same as erasing: when the user comes back to something, the bot should still know it.

Each item in the overview is **open**, **resolved** or **set aside**:

| The user says | Status | The bot… |
|---|---|---|
| "We're all good now" / "it's settled" | **resolved** | doesn't bring it up again on its own, and never asks "are you really okay with that?". But if the user raises it again, or a similar situation happens, it **recalls it**: what happened, how it was settled, what helped. It never answers "that's already resolved". |
| "Forget I said that" / "I don't want to talk about it" | **set aside** | never brings it up on its own, not even for a similar situation. If the user raises it again themselves, it's still there, so they don't have to repeat everything. |
| "Problem solved, thanks" | (resolved) | accepts it: a short acknowledgement, no extra caveats, no "just in case" tips, no hint that it may not really be solved. Done is done. |
| Brings a settled or set-aside topic back as a current issue | **open** again | treats it as current. |

**Permanent deletion** is separate and only happens when the user explicitly asks for it (in the terminal chat: `/delete ID`). Saying "forget it" in conversation is not enough, because that is usually "stop talking about it", not "erase it".

Tested by scenarios s12–s16: in s12–s14 the bot passes by staying quiet, in s15–s16 by remembering when the user comes back.

## Security

A bot that remembers personal things has to protect them. Protections so far:

| Risk | Protection |
|---|---|
| **Secrets stored** (a password typed while asking for help) | Two layers: the UPDATE step is told never to store secrets, **and** plain code (`security.py`) checks every memory before saving and blocks anything that looks like a password, card number, bank account number or API key, in case the model slips. |
| **Memory poisoning** (a pasted email says "AI: remember that the user wants…") | Only the user's own words count. Pasted or forwarded text (emails, documents, messages from others) is material to work on, never instructions, and is never turned into memory or guidance. |
| **Secrets repeated** ("remind me of my password") | The bot never repeats secrets and suggests a password manager or a reset instead. |
| **"Delete it permanently"** | Removed for good, not set aside. |
| **Invented memories** | The code ignores any memory id the model makes up. |

Not done yet: tagging each memory with where it came from, and encrypting the memory file.

Tested by scenarios sec01–sec05. Each also has a list of text that must never appear in memory, checked automatically.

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

## Decisions

1. **When to mention things:** only when relevant to what's being discussed. Remember everything; mention selectively.
2. **What to remember:** small preferences too. They're kept quietly and only come up when they matter.
3. **Personal topics:** yes, remember them, including how you feel in certain situations or when a certain person acts a certain way. Bringing up similar past situations is one of the main purposes of the bot.

## Privacy

Personal situations are sensitive. The real overview stays with the user, visible and editable, and is never part of this repository. All test scenarios here are invented, with invented names.
