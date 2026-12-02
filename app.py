"""
CareerAI: see how well your resume fits a job, and what to change.

Run locally:   streamlit run app.py
"""

import hashlib
import logging
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st

from src.ai.feedback_generator import request_gemini_feedback
from src.config import get_gemini_models, read_secret
from src.core.analyzer import analyze
from src.core.models import InputError
from src.parsers.jd_parser import parse_jd_file, parse_jd_text, parse_jd_url
from src.parsers.resume_parser import parse_resume
from src.ui.footer import render_footer
from src.ui.header import render_header
from src.ui.results import render_results, render_welcome
from src.ui.theme import load_theme
from src.ui.upload_section import CHECK_BUTTON, JD_MODES, render_sidebar

APP_DIR = Path(__file__).resolve().parent
SAMPLES_DIR = APP_DIR / "assets" / "samples"

logger = logging.getLogger("careerai")

st.set_page_config(
    page_title="CareerAI: check your resume against a job ad",
    page_icon=str(APP_DIR / "static" / "favicon.png"),
    layout="wide",
    initial_sidebar_state="auto",       # open on computers, closed on phones
)


# ----------------------------------------------------------------------
# Cached helpers (errors are never cached, only successful results)
# ----------------------------------------------------------------------

@st.cache_data(ttl=6 * 60 * 60, max_entries=500, show_spinner=False)
def cached_gemini_request(prompt, _api_key, models):
    """Same resume + same job = same feedback, so don't ask Gemini twice."""
    return request_gemini_feedback(prompt, _api_key, models)


@st.cache_data(ttl=60 * 60, max_entries=200, show_spinner=False)
def cached_fetch_job(url):
    return parse_jd_url(url)


# ----------------------------------------------------------------------
# Reading the inputs
# ----------------------------------------------------------------------

def get_api_key():
    """Return (api_key, mode) where mode is "user", "server" or "off"."""
    user_key = (st.session_state.get("user_api_key") or "").strip()
    if user_key:
        return user_key, "user"

    server_key = read_secret("GEMINI_API_KEY")
    if server_key:
        return server_key, "server"

    return "", "off"


def first_line(text, max_length=70):
    """The first non-empty line of some text, shortened if needed."""
    for line in text.split("\n"):
        line = line.strip(" •-#*")
        if line:
            if len(line) > max_length:
                line = line[:max_length].rstrip() + "…"
            return line
    return "the job description"


def read_job(inputs):
    """Read the job from whichever tab is selected. Returns (job, label)."""
    mode = inputs["jd_mode"]

    if mode == JD_MODES[1]:
        job_file = inputs["jd_file"]
        if job_file is None:
            raise InputError("Upload the job description file, or use one of the other tabs.")
        job = parse_jd_file(job_file.name, job_file.getvalue())
        return job, job_file.name

    if mode == JD_MODES[2]:
        url = (inputs["jd_url"] or "").strip()
        if not url:
            raise InputError("Paste a link to the job posting, or use one of the other tabs.")
        job = cached_fetch_job(url)
        host = urlparse(job.source).hostname or "the web"
        return job, f"{first_line(job.text)} ({host.removeprefix('www.')})"

    job = parse_jd_text(inputs["jd_text"])
    return job, first_line(job.text)


def input_signature(inputs):
    """A fingerprint of the current inputs, to notice when they change."""
    digest = hashlib.sha256()
    resume_file = inputs["resume_file"]
    if resume_file is not None:
        digest.update(resume_file.getvalue())
    digest.update(inputs["jd_mode"].encode())
    if inputs["jd_mode"] == JD_MODES[0]:
        digest.update((inputs["jd_text"] or "").encode())
    elif inputs["jd_mode"] == JD_MODES[1] and inputs["jd_file"] is not None:
        digest.update(inputs["jd_file"].getvalue())
    elif inputs["jd_mode"] == JD_MODES[2]:
        digest.update((inputs["jd_url"] or "").strip().encode())
    return digest.hexdigest()


# ----------------------------------------------------------------------
# Running an analysis
# ----------------------------------------------------------------------

def run_analysis(resume, job, resume_label, job_label, signature):
    api_key, _ = get_api_key()

    message = "Checking your resume against the job…"
    if api_key:
        message += " AI feedback usually takes 10 to 30 seconds."

    with st.spinner(message):
        result = analyze(
            resume,
            job,
            api_key=api_key,
            models=get_gemini_models(),
            request_function=cached_gemini_request,
        )

    st.session_state.result = result
    st.session_state.result_labels = (resume_label, job_label)
    st.session_state.result_signature = signature
    st.session_state.close_sidebar_on_phone = True


def check_user_inputs(inputs, error_slot):
    resume_file = inputs["resume_file"]
    if resume_file is None:
        error_slot.error("Add your resume first (PDF or Word).", icon=":material/upload_file:")
        return

    try:
        resume = parse_resume(resume_file.name, resume_file.getvalue())
        job, job_label = read_job(inputs)
    except InputError as error:
        error_slot.error(str(error), icon=":material/error:")
        return

    run_analysis(resume, job, resume_file.name, job_label, input_signature(inputs))


def check_sample():
    resume = parse_resume("sample_resume.pdf", (SAMPLES_DIR / "sample_resume.pdf").read_bytes())
    job = parse_jd_file("sample_job.txt", (SAMPLES_DIR / "sample_job.txt").read_bytes())
    run_analysis(resume, job, "Sample resume (Jordan Lee)", "Graduate Data Analyst (sample job ad)", signature=None)


# ----------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------

# On a phone the side panel covers the page, so close it once results are ready.
CLOSE_SIDEBAR_ON_PHONE = """
<script>
setTimeout(function () {
  if (window.innerWidth > 760) { return; }
  var sidebar = document.querySelector('[data-testid="stSidebar"]');
  var button = document.querySelector('[data-testid="stSidebarCollapseButton"] button');
  if (sidebar && button && sidebar.getAttribute("aria-expanded") === "true") { button.click(); }
  window.scrollTo({ top: 0, behavior: "smooth" });
}, 250);
</script>
"""

UNEXPECTED_ERROR = (
    "Something unexpected went wrong while checking your resume. Please try again. "
    "If it keeps happening, try a different file."
)


def run_safely(action, error_slot, *args):
    """Run an analysis, showing a friendly message if anything breaks."""
    try:
        action(*args)
    except Exception:
        logger.exception("Analysis failed")
        error_slot.error(UNEXPECTED_ERROR, icon=":material/error:")


def main():
    load_theme()

    _, ai_mode = get_api_key()
    inputs, check_clicked, sample_clicked, error_slot = render_sidebar(
        ai_mode, server_has_key=bool(read_secret("GEMINI_API_KEY"))
    )

    if check_clicked:
        run_safely(check_user_inputs, error_slot, inputs, error_slot)
    elif sample_clicked:
        run_safely(check_sample, error_slot)

    result = st.session_state.get("result")
    render_header(st.session_state.result_labels if result is not None else None)

    if result is None:
        if render_welcome():
            main_error = st.empty()
            run_safely(check_sample, main_error)
            if st.session_state.get("result") is not None:
                st.rerun()
    else:
        saved_signature = st.session_state.get("result_signature")
        if saved_signature and saved_signature != input_signature(inputs):
            st.info(f"Your inputs have changed since these results. Select **{CHECK_BUTTON}** to update them.",
                    icon=":material/refresh:")

        render_results(result)

        if st.session_state.pop("close_sidebar_on_phone", False):
            st.html(CLOSE_SIDEBAR_ON_PHONE, unsafe_allow_javascript=True)

    render_footer()


main()
