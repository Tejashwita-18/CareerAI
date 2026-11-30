"""
Custom styles for CareerAI.

Colours use CSS light-dark(), so every custom element follows whichever
theme (light or dark) the visitor picks in Streamlit's menu.

Design idea: a recruiter's marked-up job ad. Skills you have get a green
highlighter stroke, missing skills a pink one.
"""

import streamlit as st

CSS = """
<style>
:root {
  --ink: light-dark(#17213B, #E8ECF6);
  --muted: light-dark(#5B6478, #9AA3B8);
  --card: light-dark(#FFFFFF, #161B2B);
  --line: light-dark(rgba(23, 33, 59, 0.12), rgba(232, 236, 246, 0.12));
  --line-strong: light-dark(rgba(23, 33, 59, 0.24), rgba(232, 236, 246, 0.24));
  --blue: light-dark(#2445D9, #8FA4FF);
  --blue-soft: light-dark(#E6EBFF, rgba(143, 164, 255, 0.16));

  --found-bg: light-dark(#D3F5C4, rgba(110, 231, 120, 0.20));
  --found-ink: light-dark(#1D5E1A, #B4F5AC);
  --found-mark: light-dark(#22A33A, #4ADE80);

  --missing-bg: light-dark(#FFDCE3, rgba(251, 113, 133, 0.20));
  --missing-ink: light-dark(#9B1C3A, #FDB0BE);
  --missing-mark: light-dark(#E0405F, #FB7185);

  --warn-bg: light-dark(#FFF0C2, rgba(252, 211, 77, 0.16));
  --warn-ink: light-dark(#6E4800, #FCD34D);
  --warn-mark: light-dark(#E6A400, #FBBF24);

  --neutral-bg: light-dark(#ECEFF5, rgba(232, 236, 246, 0.08));

  --display: "Bricolage Grotesque", system-ui, sans-serif;
}

/* ---------- Page frame ---------- */

/* Streamlit's header is an invisible bar over the top of the page. Let clicks
   pass through it, so the brand bar's links and buttons work. */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"],
[data-testid="stHeader"] * { pointer-events: none !important; }
[data-testid="stDecoration"] { display: none; }

/* Streamlit's own menu stays in the page (the Light/Dark switch uses it)
   but is hidden, and kept invisible while the switch opens it. */
[data-testid="stMainMenu"] { visibility: hidden; }

/* Streamlit Cloud adds Fork and GitHub buttons here, which would sit on top
   of the brand bar. The brand bar already links to the code. */
[data-testid="stToolbarActions"] { display: none !important; }
body.careerai-quiet-menu [data-testid="stMainMenuPopover"] { opacity: 0 !important; pointer-events: none; }

.block-container {
  max-width: 1120px;
  padding-top: 1.25rem;
  padding-bottom: 4rem;
}

/* ---------- Brand bar ---------- */

.brand-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.25rem 0 2.25rem;
}
.brand {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-family: var(--display);
  font-weight: 700;
  font-size: 1.3rem;
  letter-spacing: -0.01em;
  color: var(--ink);
}
.brand img { display: block; width: 30px; height: 30px; }
.brand-actions {
  display: flex;
  align-items: center;
  gap: 1.25rem;
}

/* Light / Dark switch. The pressed look comes from light-dark(), so it's
   always right, even before the script runs. */
.theme-switch {
  display: inline-flex;
  padding: 3px;
  gap: 2px;
  border-radius: 999px;
  background: var(--neutral-bg);
  border: 1px solid var(--line);
}
.mode-probe { display: none; color: light-dark(rgb(1, 1, 1), rgb(2, 2, 2)); }
.mode-button {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  border: 1px solid transparent;
  border-radius: 999px;
  padding: 0.25rem 0.75rem 0.25rem 0.55rem;
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  background: transparent;
  color: var(--muted);
}
.mode-button:hover { color: var(--ink); }
.mode-button:focus-visible { outline: 2px solid var(--blue); outline-offset: 2px; }
.mode-button.light {
  background: light-dark(var(--card), transparent);
  color: light-dark(var(--ink), var(--muted));
  border-color: light-dark(var(--line-strong), transparent);
}
.mode-button.dark {
  background: light-dark(transparent, var(--card));
  color: light-dark(var(--muted), var(--ink));
  border-color: light-dark(transparent, var(--line-strong));
}
.ms-icon {
  font-family: "Material Symbols Rounded";
  font-size: 1.05rem;
  font-weight: normal;
  font-style: normal;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
  font-feature-settings: "liga";
  -webkit-font-smoothing: antialiased;
}

.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.95rem;
  color: var(--muted) !important;
  text-decoration: none !important;
}
.brand-link:hover { color: var(--ink) !important; }
.github-icon {
  width: 18px;
  height: 18px;
  background: currentColor;
  -webkit-mask: url("app/static/github.svg") center / contain no-repeat;
  mask: url("app/static/github.svg") center / contain no-repeat;
}

/* ---------- Hero ---------- */

.hero {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr);
  gap: 3rem;
  align-items: center;
  margin-bottom: 2.5rem;
}
.hero h1 {
  font-family: var(--display);
  font-weight: 700;
  font-size: clamp(2.3rem, 4.4vw, 3.5rem);
  line-height: 1.04;
  letter-spacing: -0.03em;
  margin: 0 0 1rem;
  padding: 0;
  color: var(--ink);
  max-width: 13ch;
}
.hero p.lede {
  font-size: 1.1rem;
  line-height: 1.55;
  color: var(--muted);
  max-width: 44ch;
  margin: 0;
}

.marked-ad {
  margin: 0;
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 1.4rem 1.5rem 1.2rem;
}
.marked-ad .ad-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin: 0 0 0.6rem;
}
.marked-ad .ad-title {
  font-family: var(--display);
  font-weight: 600;
  font-size: 1.05rem;
  margin: 0;
  color: var(--ink);
}
.marked-ad .ad-text {
  font-size: 1.02rem;
  line-height: 1.85;
  color: var(--ink);
  margin: 0 0 1rem;
}
.marked-ad .ad-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem 1.1rem;
  font-size: 0.85rem;
  color: var(--muted);
  border-top: 1px solid var(--line);
  padding-top: 0.8rem;
}
.marked-ad .ad-legend span { display: inline-flex; align-items: center; gap: 0.4rem; }
.swatch { width: 0.9rem; height: 0.55rem; border-radius: 2px 4px 3px 5px; display: inline-block; }
.swatch.found { background: var(--found-bg); outline: 1px solid var(--found-mark); }
.swatch.missing { background: var(--missing-bg); outline: 1px solid var(--missing-mark); }

/* Highlighter strokes: a band that doesn't quite fill the line height. */
.hl {
  padding: 0.05em 0.25em;
  border-radius: 3px 7px 4px 8px;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
  font-weight: 600;
}
.hl.found { background: linear-gradient(transparent 10%, var(--found-bg) 10%, var(--found-bg) 92%, transparent 92%); color: var(--found-ink); }
.hl.missing { background: linear-gradient(transparent 10%, var(--missing-bg) 10%, var(--missing-bg) 92%, transparent 92%); color: var(--missing-ink); }

/* ---------- Input panels ---------- */

.st-key-resume_panel, .st-key-job_panel {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 1.3rem 1.4rem 1.1rem;
}
.step-title {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-family: var(--display);
  font-weight: 650;
  font-size: 1.2rem;
  color: var(--ink);
  margin: 0;
}
.step-number {
  display: inline-grid;
  place-items: center;
  width: 1.6rem;
  height: 1.6rem;
  border-radius: 50%;
  background: var(--blue-soft);
  color: var(--blue);
  font-size: 0.9rem;
  font-weight: 700;
}
.step-help { color: var(--muted); font-size: 0.92rem; margin: 0.25rem 0 0; }

[data-testid="stFileUploaderDropzone"] {
  border: 1.5px dashed var(--line-strong);
  background: transparent;
  min-height: 7rem;
  border-radius: 12px;
}

/* Make both panels the same height, with the resume drop area filling the space. */
[data-testid="stLayoutWrapper"]:has(> .st-key-resume_panel),
[data-testid="stLayoutWrapper"]:has(> .st-key-job_panel) { height: 100%; }
.st-key-resume_panel, .st-key-job_panel { height: 100%; }
.st-key-resume_panel [data-testid="stElementContainer"]:has([data-testid="stFileUploader"]) { flex: 1 1 auto; display: flex; }
.st-key-resume_panel [data-testid="stFileUploader"] { flex: 1 1 auto; display: flex; flex-direction: column; }
.st-key-resume_panel [data-testid="stFileUploader"] > section,
.st-key-resume_panel [data-testid="stFileUploaderDropzone"] {
  flex: 1 1 auto;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  text-align: center;
}
/* Keep the Upload button and the size hint together in the middle,
   whether Streamlit lays them out side by side or stacked. */
.st-key-resume_panel [data-testid="stFileUploaderDropzoneInstructions"] {
  flex: 0 1 auto;
  align-self: center;
  justify-content: center;
  text-align: center;
}

/* ---------- Buttons ---------- */

[data-testid="stBaseButton-primary"] {
  min-height: 3rem;
  padding: 0 1.6rem;
  font-weight: 600;
  font-size: 1.02rem;
}
[data-testid="stBaseButton-primary"] p { font-weight: 600; font-size: 1.02rem; }
/* Dark text on the light periwinkle button in dark mode, for contrast. */
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primary"] p { color: light-dark(#FFFFFF, #0F1320) !important; }
[data-testid="stBaseButton-tertiary"] p { text-decoration: underline; text-underline-offset: 3px; }

.ai-status { font-size: 0.88rem; color: var(--muted); margin: 0.2rem 0 0; }
.ai-status b { color: var(--ink); font-weight: 600; }

/* ---------- Results ---------- */

.results-rule {
  border: 0;
  border-top: 1px solid var(--line);
  margin: 1.6rem 0 1.8rem;
}
.results-title {
  font-family: var(--display);
  font-weight: 700;
  font-size: 2rem;
  letter-spacing: -0.02em;
  margin: 0 0 0.2rem;
  padding: 0;
  color: var(--ink);
}
.results-meta { color: var(--muted); font-size: 0.95rem; margin: 0; }
.results-meta b { color: var(--ink); font-weight: 600; }

.score-panel {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 1.3rem 1.4rem 1.2rem;
  height: 100%;
}
.score-head { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.score-title { font-weight: 600; color: var(--ink); font-size: 1rem; }
.badge {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.85rem;
  font-weight: 600;
  padding: 0.15rem 0.6rem;
  border-radius: 999px;
}
.badge.good { background: var(--found-bg); color: var(--found-ink); }
.badge.warn { background: var(--warn-bg); color: var(--warn-ink); }
.badge.bad { background: var(--missing-bg); color: var(--missing-ink); }
.badge.neutral { background: var(--neutral-bg); color: var(--muted); }

.score-figure {
  font-family: var(--display);
  font-weight: 700;
  font-size: 3.6rem;
  line-height: 1;
  letter-spacing: -0.035em;
  color: var(--ink);
  margin: 0.9rem 0 1rem;
  font-variant-numeric: tabular-nums;
}
.score-figure .unit { font-size: 0.45em; font-weight: 600; letter-spacing: 0; color: var(--muted); margin-left: 0.1em; }

/* Thin segmented bar: one part per skill or check. */
.strip { display: flex; gap: 2px; height: 8px; margin-bottom: 0.9rem; }
.strip span { display: block; height: 100%; border-radius: 999px; min-width: 6px; }
.strip .found { background: var(--found-mark); }
.strip .missing { background: var(--missing-mark); }
.strip .warn { background: var(--warn-mark); }
.strip .empty { background: var(--neutral-bg); }

.score-lines { margin: 0 !important; padding: 0 !important; list-style: none; font-size: 0.95rem; color: var(--ink); }
.score-lines li { display: flex; align-items: center; gap: 0.5rem; margin: 0.2rem 0 !important; padding: 0 !important; }
.score-note { color: var(--muted); font-size: 0.85rem; margin: 0.7rem 0 0; line-height: 1.45; }

.dot { width: 0.6rem; height: 0.6rem; border-radius: 50%; display: inline-block; flex: none; }
.dot.found { background: var(--found-mark); }
.dot.missing { background: var(--missing-mark); }
.dot.warn { background: var(--warn-mark); }

.summary-box {
  border-left: 3px solid var(--blue);
  padding: 0.2rem 0 0.2rem 1.1rem;
  margin: 1.8rem 0 0.4rem;
}
.summary-box p { font-size: 1.12rem; line-height: 1.6; color: var(--ink); margin: 0; max-width: 72ch; }
.summary-source { color: var(--muted) !important; font-size: 0.85rem !important; margin-top: 0.5rem !important; }

.notice {
  display: flex;
  gap: 0.7rem;
  align-items: flex-start;
  background: var(--warn-bg);
  color: var(--warn-ink);
  border-radius: 12px;
  padding: 0.8rem 1rem;
  font-size: 0.94rem;
  line-height: 1.5;
  margin: 1rem 0 0.4rem;
}
.notice .icon { font-weight: 700; flex: none; }
.notice.info { background: var(--blue-soft); color: var(--ink); }
.notice.info .icon { color: var(--blue); }

/* ---------- Tabs ---------- */

.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; margin-top: 1.4rem; }
.stTabs [data-baseweb="tab"] p { font-size: 1rem; font-weight: 600; }

/* ---------- Lists inside tabs ---------- */

.section-title {
  font-family: var(--display);
  font-weight: 650;
  font-size: 1.15rem;
  color: var(--ink);
  margin: 1.2rem 0 0.6rem;
}
.section-help { color: var(--muted); font-size: 0.9rem; margin: -0.3rem 0 0.7rem; }
.tab-intro { margin-top: 1.2rem !important; }

.point-list { list-style: none; margin: 0 !important; padding: 0 !important; }
.point-list li {
  margin: 0 !important;
  display: grid;
  grid-template-columns: 1.5rem 1fr;
  gap: 0.3rem;
  padding: 0.55rem 0;
  border-bottom: 1px solid var(--line);
  line-height: 1.5;
  color: var(--ink);
}
.point-list li:last-child { border-bottom: none; }
.point-list .mark { font-weight: 700; }
.point-list .mark.found { color: var(--found-mark); }
.point-list .mark.missing { color: var(--missing-mark); }
.point-list .mark.warn { color: var(--warn-mark); }
.point-list .mark.step { color: var(--blue); font-family: var(--display); }

/* Skill chips look like highlighter strokes. */
.chips { display: flex; flex-wrap: wrap; gap: 0.45rem; margin: 0 0 0.4rem; }
.chip {
  display: inline-flex;
  align-items: baseline;
  gap: 0.35rem;
  padding: 0.28rem 0.65rem;
  border-radius: 4px 9px 5px 10px;
  font-size: 0.93rem;
  font-weight: 600;
  line-height: 1.3;
}
.chip small { font-weight: 500; opacity: 0.85; font-size: 0.8rem; }
.chip.found { background: var(--found-bg); color: var(--found-ink); }
.chip.missing { background: var(--missing-bg); color: var(--missing-ink); }
.chip.missing.soft { background: transparent; box-shadow: inset 0 0 0 1.5px var(--missing-mark); }
.chip.found.soft { background: transparent; box-shadow: inset 0 0 0 1.5px var(--found-mark); }
.chip.neutral { background: var(--neutral-bg); color: var(--ink); font-weight: 500; }
.empty-note { color: var(--muted); font-size: 0.93rem; margin: 0 0 0.4rem; }
.skill-note { color: var(--muted); font-size: 0.88rem; margin: 0.3rem 0 0; line-height: 1.5; }

/* ATS checklist */
.check-row {
  display: grid;
  grid-template-columns: 1.6rem 1fr auto;
  gap: 0.2rem 0.7rem;
  padding: 0.85rem 0;
  border-bottom: 1px solid var(--line);
}
.check-row:last-child { border-bottom: none; }
.check-icon {
  width: 1.4rem; height: 1.4rem; border-radius: 50%;
  display: grid; place-items: center;
  font-size: 0.8rem; font-weight: 700;
}
.check-icon.pass { background: var(--found-bg); color: var(--found-ink); }
.check-icon.warn { background: var(--warn-bg); color: var(--warn-ink); }
.check-icon.fail { background: var(--missing-bg); color: var(--missing-ink); }
.check-label { font-weight: 600; color: var(--ink); }
.check-points { color: var(--muted); font-size: 0.9rem; font-variant-numeric: tabular-nums; }
.check-detail, .check-tip { grid-column: 2 / 4; margin: 0; font-size: 0.93rem; line-height: 1.5; }
.check-detail { color: var(--muted); }
.check-tip { color: var(--ink); }

/* Bullet rewrites */
.rewrite {
  border: 1px solid var(--line);
  border-radius: 14px;
  overflow: hidden;
  margin-bottom: 0.8rem;
  background: var(--card);
}
.rewrite div { padding: 0.75rem 1rem; line-height: 1.55; }
.rewrite .before { color: var(--muted); border-bottom: 1px dashed var(--line-strong); }
.rewrite .after { color: var(--ink); }
.rewrite .tag { display: block; font-size: 0.8rem; font-weight: 600; margin-bottom: 0.15rem; }
.rewrite .before .tag { color: var(--muted); }
.rewrite .after .tag { color: var(--found-mark); }

.plan-item { padding: 0.75rem 0; border-bottom: 1px solid var(--line); }
.plan-item:last-child { border-bottom: none; }
.plan-item .plan-skill { font-weight: 650; color: var(--ink); }
.plan-item p { margin: 0.15rem 0 0; color: var(--ink); line-height: 1.5; font-size: 0.95rem; }
.plan-item p.why { color: var(--muted); }

/* ---------- Footer ---------- */

.site-footer {
  border-top: 1px solid var(--line);
  margin-top: 3.5rem;
  padding-top: 1.4rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.8rem 2rem;
  color: var(--muted);
  font-size: 0.88rem;
  line-height: 1.5;
}
.site-footer p { margin: 0; max-width: 60ch; }
.site-footer a { color: var(--ink) !important; }

/* Text for screen readers only */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* ---------- Small screens ---------- */

@media (max-width: 820px) {
  .hero { grid-template-columns: 1fr; gap: 1.6rem; }
  .brand-bar { padding-bottom: 1.4rem; }
  .score-figure { font-size: 3rem; }
}

@media (max-width: 560px) {
  .brand-link-text { display: none; }      /* keep just the GitHub icon */
  .brand-actions { gap: 0.9rem; }
}

@media (prefers-reduced-motion: reduce) {
  * { scroll-behavior: auto !important; transition: none !important; }
}
</style>
"""


def load_theme():
    """Add the custom styles to the page."""
    st.html(CSS)
