"""
Tidy up text that comes out of PDFs, Word files and web pages.
"""

import re
import unicodedata

# Characters that PDFs and websites often use, mapped to plain versions.
REPLACEMENTS = {
    "\x00": "",
    "​": "",        # zero-width space
    "﻿": "",        # byte order mark
    "­": "",        # soft hyphen
    "‐": "-",
    "‑": "-",
    "‒": "-",
    "–": "-",       # en dash
    "—": "-",       # em dash
    "−": "-",       # minus sign
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "": "•",       # Word's private-use bullet
    "": "•",
    "●": "•",
    "▪": "•",
    "\r\n": "\n",
    "\r": "\n",
    "\t": " ",
}


def clean_text(text):
    """
    Normalise text so skill matching works reliably.

    - Splits ligatures such as "ﬁ" into "fi" (common in PDFs)
    - Replaces curly quotes, odd dashes and bullets with plain ones
    - Collapses repeated spaces and blank lines
    """
    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)

    for old, new in REPLACEMENTS.items():
        text = text.replace(old, new)

    cleaned_lines = []
    for line in text.split("\n"):
        line = re.sub(r" {2,}", " ", line).strip()
        cleaned_lines.append(line)

    text = "\n".join(cleaned_lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def count_words(text):
    """Number of words in the text."""
    return len(text.split())


def shorten(text, max_chars):
    """Cut text to max_chars without breaking a word in half."""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    last_space = cut.rfind(" ")
    if last_space > max_chars * 0.8:
        cut = cut[:last_space]
    return cut + " …"
