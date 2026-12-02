"""
Small HTML building blocks used across the interface.

Every piece of text that comes from a file, a web page or Gemini goes
through esc() first, so it can't inject HTML into the page.
"""

import html

import streamlit as st

# Served from the static/ folder (Streamlit strips inline <svg> from HTML).
LOGO_IMG = '<img src="app/static/logo.svg" alt="" width="28" height="28">'
GITHUB_ICON = '<span class="github-icon" aria-hidden="true"></span>'

# Badge text for each status. The colour is set by the CSS class.
BADGES = {
    "found": "Found",
    "missing": "Missing",
    "missing soft": "Missing",
    "covered": "Not needed",
    "pass": "Passed",
    "warn": "Could be better",
    "fail": "Needs fixing",
}


def esc(text):
    """Escape text so it's shown as text, never run as HTML."""
    return html.escape(str(text or ""), quote=True)


def show(markup):
    """Render a block of our own HTML."""
    st.html(markup)


def icon(name, colour=""):
    """
    A Material Symbols icon (the icon font Streamlit already loads).
    With a colour ("blue", "teal", "orange" or "violet") it sits in a
    tinted square, as on the score cards.
    """
    glyph = f'<span class="mi" aria-hidden="true">{name}</span>'
    if colour:
        return f'<span class="icon-chip {colour}">{glyph}</span>'
    return glyph


def badge(status):
    """A small coloured label such as "Found" or "Needs fixing"."""
    return f'<span class="badge {status}">{BADGES[status]}</span>'


def section_title(title, help_text="", first=False):
    """
    A heading inside a results tab, with an optional line of help.
    first=True for the heading at the very top of a tab (no space above it).
    """
    css_class = "section-title first" if first else "section-title"
    markup = f'<h3 class="{css_class}">{esc(title)}</h3>'
    if help_text:
        markup += f'<p class="section-help">{esc(help_text)}</p>'
    return markup


def empty_note(text):
    return f'<p class="empty-note">{esc(text)}</p>'


def item_list(items, style, empty_text="Nothing to note here."):
    """
    A list of sentences.

    style is "good" (a tick before each item), "gap" (a dash before each
    item) or "steps" (numbered, for things to do in order).
    """
    if not items:
        return empty_note(empty_text)

    rows = ""
    for item in items:
        rows += f"<li>{esc(item)}</li>"

    tag = "ol" if style == "steps" else "ul"
    return f'<{tag} class="item-list {style}">{rows}</{tag}>'


def chips(words, empty_text):
    """Plain word tags, e.g. other skills or keywords to add."""
    if not words:
        return empty_note(empty_text)

    spans = ""
    for word in words:
        spans += f'<span class="chip">{esc(word)}</span>'
    return f'<div class="chip-row">{spans}</div>'
