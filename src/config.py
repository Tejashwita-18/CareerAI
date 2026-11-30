"""
App-wide settings in one place, so they're easy to find and change.
"""

import os

from dotenv import load_dotenv

load_dotenv()

APP_NAME = "CareerAI"

# ----------------------------------------------------------------------
# File limits
# ----------------------------------------------------------------------

MAX_FILE_MB = 10
MAX_PDF_PAGES = 20

RESUME_FILE_TYPES = ["pdf", "docx"]
JD_FILE_TYPES = ["pdf", "docx", "txt", "md"]

# ----------------------------------------------------------------------
# Gemini
# ----------------------------------------------------------------------

# Tried in order. If one model is busy, slow or out of quota, the next one is used.
# gemini-3.6-flash goes first because it answered reliably in testing, while the
# newer gemini-3.8-flash was often too busy to reply on the free tier.
DEFAULT_GEMINI_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]

GEMINI_TIMEOUT_SECONDS = 30      # longest wait for one request
GEMINI_TOTAL_SECONDS = 75        # longest wait for all tries together

# ----------------------------------------------------------------------
# Scoring
# ----------------------------------------------------------------------

# Nice-to-have skills count for half as much as required skills.
PREFERRED_SKILL_WEIGHT = 0.5

# (minimum score, label) from best to worst
MATCH_BANDS = [
    (75, "Strong match"),
    (50, "Good match"),
    (30, "Partial match"),
    (0, "Low match"),
]


def get_match_label(score):
    """Return the label for a match score between 0 and 100."""
    for minimum, label in MATCH_BANDS:
        if score >= minimum:
            return label
    return MATCH_BANDS[-1][1]


def read_secret(name):
    """
    Read a setting from Streamlit secrets (used when deployed) or from
    environment variables / the .env file (used locally).
    """
    try:
        import streamlit as st

        if name in st.secrets:
            value = str(st.secrets[name]).strip()
            if value:
                return value
    except Exception:
        # No secrets file, or not running inside Streamlit.
        pass

    return os.getenv(name, "").strip()


def get_gemini_models():
    """Models to try, from GEMINI_MODELS (comma-separated) or the defaults."""
    setting = read_secret("GEMINI_MODELS")
    if not setting:
        return list(DEFAULT_GEMINI_MODELS)

    models = []
    for name in setting.split(","):
        name = name.strip()
        if name:
            models.append(name)
    return models or list(DEFAULT_GEMINI_MODELS)
