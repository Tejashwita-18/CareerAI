"""
The two input panels (resume and job), the buttons and the optional API key.
"""

import streamlit as st

from src.config import JD_FILE_TYPES, MAX_FILE_MB, RESUME_FILE_TYPES
from src.ui.components import esc, show

JD_MODES = ["Paste text", "Upload a file", "Use a link"]


def _step_title(number, title, help_text):
    show(f"""
<p class="step-title"><span class="step-number">{number}</span>{esc(title)}</p>
<p class="step-help">{esc(help_text)}</p>
""")


def render_inputs():
    """
    Draw the input panels and return what the user entered:
    {"resume_file", "jd_mode", "jd_text", "jd_file", "jd_url"}.
    """
    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(key="resume_panel"):
            _step_title(1, "Your resume", f"PDF or Word (.docx), up to {MAX_FILE_MB} MB.")
            resume_file = st.file_uploader(
                "Resume file",
                type=RESUME_FILE_TYPES,
                key="resume_file",
                label_visibility="collapsed",
            )

    with right:
        with st.container(key="job_panel"):
            _step_title(2, "The job", "Paste the ad, upload it, or add a link to the posting.")

            # All three tabs are drawn on every run, so switching tabs never
            # loses what was typed. The selected tab is in st.session_state.jd_mode.
            paste_tab, file_tab, link_tab = st.tabs(JD_MODES, key="jd_mode", on_change="rerun")

            with paste_tab:
                st.text_area(
                    "Job description text",
                    key="jd_text",
                    height=150,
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
                st.caption("PDF, Word (.docx) or text file. Any text encoding works.")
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

    return {
        "resume_file": resume_file,
        "jd_mode": st.session_state.get("jd_mode") or JD_MODES[0],
        "jd_text": st.session_state.get("jd_text", ""),
        "jd_file": st.session_state.get("jd_file"),
        "jd_url": st.session_state.get("jd_url", ""),
    }


def render_actions(ai_mode):
    """
    Draw the buttons and the AI status line.
    ai_mode is "server", "user" or "off". Returns (check_clicked, sample_clicked).
    """
    button_column, sample_column, _ = st.columns([0.24, 0.3, 0.46], vertical_alignment="center")
    with button_column:
        check_clicked = st.button("Check my resume", type="primary", width="stretch")
    with sample_column:
        sample_clicked = st.button("Try it with a sample resume", type="tertiary")

    if ai_mode == "server":
        status = "<b>AI feedback is on</b>, powered by Google Gemini."
    elif ai_mode == "user":
        status = "<b>AI feedback is on</b>, using your Gemini API key."
    else:
        status = (
            "<b>AI feedback is off</b> because no Gemini API key is set. "
            "You'll still get the skill match and ATS check."
        )
    show(f'<p class="ai-status">{status}</p>')

    return check_clicked, sample_clicked


def render_api_key_box(server_has_key):
    """Optional box where visitors can use their own Gemini key."""
    with st.expander("Use your own Gemini API key (optional)"):
        if server_has_key:
            st.caption(
                "This app already has a key. Add your own if Gemini is busy or out of quota. "
                "It's only kept for this browser session and never stored."
            )
        else:
            st.caption(
                "Get a free key from Google AI Studio (aistudio.google.com/apikey). "
                "It's only kept for this browser session and never stored."
            )
        st.text_input("Gemini API key", type="password", key="user_api_key", placeholder="Paste your key")
