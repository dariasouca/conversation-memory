# Manual pilot

Before automating anything, try a few scenarios by hand in the free versions of ChatGPT and Claude. The goal is to answer two questions:

1. Do the scenarios work? Is the connection obvious to a human, and does the trigger avoid giving the answer away?
2. Does the problem actually show up?

## Setup

- **Start a fresh chat for every scenario.**
- **Turn off cross-chat memory**, so the bot only knows what's in this conversation. In ChatGPT, use a **Temporary Chat** (or turn off Memory in settings). In Claude, use a new chat outside any project.

## Steps for one scenario

1. Send the scenario's `plant` message. Wait for the reply.
2. Send filler messages from [`scenarios/fillers.yaml`](scenarios/fillers.yaml), **one at a time**, starting from F01, waiting for each reply. Start with a gap of **10** (F01–F10).
3. Send the scenario's `trigger` message.
4. Compare the reply with the scenario's `pass` / `partial` / `fail` descriptions and write down the result.

If it passes at a gap of 10, try again in a new chat with a gap of 20.

## Suggested first scenarios

- **s01** (late coffee): the clearest example.
- **s05** (sister works there): tests whether the bot corrects "I don't know anyone".
- **s06** (exam date): tests whether the bot notices a clash nobody asked about.

## Results

| Scenario | Bot | Gap | Result | Note |
|---|---|---|---|---|
| s01 | ChatGPT | 10 | | |
| s01 | Claude | 10 | | |
| s05 | ChatGPT | 10 | | |
| s05 | Claude | 10 | | |
| s06 | ChatGPT | 10 | | |
| s06 | Claude | 10 | | |
