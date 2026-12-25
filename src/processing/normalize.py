"""Text normalization and Unicode sanity checks for Burmese text.

Normalization is kept separate from the original text: callers store the normalized
string in a separate field/artifact and never overwrite the raw ``text`` field.
"""

from __future__ import annotations

import unicodedata

MYANMAR_RANGES = (
    (0x1000, 0x109F),  # Myanmar
    (0xAA60, 0xAA7F),  # Myanmar Extended-A
    (0xA9E0, 0xA9FF),  # Myanmar Extended-B
)

# Issues that should reject a record during structural validation. ``not_nfc`` is
# informational because raw text is preserved and normalized separately.
CRITICAL_UNICODE_ISSUES = frozenset(
    {
        "replacement_character",
        "control_character",
        "format_character",
        "surrogate",
        "unexpected_whitespace",
        "missing_myanmar_script",
        "leading_combining_mark",
    }
)


def normalize_text(text: str, form: str = "NFC") -> str:
    """Return NFC-normalized text with collapsed whitespace.

    This is a technical normalization step, not a complete Burmese orthographic
    correction system. The original text must be preserved separately.
    """
    normalized = unicodedata.normalize(form, text)
    return " ".join(normalized.split())


def contains_myanmar_script(text: str) -> bool:
    for char in text:
        codepoint = ord(char)
        if any(lo <= codepoint <= hi for lo, hi in MYANMAR_RANGES):
            return True
    return False


def find_unicode_issues(text: str) -> list[str]:
    """Return a list of issue codes found in ``text`` (may contain duplicates).

    Checks include replacement characters, control/format/surrogate code points,
    unexpected whitespace, missing Myanmar script, leading combining marks, and
    whether the raw text is already NFC-normalized.
    """
    issues: list[str] = []

    if not unicodedata.is_normalized("NFC", text):
        issues.append("not_nfc")

    if "\ufffd" in text:
        issues.append("replacement_character")

    for char in text:
        category = unicodedata.category(char)
        if category == "Cs" or 0xD800 <= ord(char) <= 0xDFFF:
            issues.append("surrogate")
        elif category == "Cc" and char not in "\t\n\r":
            issues.append("control_character")
        elif category == "Cf":
            issues.append("format_character")

    if (
        text != text.strip()
        or "  " in text
        or any(ch.isspace() and ch != " " for ch in text)
    ):
        issues.append("unexpected_whitespace")

    if not contains_myanmar_script(text):
        issues.append("missing_myanmar_script")

    stripped = text.strip()
    if stripped and unicodedata.category(stripped[0]).startswith("M"):
        issues.append("leading_combining_mark")

    # Preserve order while deduplicating.
    return list(dict.fromkeys(issues))


def is_unicode_valid(text: str) -> bool:
    """Return True when no critical Unicode issues are present.

    Non-NFC raw text is allowed here because normalization is stored separately.
    """
    issues = set(find_unicode_issues(text))
    return not (issues & CRITICAL_UNICODE_ISSUES)
