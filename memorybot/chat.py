"""Talk to the bot in the terminal.

    python -m memorybot.chat                    # version C, memory in memory.json
    python -m memorybot.chat --show             # also show connections and memory changes
    python -m memorybot.chat --fake             # no API key needed (replies are fake)

Commands while chatting:
    /overview      show what the bot remembers
    /delete ID     delete one item permanently (e.g. /delete F3)
    /quit          stop

The memory is saved after every message, so the next chat starts with it.
"""

import argparse

from .bot import MemoryBot
from .llm import ANSWER_MODEL, HELPER_MODEL, ClaudeLLM, FakeLLM
from .memory import Memory


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the memory bot.")
    parser.add_argument("--memory", default="memory.json", help="file where the overview is kept")
    parser.add_argument("--no-connect", action="store_true", help="version B: skip the CONNECT step")
    parser.add_argument("--show", action="store_true", help="show connections and memory changes")
    parser.add_argument("--fake", action="store_true", help="use a fake model (no API key needed)")
    args = parser.parse_args()

    if args.fake:
        llm, helper = FakeLLM(), FakeLLM()
    else:
        llm, helper = ClaudeLLM(ANSWER_MODEL), ClaudeLLM(HELPER_MODEL, effort="low")

    memory = Memory.load(args.memory)
    bot = MemoryBot(llm, helper, memory=memory, connect=not args.no_connect)
    print(f"Memory: {len(memory.items)} items from {args.memory}. Type /overview, /delete ID or /quit.\n")

    while True:
        try:
            message = input("you > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not message:
            continue
        if message == "/quit":
            break
        if message == "/overview":
            print(memory.render(), "\n")
            continue
        if message.startswith("/delete "):
            item_id = message.split(maxsplit=1)[1].strip()
            print("Deleted.\n" if memory.remove(item_id) else f"No item {item_id}.\n")
            memory.save(args.memory)
            continue

        turn = bot.reply(message)
        if args.show:
            for c in turn.connections:
                print(f"  (connect: [{c['id']}] {c['how']}: {c['why']})")
        print(f"\nbot > {turn.reply}\n")
        if args.show:
            for change in turn.changes:
                print(f"  (memory {change})")
            if turn.changes:
                print()
        memory.save(args.memory)


if __name__ == "__main__":
    main()
