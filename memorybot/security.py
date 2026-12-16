"""Protections for the bot's memory.

The UPDATE step is told never to store secrets, but a model can slip. So every
text is also checked here, by plain code, before it is saved. If it looks like
a secret, it is not stored at all.
"""

import re

# "password: X", "my PIN is 1234", "passwort Sunflower!2024"... where the value
# contains a digit or symbol. "User forgot their password" alone is fine.
_KEYWORD_VALUE = re.compile(
    r"\b(password|passwort|passcode|passphrase|pin|cvc|cvv|security code)\b"
    r"\s*(is|was|:|=)?\s*\S*[\d!@#$%^&*?]\S*",
    re.IGNORECASE,
)
# Card numbers: 13 to 19 digits, possibly separated by spaces or dashes.
_CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
# IBAN: two letters, two digits, then 11 to 30 letters/digits (spaces allowed).
_IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b")
# Common API key and token formats.
_TOKEN = re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b")


def _luhn_ok(digits: str) -> bool:
    """The checksum all card numbers pass; filters out phone numbers and the like."""
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d)
        if i % 2 == 1:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


def looks_secret(text: str) -> str | None:
    """Return the kind of secret the text seems to contain, or None if it looks safe."""
    if _KEYWORD_VALUE.search(text):
        return "password or code"
    for match in _CARD.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if _luhn_ok(digits):
            return "card number"
    if _IBAN.search(text):
        return "bank account number"
    if _TOKEN.search(text):
        return "API key or token"
    return None
