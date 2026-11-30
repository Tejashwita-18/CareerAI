"""
Small HTML building blocks used across the interface.

Every piece of text that comes from a file, a web page or Gemini goes
through esc() first, so it can't inject HTML into the page.
"""

import html

import streamlit as st

# Served from the static/ folder (Streamlit strips inline <svg> from HTML).
LOGO_IMG = '<img src="app/static/logo.svg" alt="" width="30" height="30">'
GITHUB_ICON = '<span class="github-icon" aria-hidden="true"></span>'

ICONS = {"found": "✓", "missing": "✕", "warn": "!"}
SCREEN_READER_STATUS = {"found": "on your resume", "missing": "missing"}


def esc(text):
    """Escape text so it's shown as text, never run as HTML."""
    return html.escape(str(text or ""), quote=True)


def show(markup):
    """Render a block of our own HTML."""
    st.html(markup)


def badge(text, tone):
    """A small rounded label. tone: good, warn, bad or neutral."""
    return f'<span class="badge {tone}">{esc(text)}</span>'


def chip(name, kind, note="", soft=False):
    """
    A skill label shaped like a highlighter stroke.
    kind: "found", "missing" or "neutral". soft=True for nice-to-have skills.
    """
    classes = "chip " + kind
    if soft:
        classes += " soft"

    content = ""
    if kind in ICONS:
        content += f'<span aria-hidden="true">{ICONS[kind]}</span>'
    content += esc(name)
    if note:
        content += f"<small>{esc(note)}</small>"
    if kind in SCREEN_READER_STATUS:
        content += f'<span class="sr-only">({SCREEN_READER_STATUS[kind]})</span>'

    return f'<span class="{classes}">{content}</span>'


def chips(chip_list, empty_text="None"):
    """Wrap chips in a row, or show a short note if there are none."""
    if not chip_list:
        return f'<p class="empty-note">{esc(empty_text)}</p>'
    return '<div class="chips">' + "".join(chip_list) + "</div>"


def strip(parts, label):
    """
    A thin segmented bar. parts is a list of (kind, width, title):
    kind sets the colour, width the relative size, title the hover text.
    """
    spans = ""
    for kind, width, title in parts:
        spans += f'<span class="{kind}" style="flex:{width}" title="{esc(title)}"></span>'
    return f'<div class="strip" role="img" aria-label="{esc(label)}">{spans}</div>'


def point_list(items, kind):
    """
    A list with a mark in front of each item.
    kind: "found" (✓), "missing" (!) or "step" (1, 2, 3 ...).
    """
    if not items:
        return '<p class="empty-note">Nothing to show here.</p>'

    rows = ""
    for number, item in enumerate(items, start=1):
        if kind == "step":
            mark = f'<span class="mark step">{number}</span>'
        elif kind == "found":
            mark = '<span class="mark found" aria-hidden="true">✓</span>'
        else:
            mark = '<span class="mark missing" aria-hidden="true">!</span>'
        rows += f"<li>{mark}<span>{esc(item)}</span></li>"

    tag = "ol" if kind == "step" else "ul"
    return f'<{tag} class="point-list">{rows}</{tag}>'
