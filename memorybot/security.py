"""Protections for the bot's memory.

The UPDATE step is told never to store secrets, but a model can slip. So every
text is also checked here, by plain code, before it is saved. If it looks like
a secret, it is not stored at all.
"""

import re
import string

# Words that announce a secret. "door code", "wifi key" and "login" count too.
_SECRET_WORD = (
    r"(password|passwort|passwd|pwd|passcode|passphrase|pin|cvc|cvv|login|"
    r"(security|access|door|alarm|safe|wifi|wi-fi) (code|key|password))"
)
# The secret word followed by a value of ANY form: "password is purple monkey",
# "door code: 4711". This rule fails safe: "password was reset" is also blocked,
# because a wrongly blocked note costs little and a stored password costs a lot.
_KEYWORD_VALUE = re.compile(
    r"\b" + _SECRET_WORD + r"\b\s*(is|was|:|=)\s*\S+", re.IGNORECASE)
# The secret word directly followed by something that looks like a password:
# "passwort Sunflower!2024", "login Xk9#mQ2vL!". "forgot their password" is fine.
_KEYWORD_THEN_CODE = re.compile(
    r"\b" + _SECRET_WORD + r"\b\s+\S*[\d!@#$%^&*?]\S*", re.IGNORECASE)
# A long random-looking string, with or without a secret word: 10+ characters
# mixing at least three of lowercase, uppercase, digits and symbols, one of them digits.
_LONG_TOKEN = re.compile(r"\S{10,}")


def _random_looking(text: str) -> bool:
    for match in _LONG_TOKEN.finditer(text):
        word = match.group().strip(string.punctuation)
        if "://" in word or "@" in word and "." in word.split("@")[-1]:
            continue  # links and email addresses
        kinds = sum([
            any(c.islower() for c in word),
            any(c.isupper() for c in word),
            any(c.isdigit() for c in word),
            any(not c.isalnum() for c in word),
        ])
        # A digit is required, so "Christmas?" or "Well-Known" are not codes.
        if len(word) >= 10 and kinds >= 3 and any(c.isdigit() for c in word):
            return True
    return False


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
    if _KEYWORD_VALUE.search(text) or _KEYWORD_THEN_CODE.search(text):
        return "password or code"
    for match in _CARD.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if _luhn_ok(digits):
            return "card number"
    if _IBAN.search(text):
        return "bank account number"
    if _TOKEN.search(text):
        return "API key or token"
    if _random_looking(text):
        return "random-looking code"
    return None
