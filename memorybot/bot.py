"""The chatbots compared in this project (see DESIGN.md, "What we compare").

A. PlainBot        just the conversation, like a normal chatbot
W. PlainBot(window=6)   only the last 6 exchanges, like an app that cuts long chats
B. MemoryBot       keeps an overview (ANSWER + UPDATE)
C. MemoryBot(connect=True)   also looks for connections first (CONNECT + ANSWER + UPDATE)
"""

from dataclasses import dataclass, field
from datetime import date

from . import prompts
from .memory import Memory

MAX_CONNECTIONS = 3  # what CONNECT may pass on per message
MAX_BRING_UP = 2  # of which explicitly mentioned


@dataclass
class Turn:
    """What happened in one message, so it can be shown or tested."""

    reply: str
    connections: list[dict] = field(default_factory=list)  # from CONNECT
    changes: list[str] = field(default_factory=list)  # from UPDATE


class PlainBot:
    """Version A: sends the whole conversation every time. No overview.

    Version W: the same, but only the last few exchanges, like a chat app that
    cuts or summarises long conversations behind the scenes.
    """

    def __init__(self, llm, window: int | None = None):
        self.llm = llm
        self.window = window
        self.history: list[dict] = []
        self.name = "A-plain" if window is None else "W-window"

    def reply(self, message: str) -> Turn:
        self.history.append({"role": "user", "content": message})
        sent = self.history if self.window is None else self.history[-(2 * self.window + 1):]
        answer = self.llm.chat(prompts.BASE, sent)
        self.history.append({"role": "assistant", "content": answer})
        return Turn(reply=answer)


class MemoryBot:
    """Versions B and C: keeps an overview and only the most recent messages."""

    def __init__(self, llm, helper_llm, memory: Memory | None = None,
                 connect: bool = True, recent_turns: int = 6):
        self.llm = llm  # writes the answers
        self.helper = helper_llm  # runs CONNECT and UPDATE
        self.memory = memory or Memory()
        self.connect = connect
        self.recent_turns = recent_turns
        self.history: list[dict] = []
        self.name = "C-connect" if connect else "B-overview"

    def reply(self, message: str) -> Turn:
        connections = self._connect(message) if self.connect else []
        answer = self._answer(message, connections)
        changes = self._update(message, answer)
        return Turn(reply=answer, connections=connections, changes=changes)

    # --- step 1: CONNECT --------------------------------------------------

    def _connect(self, message: str) -> list[dict]:
        overview = self.memory.render(include_guidance=False)
        if not self.memory.items:
            return []
        result = self.helper.json(
            prompts.CONNECT,
            prompts.CONNECT_INPUT.format(overview=overview, message=message),
            prompts.CONNECT_SCHEMA,
        )
        # Keep only ids that really exist, so the model can't invent memories.
        found = [c for c in result["relevant"] if self.memory.get(c["id"])]
        # Hard limit, in case the model ignores "be selective": at most two
        # things to bring up and three in total.
        kept, brought_up = [], 0
        for c in found:
            if c["how"] == "bring_up":
                if brought_up == MAX_BRING_UP:
                    continue
                brought_up += 1
            kept.append(c)
        return kept[:MAX_CONNECTIONS]

    # --- step 2: ANSWER ---------------------------------------------------

    def _answer(self, message: str, connections: list[dict]) -> str:
        system = [prompts.BASE]

        system.append(prompts.OVERVIEW.format(
            overview=self.memory.render(include_guidance=False, include_closed=False)))

        # Settled and set-aside things are never part of the normal overview, so the
        # answer can't drift into them. Version C only sees one if CONNECT decided the
        # user's message really calls for it. Version B has no CONNECT step, so it sees
        # them in a separate block with strict rules.
        closed = self.memory.closed()
        if closed and not self.connect:
            system.append(prompts.CLOSED.format(
                items="\n".join(f"- {i.text}" for i in closed)))

        if connections:
            lines = []
            for c in connections:
                label = "BRING UP" if c["how"] == "bring_up" else "USE QUIETLY"
                lines.append(f"- [{label}] {self.memory.get(c['id']).text} (why: {c['why']})")
            system.append(prompts.RELEVANT.format(items="\n".join(lines)))

        # The user's answer style goes last, so nothing above can push it aside.
        guidance = self.memory.section("guidance")
        if guidance:
            system.append(prompts.GUIDANCE.format(
                guidance="\n".join(f"- {g.text}" for g in guidance)))

        # Only the last few exchanges; older things live in the overview.
        recent = self.history[-2 * self.recent_turns:] if self.recent_turns else []
        messages = recent + [{"role": "user", "content": message}]
        answer = self.llm.chat("\n\n".join(system), messages)

        self.history += [{"role": "user", "content": message},
                         {"role": "assistant", "content": answer}]
        return answer

    # --- step 3: UPDATE ---------------------------------------------------

    def _update(self, message: str, reply: str) -> list[str]:
        result = self.helper.json(
            prompts.UPDATE.format(today=date.today().isoformat()),
            prompts.UPDATE_INPUT.format(
                overview=self.memory.render(), message=message, reply=reply),
            prompts.UPDATE_SCHEMA,
        )
        return self.memory.apply(result["changes"])


def make_bot(version: str, llm, helper_llm):
    """Build version "A", "W", "B" or "C"."""
    if version == "A":
        return PlainBot(llm)
    if version == "W":
        return PlainBot(llm, window=6)
    if version == "B":
        return MemoryBot(llm, helper_llm, connect=False)
    if version == "C":
        return MemoryBot(llm, helper_llm, connect=True)
    raise ValueError(f"Unknown version: {version} (use A, W, B or C)")
