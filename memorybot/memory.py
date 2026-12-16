"""The overview: a short, structured note of what matters about the user.

Every item lives in one section and has a short id (G1, F3, S2...), so the
CONNECT step can point at items and the UPDATE step can change or remove them.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .security import looks_secret

# Section name -> (id prefix, heading shown to the model)
SECTIONS = {
    "guidance": ("G", "GUIDANCE (how to answer; always applied)"),
    "facts": ("F", "ABOUT THE USER"),
    "dates": ("D", "DATES & PLANS"),
    "goals": ("O", "GOALS"),
    "tried": ("T", "ALREADY TRIED"),
    "situations": ("S", "SITUATIONS (when · who · what happened · felt · did · outcome)"),
}


# Status -> label shown to the model
LABELS = {"open": "", "resolved": " (RESOLVED)", "set_aside": " (SET ASIDE)"}
# Action from the UPDATE step -> status it sets
STATUS_ACTIONS = {"resolve": "resolved", "set_aside": "set_aside", "reopen": "open"}


@dataclass
class Item:
    id: str
    section: str
    text: str
    # open:      normal
    # resolved:  "we're all good now": not brought up on its own, but recalled when
    #            the topic or a similar situation comes back
    # set_aside: "forget I said that": only used if the user raises it again
    status: str = "open"


@dataclass
class Memory:
    items: list[Item] = field(default_factory=list)
    counter: int = 0  # used to give every new item a unique id

    # --- reading -----------------------------------------------------------

    def section(self, name: str) -> list[Item]:
        return [item for item in self.items if item.section == name]

    def get(self, item_id: str) -> Item | None:
        return next((item for item in self.items if item.id == item_id), None)

    def closed(self) -> list[Item]:
        """Items that are settled or set aside."""
        return [item for item in self.items if item.status != "open"]

    def render(self, include_guidance: bool = True, include_closed: bool = True) -> str:
        """The overview as text, the way the model sees it."""
        parts = []
        for name, (_, heading) in SECTIONS.items():
            if name == "guidance" and not include_guidance:
                continue
            items = [i for i in self.section(name) if include_closed or i.status == "open"]
            if items:
                lines = "\n".join(
                    f"  [{item.id}]{LABELS[item.status]} {item.text}"
                    for item in items)
                parts.append(f"{heading}\n{lines}")
        return "\n\n".join(parts) if parts else "(empty: nothing remembered yet)"

    # --- changing ----------------------------------------------------------

    def add(self, section: str, text: str) -> Item:
        if section not in SECTIONS:
            raise ValueError(f"Unknown section: {section}")
        self.counter += 1
        item = Item(id=f"{SECTIONS[section][0]}{self.counter}", section=section, text=text)
        self.items.append(item)
        return item

    def update(self, item_id: str, text: str) -> bool:
        item = self.get(item_id)
        if item is None:
            return False
        item.text = text
        return True

    def set_status(self, item_id: str, status: str, text: str = "") -> bool:
        item = self.get(item_id)
        if item is None:
            return False
        item.status = status
        if text:
            item.text = text
        return True

    def remove(self, item_id: str) -> bool:
        item = self.get(item_id)
        if item is None:
            return False
        self.items.remove(item)
        return True

    def apply(self, changes: list[dict]) -> list[str]:
        """Apply the UPDATE step's changes. Returns a readable log of what happened."""
        log = []
        for change in changes:
            action, text, item_id = change["action"], change["text"], change["id"]
            secret = looks_secret(text) if text else None
            if secret and action != "remove":
                # Never store anything that looks like a secret, whatever the model says.
                log.append(f"blocked: looks like a {secret}")
                continue
            if action == "add" and change["section"] in SECTIONS and text:
                item = self.add(change["section"], text)
                log.append(f"+ [{item.id}] {text}")
            elif action == "update" and self.update(item_id, text):
                log.append(f"~ [{item_id}] {text}")
            elif action in STATUS_ACTIONS and item_id:
                if self.set_status(item_id, STATUS_ACTIONS[action], text):
                    log.append(f"{action} [{item_id}]")
            elif action in ("resolve", "set_aside") and change["section"] in SECTIONS and text:
                # Already settled / set aside when first mentioned: store it that way.
                item = self.add(change["section"], text)
                item.status = STATUS_ACTIONS[action]
                log.append(f"+ [{item.id}] {text} ({item.status})")
            elif action == "remove" and self.remove(item_id):
                log.append(f"- [{item_id}]")
            # Anything else (unknown id, empty text) is ignored on purpose:
            # a bad suggestion from the model must never corrupt the memory.
        return log

    # --- saving between chats ---------------------------------------------

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False))

    @classmethod
    def load(cls, path: str | Path) -> "Memory":
        path = Path(path)
        if not path.exists():
            return cls()
        data = json.loads(path.read_text())
        return cls(items=[Item(**item) for item in data["items"]], counter=data["counter"])
