"""
The side panel: the brand, the resume and job description inputs, the
buttons, the optional API key box and the credits.
"""

import streamlit as st

from src.config import JD_FILE_TYPES, MAX_FILE_MB, RESUME_FILE_TYPES
from src.ui.components import LOGO_IMG, esc, show
from src.ui.header import GITHUB_URL

JD_MODES = ["Paste", "File", "Link"]
CHECK_BUTTON = "Check resume"
SAMPLE_BUTTON = "Try with a sample resume"
LINKEDIN_URL = "https://www.linkedin.com/in/tejashwita-priya-4302311b9/"


def _field_title(number, title, help_text):
    show(f"""
<div class="field-head">
  <span class="field-step">{number}</span>
  <div>
    <p class="field-title">{esc(title)}</p>
    <p class="field-help">{esc(help_text)}</p>
  </div>
</div>
""")


def _resume_field():
    _field_title(1, "Your resume", f"PDF or Word (.docx), up to {MAX_FILE_MB} MB.")
    return st.file_uploader(
        "Resume file",
        type=RESUME_FILE_TYPES,
        key="resume_file",
        label_visibility="collapsed",
    )


def _job_field():
    _field_title(2, "The job description", "Paste it, upload a file or use a link.")

    # All three tabs are drawn on every run, so switching tabs never
    # loses what was typed. The selected tab is in st.session_state.jd_mode.
    paste_tab, file_tab, link_tab = st.tabs(JD_MODES, key="jd_mode", on_change="rerun")

    with paste_tab:
        st.text_area(
            "Job description text",
            key="jd_text",
            height=180,
            placeholder="Paste the full job ad here, including the skills and requirements.",
            label_visibility="collapsed",
        )
    with file_tab:
        st.file_uploader(
            "Job description file",
            type=JD_FILE_TYPES,
            key="jd_file",
            label_visibility="collapsed",
        )
        st.caption("PDF, Word (.docx) or text file.")
    with link_tab:
        st.text_input(
            "Link to the job posting",
            key="jd_url",
            placeholder="https://www.linkedin.com/jobs/view/…",
            label_visibility="collapsed",
        )
        st.caption(
            "Works with LinkedIn, Seek, Greenhouse, Lever, most company career pages and PDF links. "
            "If a site blocks automated reading, paste the text instead."
        )


def _ai_status(ai_mode):
    if ai_mode == "server":
        return '<p class="ai-status on"><span class="dot" aria-hidden="true"></span>AI feedback is on (Google Gemini)</p>'
    if ai_mode == "user":
        return '<p class="ai-status on"><span class="dot" aria-hidden="true"></span>AI feedback is on (your Gemini key)</p>'
    return (
        '<p class="ai-status"><span class="dot" aria-hidden="true"></span>'
        "AI feedback is off. You'll still get the skill match and ATS check.</p>"
    )


def _api_key_box(server_has_key):
    """Optional box where visitors can use their own Gemini key."""
    with st.expander("Use your own Gemini API key"):
        if server_has_key:
            st.caption(
                "Optional. Add your own if Gemini is busy or out of quota. "
                "It's only kept for this browser session and never stored."
            )
        else:
            st.caption(
                "Get a free key from Google AI Studio (aistudio.google.com/apikey). "
                "It's only kept for this browser session and never stored."
            )
        st.text_input("Gemini API key", type="password", key="user_api_key", placeholder="Paste your key")


def render_sidebar(ai_mode, server_has_key):
    """
    Draw the side panel. ai_mode is "server", "user" or "off".

    Returns (inputs, check_clicked, sample_clicked, error_slot), where
    inputs is {"resume_file", "jd_mode", "jd_text", "jd_file", "jd_url"}
    and error_slot is where input errors are shown.
    """
    with st.sidebar:
        show(f"""
<div class="side-brand">
  {LOGO_IMG}
  <div><p class="side-brand-name">CareerAI</p><p class="side-brand-tag">Resume match dashboard</p></div>
</div>
""")

        with st.container(key="side_inputs"):
            resume_file = _resume_field()
            _job_field()

        check_clicked = st.button(CHECK_BUTTON, type="primary", width="stretch", key="check_button")
        sample_clicked = st.button(SAMPLE_BUTTON, type="tertiary", key="sample_button_side")
        error_slot = st.empty()
        show(_ai_status(ai_mode))
        _api_key_box(server_has_key)

        show(f"""
<div class="side-credits">
  <p>Built by Tejashwita Priya</p>
  <p><a href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub</a>
     <a href="{LINKEDIN_URL}" target="_blank" rel="noopener">LinkedIn</a></p>
</div>
""")

    inputs = {
        "resume_file": resume_file,
        "jd_mode": st.session_state.get("jd_mode") or JD_MODES[0],
        "jd_text": st.session_state.get("jd_text", ""),
        "jd_file": st.session_state.get("jd_file"),
        "jd_url": st.session_state.get("jd_url", ""),
    }
    return inputs, check_clicked, sample_clicked, error_slot
