"""The overview: a short, structured note of what matters about the user.

Every item lives in one section and has a short id (G1, F3, S2...), so the
CONNECT step can point at items and the UPDATE step can change or remove them.
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

# Section name -> (id prefix, heading shown to the model)
SECTIONS = {
    "guidance": ("G", "GUIDANCE (how to answer; always applied)"),
    "facts": ("F", "ABOUT THE USER"),
    "dates": ("D", "DATES & PLANS"),
    "goals": ("O", "GOALS"),
    "tried": ("T", "ALREADY TRIED"),
    "situations": ("S", "SITUATIONS (when · who · what happened · felt · did · outcome)"),
}


@dataclass
class Item:
    id: str
    section: str
    text: str
    status: str = "open"  # "resolved" = closed: never brought up on its own again


@dataclass
class Memory:
    items: list[Item] = field(default_factory=list)
    counter: int = 0  # used to give every new item a unique id

    # --- reading -----------------------------------------------------------

    def section(self, name: str) -> list[Item]:
        return [item for item in self.items if item.section == name]

    def get(self, item_id: str) -> Item | None:
        return next((item for item in self.items if item.id == item_id), None)

    def render(self, include_guidance: bool = True) -> str:
        """The overview as text, the way the model sees it."""
        parts = []
        for name, (_, heading) in SECTIONS.items():
            if name == "guidance" and not include_guidance:
                continue
            items = self.section(name)
            if items:
                lines = "\n".join(
                    f"  [{item.id}]{' (RESOLVED)' if item.status == 'resolved' else ''} {item.text}"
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

    def resolve(self, item_id: str, text: str = "") -> bool:
        """Mark an item as closed ("we're all good now", "problem solved")."""
        item = self.get(item_id)
        if item is None:
            return False
        item.status = "resolved"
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
            if action == "add" and change["section"] in SECTIONS and text:
                item = self.add(change["section"], text)
                log.append(f"+ [{item.id}] {text}")
            elif action == "update" and self.update(item_id, text):
                log.append(f"~ [{item_id}] {text}")
            elif action == "resolve" and self.resolve(item_id, text):
                log.append(f"✓ [{item_id}] resolved")
            elif action == "resolve" and not item_id and change["section"] in SECTIONS and text:
                # Already settled when first mentioned: store it as resolved straight away.
                item = self.add(change["section"], text)
                item.status = "resolved"
                log.append(f"✓ [{item.id}] {text} (resolved)")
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
