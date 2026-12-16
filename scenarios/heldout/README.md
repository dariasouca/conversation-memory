# Held-out scenarios

These scenarios were written after the bot's design was final and were **never
used to tune it**. They are run once, to check that the results on the
development scenarios (one folder up) carry over to new situations.

Rules:
- New people, topics and wording. No overlap with the development scenarios.
- Never change a prompt because of a result here. If a fix is made after
  seeing these results, this set is no longer held out, and a new one is needed.

Run (one long mixed conversation, like `scenarios/mixed.yaml`):

    python -m memorybot.evaluate --mixed scenarios/heldout/plan.yaml --versions B C
