"""
Custom styles for the CareerAI dashboard.

Layout: a navy side panel with the inputs, and a light main area with
score cards, charts and panels.

Colour rules:
- blue is the main accent (buttons, links, the match score card)
- teal, orange and violet only label the three smaller score cards
- green, red and amber only ever mean a status:
  found / passed, missing must-have / needs fixing,
  missing nice-to-have / could be better

Colours use CSS light-dark(), so everything follows whichever theme
(light or dark) the visitor picks. The side panel's own colours are set
in .streamlit/config.toml.
"""

import streamlit as st

CSS = """
<style>
:root {
  --card: light-dark(#FFFFFF, #142033);
  --card-2: light-dark(#F5F8FC, #1A2840);
  --ink: light-dark(#13223A, #E4EBF4);
  --muted: light-dark(#5A6B82, #93A5BC);
  --line: light-dark(#E1E7F0, #24344A);
  --line-strong: light-dark(#CDD7E4, #31445E);
  --track: light-dark(#E7ECF3, #22324A);
  --shadow: 0 1px 2px light-dark(rgba(16, 36, 63, 0.06), rgba(0, 0, 0, 0.35)),
            0 6px 18px light-dark(rgba(16, 36, 63, 0.06), rgba(0, 0, 0, 0.2));

  --accent: light-dark(#2D6BDB, #5B9BF5);
  --accent-hover: light-dark(#2259BF, #7DB0F7);
  --accent-soft: light-dark(#E8F0FD, rgba(91, 155, 245, 0.15));
  --on-accent: light-dark(#FFFFFF, #071426);
  --hero: light-dark(#2459D1, #1D4AAE);
  --segment-on: light-dark(#FFFFFF, #2C3D56);

  --blue: light-dark(#2D6BDB, #7DB0F7);     --blue-bg: light-dark(#E6EFFD, rgba(125, 176, 247, 0.15));
  --teal: light-dark(#0E8585, #45CACA);     --teal-bg: light-dark(#DFF3F3, rgba(69, 202, 202, 0.14));
  --orange: light-dark(#C2600C, #F5A05A);   --orange-bg: light-dark(#FDEDDD, rgba(245, 160, 90, 0.14));
  --violet: light-dark(#6847D3, #A893F7);   --violet-bg: light-dark(#EEE9FD, rgba(168, 147, 247, 0.15));

  --good: light-dark(#17945B, #4CC38A);     --good-bg: light-dark(#E2F5EB, rgba(76, 195, 138, 0.15));
  --bad: light-dark(#D23F3F, #F27777);      --bad-bg: light-dark(#FDE7E7, rgba(242, 119, 119, 0.15));
  --warn: light-dark(#C98A0B, #F0B94A);     --warn-bg: light-dark(#FDF2D8, rgba(240, 185, 74, 0.15));
  --good-text: light-dark(#127347, #4CC38A);
  --bad-text: light-dark(#B42F2F, #F27777);
  --warn-text: light-dark(#8F6100, #F0B94A);
}

/* ---------- Streamlit frame ---------- */

/* Streamlit's header is an invisible bar over the top of the page. Let clicks
   pass through it, except for the button that reopens the side panel. */
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"],
[data-testid="stHeader"] * { pointer-events: none !important; }
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] * { pointer-events: auto !important; }
[data-testid="stDecoration"] { display: none; }

/* Streamlit's own menu stays in the page (the Light/Dark switch uses it)
   but is hidden, and kept invisible while the switch opens it. */
[data-testid="stMainMenu"] { visibility: hidden; }
body.careerai-quiet-menu [data-testid="stMainMenuPopover"] { opacity: 0 !important; pointer-events: none; }

/* Streamlit Cloud adds Fork and GitHub buttons here. The top bar already links to the code. */
[data-testid="stToolbarActions"] { display: none !important; }

.block-container {
  max-width: 1380px;
  padding: 1.4rem 2.25rem 2.5rem;
}

.mi {
  font-family: "Material Symbols Rounded";
  font-weight: normal;
  font-style: normal;
  font-size: 1.25rem;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
  direction: ltr;
  font-feature-settings: "liga";
  -webkit-font-smoothing: antialiased;
  display: inline-block;
}
.icon-chip {
  flex: none;
  display: inline-grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 10px;
}
.icon-chip.blue { color: var(--blue); background: var(--blue-bg); }
.icon-chip.teal { color: var(--teal); background: var(--teal-bg); }
.icon-chip.orange { color: var(--orange); background: var(--orange-bg); }
.icon-chip.violet { color: var(--violet); background: var(--violet-bg); }

/* ---------- Side panel ---------- */

[data-testid="stSidebar"] { border-right: 1px solid light-dark(#0B1B30, #1C3150); }
[data-testid="stSidebarHeader"] { height: 2.75rem; padding-top: 0.75rem; padding-bottom: 0; }
[data-testid="stSidebarUserContent"] { padding-top: 0; padding-bottom: 2rem; }

.side-brand { display: flex; align-items: center; gap: 0.7rem; margin: -0.25rem 0 0.4rem; }
.side-brand img { width: 36px; height: 36px; display: block; border-radius: 9px; box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.14); }
.side-brand-name { margin: 0; font-size: 1.15rem; font-weight: 600; color: #FFFFFF; line-height: 1.2; }
.side-brand-tag { margin: 0; font-size: 0.84rem; color: #9FB4CF; }

.st-key-side_inputs {
  gap: 0.75rem;
  padding: 1.1rem 0 0.25rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}
.field-head { display: flex; gap: 0.65rem; align-items: flex-start; margin-top: 0.35rem; }
.field-step {
  flex: none;
  display: grid;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  background: #2F6FE0;
  color: #FFFFFF;
  font-size: 0.8rem;
  font-weight: 600;
  margin-top: 0.05rem;
}
.field-title { margin: 0; font-size: 0.98rem; font-weight: 600; color: #FFFFFF; }
.field-help { margin: 0.05rem 0 0; font-size: 0.84rem; color: #9FB4CF; }

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
  border: 1px dashed rgba(255, 255, 255, 0.28);
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]:hover { border-color: #6FA2FF; background: rgba(111, 162, 255, 0.08); }
[data-testid="stSidebar"] small { color: #9FB4CF; }

/* Paste / Upload / Link as a segmented control */
[data-testid="stSidebar"] .stTabs [data-baseweb="tab-list"] {
  display: flex;
  gap: 2px;
  padding: 3px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 9px;
}
[data-testid="stSidebar"] .stTabs [data-baseweb="tab-highlight"],
[data-testid="stSidebar"] .stTabs [data-baseweb="tab-border"] { display: none; }
[data-testid="stSidebar"] .stTabs [data-baseweb="tab"] {
  flex: 1 1 0;
  justify-content: center;
  height: auto;
  margin: 0;
  padding: 0.32rem 0.4rem;
  border-radius: 7px;
}
[data-testid="stSidebar"] .stTabs [data-baseweb="tab"] p { font-size: 0.84rem; font-weight: 500; color: #B7C7DB; white-space: nowrap; }
[data-testid="stSidebar"] .stTabs [data-baseweb="tab"][aria-selected="true"] { background: rgba(255, 255, 255, 0.14); }
[data-testid="stSidebar"] .stTabs [data-baseweb="tab"][aria-selected="true"] p { color: #FFFFFF; }
[data-testid="stSidebar"] .stTabs [data-baseweb="tab-panel"] { padding-top: 0.6rem; }

[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] { min-height: 2.75rem; margin-top: 0.4rem; }
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] p { font-weight: 600; font-size: 1rem; color: #FFFFFF; }
[data-testid="stSidebar"] [data-testid="stBaseButton-tertiary"] p { color: #9CC3FF; font-weight: 500; }
[data-testid="stSidebar"] [data-testid="stBaseButton-tertiary"]:hover p { color: #FFFFFF; text-decoration: underline; text-underline-offset: 3px; }

.ai-status { display: flex; align-items: center; gap: 0.5rem; margin: 0; font-size: 0.84rem; line-height: 1.4; color: #9FB4CF; }
.ai-status .dot { flex: none; width: 8px; height: 8px; border-radius: 50%; background: #5D7593; }
.ai-status.on .dot { background: #4CC38A; box-shadow: 0 0 0 3px rgba(76, 195, 138, 0.2); }

[data-testid="stSidebar"] [data-testid="stExpander"] details {
  border: 1px solid rgba(255, 255, 255, 0.1);
  background: rgba(255, 255, 255, 0.03);
  border-radius: 10px;
}
[data-testid="stSidebar"] [data-testid="stExpander"] summary p { font-size: 0.88rem; color: #C9D6E6; }

.side-credits { margin-top: 0.5rem; padding-top: 1rem; border-top: 1px solid rgba(255, 255, 255, 0.1); }
.side-credits p { margin: 0 0 0.2rem; font-size: 0.82rem; color: #9FB4CF; }
.side-credits a { color: #C9DBFF !important; margin-right: 0.9rem; }

/* ---------- Top bar ---------- */

.top-bar { display: flex; align-items: center; justify-content: space-between; gap: 1rem 2rem; flex-wrap: wrap; margin-bottom: 0.25rem; }
/* When the side panel is closed, Streamlit's reopen button sits at the top left. */
body:has([data-testid="stSidebar"][aria-expanded="false"]) .top-bar { padding-left: 2.5rem; }
.top-bar-text { min-width: 0; }
.top-bar h1 { margin: 0; padding: 0; font-size: 1.6rem; font-weight: 600; line-height: 1.25; letter-spacing: -0.01em; color: var(--ink); }
.top-bar p { margin: 0.2rem 0 0; font-size: 0.95rem; color: var(--muted); }
.top-bar p b { font-weight: 600; color: var(--ink); }
.top-bar-actions { display: flex; align-items: center; gap: 1rem; }

.theme-switch {
  display: inline-flex;
  padding: 3px;
  gap: 2px;
  border-radius: 10px;
  background: var(--card);
  box-shadow: var(--shadow);
}
.mode-probe { display: none; color: light-dark(rgb(1, 1, 1), rgb(2, 2, 2)); }
.mode-button {
  border: 0;
  margin: 0;
  background: transparent;
  font: inherit;
  font-size: 0.86rem;
  font-weight: 500;
  line-height: 1.4;
  color: var(--muted);
  padding: 0.3rem 0.85rem;
  border-radius: 7px;
  cursor: pointer;
}
.mode-button:hover { color: var(--ink); }
.mode-button:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.mode-button.light { background: light-dark(var(--accent), transparent); color: light-dark(#FFFFFF, var(--muted)); }
.mode-button.dark { background: light-dark(transparent, var(--accent)); color: light-dark(var(--muted), var(--on-accent)); }

.code-link {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.42rem 0.85rem;
  border-radius: 10px;
  background: var(--card);
  box-shadow: var(--shadow);
  font-size: 0.86rem;
  font-weight: 500;
  color: var(--ink) !important;
  text-decoration: none !important;
}
.code-link:hover { color: var(--accent) !important; }
.code-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.github-icon {
  width: 16px;
  height: 16px;
  background: currentColor;
  -webkit-mask: url("app/static/github.svg") center / contain no-repeat;
  mask: url("app/static/github.svg") center / contain no-repeat;
}

/* ---------- Welcome (before the first check) ---------- */

.st-key-welcome {
  padding: 1.75rem 2rem;
  border-radius: 16px;
  background: light-dark(#DCE8FC, #16294A);
  border: 1px solid light-dark(#C5D8F8, #234068);
  gap: 1rem;
}
.welcome-text h2 { margin: 0 0 0.4rem; padding: 0; font-size: 1.35rem; font-weight: 600; color: var(--ink); }
.welcome-text p { margin: 0; max-width: 70ch; font-size: 0.98rem; line-height: 1.6; color: light-dark(#33475F, #B9C8DA); }
.welcome-text .phone-only { display: none; margin-top: 0.5rem; font-weight: 500; }
.st-key-welcome [data-testid="stBaseButton-primary"] { min-height: 2.75rem; padding: 0 1.3rem; }
.st-key-welcome [data-testid="stBaseButton-primary"] p,
.st-key-welcome [data-testid="stBaseButton-primary"] span { color: var(--on-accent) !important; font-weight: 600; }

.kpi-grid + .feature-grid { margin-top: 1.25rem; }
.feature-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.25rem; }
.feature { padding: 1.3rem 1.4rem; border-radius: 14px; background: var(--card); box-shadow: var(--shadow); }
.feature h3 { margin: 0.85rem 0 0.3rem; padding: 0; font-size: 1rem; font-weight: 600; color: var(--ink); }
.feature p { margin: 0; font-size: 0.9rem; line-height: 1.55; color: var(--muted); }

.kpi.empty .kpi-value { color: var(--muted); }

/* ---------- Score cards ---------- */

.kpi-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.75fr) repeat(3, minmax(0, 1fr));
  gap: 1.25rem;
}
.kpi {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 1.2rem 1.3rem 1.25rem;
  border-radius: 14px;
  background: var(--card);
  box-shadow: var(--shadow);
}
.kpi-top { display: flex; align-items: center; gap: 0.7rem; margin-bottom: 0.9rem; }
.kpi-label { margin: 0; font-size: 0.9rem; font-weight: 500; color: var(--muted); }
.kpi-value {
  margin: 0 0 0.8rem;
  font-size: 2rem;
  font-weight: 600;
  line-height: 1;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
}
.kpi-value .unit { margin-left: 0.15rem; font-size: 1rem; font-weight: 500; letter-spacing: 0; color: var(--muted); }
.kpi-note { margin: auto 0 0; padding-top: 0.6rem; font-size: 0.86rem; line-height: 1.45; color: var(--muted); }

.bar { height: 8px; border-radius: 4px; background: var(--track); overflow: hidden; }
.bar span { display: block; height: 100%; border-radius: 4px; background: var(--accent); }
.bar.teal span { background: var(--teal); }
.bar.orange span { background: var(--orange); }
.bar.violet span { background: var(--violet); }

/* The match score card: solid blue, with a ring chart. */
.kpi.hero {
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  gap: 1.25rem;
  background: var(--hero);
  color: #FFFFFF;
}
.kpi.hero .kpi-label { color: rgba(255, 255, 255, 0.82); }
.hero-text { min-width: 0; }
.hero-verdict { margin: 0.3rem 0 0.5rem; font-size: 1.45rem; font-weight: 600; line-height: 1.2; color: #FFFFFF; }
.hero-note { margin: 0; font-size: 0.9rem; line-height: 1.5; color: rgba(255, 255, 255, 0.88); }

.donut {
  --size: 124px;
  position: relative;
  flex: none;
  display: grid;
  place-items: center;
  width: var(--size);
  height: var(--size);
  border-radius: 50%;
  background: conic-gradient(#FFFFFF calc(var(--p) * 1%), rgba(255, 255, 255, 0.22) 0);
}
.donut::before {
  content: "";
  position: absolute;
  inset: 13px;
  border-radius: 50%;
  background: var(--hero);
}
.donut-value {
  position: relative;
  font-size: 2rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: #FFFFFF;
}
.donut-value small { font-size: 0.95rem; font-weight: 500; margin-left: 0.05rem; }

/* ---------- Panels ---------- */

.st-key-results { gap: 1.25rem; }
.panel-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 1fr);
  gap: 1.25rem;
}
.panel {
  min-width: 0;
  padding: 1.3rem 1.4rem 1.4rem;
  border-radius: 14px;
  background: var(--card);
  box-shadow: var(--shadow);
}
.panel-head { margin-bottom: 1rem; }
.panel-head.row { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
.panel-head h3 { margin: 0; padding: 0; font-size: 1.05rem; font-weight: 600; line-height: 1.35; color: var(--ink); }
.panel-head p { margin: 0.15rem 0 0; font-size: 0.86rem; line-height: 1.45; color: var(--muted); }
.panel h4, .two-lists h4 { margin: 0 0 0.3rem; padding: 0; font-size: 0.92rem; font-weight: 600; color: var(--ink); }
.panel h4.sub-head { margin-top: 1.25rem; margin-bottom: 0.6rem; }

.source-tag {
  flex: none;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  background: var(--card-2);
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--muted);
  white-space: nowrap;
}
.source-tag.ai { background: var(--accent-soft); color: var(--accent); }
.source-tag .mi { font-size: 1rem; }

.lead { margin: 0 0 1.1rem; font-size: 1rem; line-height: 1.65; color: var(--ink); }
.two-lists { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.5rem; }

.notice { border: 1px solid; border-radius: 10px; padding: 0.7rem 0.9rem; margin: 0 0 1rem; font-size: 0.9rem; line-height: 1.5; color: var(--ink); }
.notice.info { background: var(--accent-soft); border-color: light-dark(#C8DAF7, #2C4A72); }
.notice.warning { background: var(--warn-bg); border-color: light-dark(#F0D9A4, #5C4A24); }

/* Chart legends: a coloured square and a label */
.legend { display: flex; flex-wrap: wrap; gap: 0.4rem 1.25rem; margin: -0.25rem 0 1rem; font-size: 0.84rem; color: var(--muted); }
.legend span { display: inline-flex; align-items: center; gap: 0.4rem; }
.key { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
.key.found, .key.pass { background: var(--good); }
.key.missing, .key.fail { background: var(--bad); }
.key.soft, .key.warn { background: var(--warn); }

/* Skills by area */
.area-chart { display: flex; flex-direction: column; gap: 0.75rem; }
.area-row { display: grid; grid-template-columns: 10.5rem minmax(0, 1fr) 3.6rem; align-items: center; gap: 0.9rem; }
.area-name { font-size: 0.88rem; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.area-track { height: 14px; }
.stack { display: flex; gap: 2px; height: 100%; min-width: 14px; }
.seg { display: block; height: 100%; min-width: 6px; }
.seg:first-child { border-radius: 4px 0 0 4px; }
.seg:last-child { border-radius: 0 4px 4px 0; }
.seg:only-child { border-radius: 4px; }
.seg.found { background: var(--good); }
.seg.missing { background: var(--bad); }
.seg.soft { background: var(--warn); }
.seg:hover { filter: brightness(1.1); }
.area-count { font-size: 0.84rem; color: var(--muted); text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }

/* ATS breakdown */
.ats-chart { display: flex; flex-direction: column; gap: 0.75rem; }
.ats-row { display: grid; grid-template-columns: minmax(0, 9.5rem) minmax(0, 1fr) 3rem; align-items: center; gap: 0.9rem; }
.ats-name { font-size: 0.88rem; color: var(--ink); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ats-track { height: 10px; border-radius: 5px; background: var(--track); overflow: hidden; }
.ats-fill { display: block; height: 100%; border-radius: 5px; }
.ats-fill.pass { background: var(--good); }
.ats-fill.warn { background: var(--warn); }
.ats-fill.fail { background: var(--bad); }
.ats-points { font-size: 0.84rem; color: var(--muted); text-align: right; font-variant-numeric: tabular-nums; }

/* Details panel with tabs */
.st-key-details_panel {
  padding: 1.3rem 1.4rem 1.5rem;
  border-radius: 14px;
  background: var(--card);
  box-shadow: var(--shadow);
  gap: 0.5rem;
}
.st-key-details_panel .panel-head { margin: 0; }
.st-key-details_panel .stTabs [data-baseweb="tab-list"] { gap: 0.4rem; }
.st-key-details_panel .stTabs [data-baseweb="tab"] {
  height: auto;
  margin: 0;
  padding: 0.45rem 0.9rem;
  border-radius: 8px;
}
.st-key-details_panel .stTabs [data-baseweb="tab"] p { font-size: 0.9rem; font-weight: 500; color: var(--muted); }
.st-key-details_panel .stTabs [data-baseweb="tab"]:hover p { color: var(--ink); }
.st-key-details_panel .stTabs [data-baseweb="tab"][aria-selected="true"] { background: var(--accent-soft); }
.st-key-details_panel .stTabs [data-baseweb="tab"][aria-selected="true"] p { color: var(--accent); font-weight: 600; }
.st-key-details_panel .stTabs [data-baseweb="tab-highlight"] { display: none; }
.st-key-details_panel .stTabs [data-baseweb="tab-border"] { background: var(--line); margin-top: 0.4rem; }
.st-key-details_panel .stTabs [data-baseweb="tab-panel"] { padding-top: 1.25rem; }

[data-testid="stMain"] [data-testid="stBaseButton-secondary"] {
  background: var(--card) !important;
  border-color: var(--line-strong) !important;
}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"] p { font-weight: 500; }

/* Headings and text inside the tabs */
.section-title { margin: 1.8rem 0 0.2rem; padding: 0; font-size: 1rem; font-weight: 600; line-height: 1.4; color: var(--ink); }
.section-title.first { margin-top: 0; }
.section-help { margin: 0 0 0.85rem; font-size: 0.88rem; line-height: 1.5; color: var(--muted); }
.section-title + :not(.section-help) { margin-top: 0.65rem; }
.empty-note { margin: 0; font-size: 0.9rem; color: var(--muted); }

/* Tables */
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; }
.data-table { width: 100%; border-collapse: collapse; border: none; margin: 0; font-size: 0.92rem; }
.data-table th,
.data-table td { border: none; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
.data-table th { padding: 0.6rem 1rem; background: var(--card-2); font-size: 0.82rem; font-weight: 600; color: var(--muted); white-space: nowrap; }
.data-table td { padding: 0.75rem 1rem; color: var(--ink); line-height: 1.5; }
.data-table tbody tr:last-child td { border-bottom: none; }
.data-table tbody tr:hover td { background: var(--card-2); }
.data-table .num { text-align: right; white-space: nowrap; font-variant-numeric: tabular-nums; }
.data-table td:nth-child(2), .data-table td:nth-child(3) { white-space: nowrap; }
.cell-main { display: block; font-weight: 600; }
.cell-note { display: block; margin-top: 0.15rem; font-size: 0.85rem; line-height: 1.45; color: var(--muted); overflow-wrap: anywhere; }
.cell-tip { display: block; margin-top: 0.35rem; font-size: 0.85rem; line-height: 1.45; color: var(--ink); }
.cell-tip b { font-weight: 600; }
.data-table .points-inline { display: none; }   /* shown instead of the Points column on phones */

.badge { display: inline-block; padding: 0.12rem 0.55rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600; line-height: 1.5; white-space: nowrap; }
.badge.found, .badge.pass { color: var(--good-text); background: var(--good-bg); }
.badge.missing, .badge.fail { color: var(--bad-text); background: var(--bad-bg); }
.badge.missing.soft, .badge.warn { color: var(--warn-text); background: var(--warn-bg); }
.badge.covered { color: var(--muted); background: var(--card-2); }

.chip-row { display: flex; flex-wrap: wrap; gap: 0.45rem; }
.chip { display: inline-block; padding: 0.22rem 0.7rem; border-radius: 999px; background: var(--accent-soft); font-size: 0.86rem; font-weight: 500; color: var(--accent); }

/* Lists: ticks for strengths, dashes for gaps, numbers for steps */
.item-list, .plan-list { list-style: none; margin: 0 !important; padding: 0 !important; }
.item-list li, .plan-list li {
  position: relative;
  margin: 0 !important;
  padding: 0.55rem 0 0.55rem 1.75rem !important;
  border-bottom: 1px solid var(--line);
  font-size: 0.93rem;
  line-height: 1.55;
  color: var(--ink);
}
.item-list li:last-child, .plan-list li:last-child { border-bottom: none; }
.item-list.good li::before {
  content: "";
  position: absolute;
  left: 0.35rem;
  top: 0.8rem;
  width: 0.35rem;
  height: 0.7rem;
  border: solid var(--good);
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}
.item-list.gap li::before {
  content: "";
  position: absolute;
  left: 0.2rem;
  top: 1.12rem;
  width: 0.65rem;
  height: 2px;
  background: var(--bad);
}
.item-list.steps, .plan-list { counter-reset: step; }
.item-list.steps li, .plan-list li { counter-increment: step; padding-left: 2.4rem !important; }
.item-list.steps li::before, .plan-list li::before {
  content: counter(step);
  position: absolute;
  left: 0;
  top: 0.55rem;
  width: 1.55rem;
  height: 1.55rem;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--accent);
  color: var(--on-accent);
  font-size: 0.8rem;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
.plan-list p { margin: 0.15rem 0 0; font-size: 0.92rem; line-height: 1.5; color: var(--ink); }
.plan-list p.why { color: var(--muted); }

/* Bullet rewrites */
.rewrites { border: 1px solid var(--line); border-radius: 10px; }
.rewrite { display: grid; grid-template-columns: 5.5rem minmax(0, 1fr); gap: 0.35rem 1rem; padding: 0.9rem 1rem; border-bottom: 1px solid var(--line); }
.rewrite:last-child { border-bottom: none; }
.rewrite p { margin: 0; line-height: 1.55; }
.rewrite-label { font-size: 0.8rem; font-weight: 600; color: var(--muted); padding-top: 0.12rem; }
.rewrite .before { color: var(--muted); text-decoration: line-through; text-decoration-color: var(--line-strong); }
.rewrite .after { color: var(--ink); font-weight: 500; }

/* The job ad with highlighted skills. Missing skills are also underlined,
   so the meaning doesn't rely on colour alone. */
.ad-legend { display: flex; flex-wrap: wrap; gap: 0.4rem 1.5rem; font-size: 0.86rem; color: var(--muted); margin: 0.6rem 0 1rem; }
.ad-legend span { display: inline-flex; align-items: center; gap: 0.45rem; }
.ad-text { max-width: 82ch; padding: 1.3rem 1.5rem; border: 1px solid var(--line); border-radius: 10px; background: var(--card-2); }
.ad-text p { margin: 0 0 0.45rem; font-size: 0.95rem; line-height: 1.7; color: var(--ink); }
.ad-text p.ad-title { font-size: 1.08rem; font-weight: 600; margin-bottom: 0.6rem; }
.ad-text p.ad-heading { font-weight: 600; margin-top: 1rem; }
.ad-text p.ad-bullet { position: relative; padding-left: 1.1rem; }
.ad-text p.ad-bullet::before { content: "•"; position: absolute; left: 0.15rem; color: var(--muted); }
.ad-text p.ad-cut { font-size: 0.88rem; font-style: italic; color: var(--muted); }
mark.hl { padding: 0.06em 0.25em; border-radius: 4px; background: none; color: inherit; font-weight: 600; white-space: nowrap; text-underline-offset: 3px; }
mark.hl.found { background: var(--good-bg); color: var(--good-text); }
mark.hl.missing { background: var(--bad-bg); color: var(--bad-text); text-decoration: underline solid 1.5px; }
mark.hl.missing.soft { background: var(--warn-bg); color: var(--warn-text); text-decoration: underline dotted 1.5px; }

/* ---------- Footer ---------- */

.site-footer { margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid var(--line); }
.site-footer p { margin: 0; max-width: 80ch; font-size: 0.84rem; line-height: 1.55; color: var(--muted); }

/* ---------- Smaller screens ---------- */

@media (max-width: 1100px) {
  .kpi-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .kpi.hero { grid-column: 1 / -1; }
  .panel-grid { grid-template-columns: minmax(0, 1fr); }
}

@media (max-width: 760px) {
  .block-container { padding: 1rem 1rem 2rem; }
  body:has([data-testid="stSidebar"][aria-expanded="false"]) .top-bar { padding-left: 2.5rem; }
  .top-bar h1 { font-size: 1.35rem; }
  .code-link-text { display: none; }
  .st-key-welcome { padding: 1.25rem; }
  .welcome-text .phone-only { display: block; }
  .feature-grid { grid-template-columns: minmax(0, 1fr); gap: 0.9rem; }
  .kpi-grid { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0.9rem; }
  .kpi-grid > .kpi:last-child { grid-column: 1 / -1; }
  .kpi { padding: 1rem; }
  .kpi.hero { gap: 0.9rem; }
  .donut { --size: 104px; }
  .donut-value { font-size: 1.7rem; }
  .kpi-value { font-size: 1.6rem; }
  .kpi-top { gap: 0.5rem; }
  .icon-chip { width: 2rem; height: 2rem; }
  .panel, .st-key-details_panel { padding: 1.1rem 1rem 1.2rem; }
  .two-lists { grid-template-columns: minmax(0, 1fr); gap: 1rem; }
  .area-row { grid-template-columns: 7.5rem minmax(0, 1fr) 3.2rem; gap: 0.6rem; }
  .ats-row { grid-template-columns: 7.5rem minmax(0, 1fr) 2.6rem; gap: 0.6rem; }
  .data-table { font-size: 0.88rem; }
  .data-table th, .data-table td { padding-left: 0.55rem; padding-right: 0.55rem; }
  .data-table th { white-space: normal; }
  .data-table .badge { font-size: 0.74rem; padding: 0.08rem 0.45rem; }
  .data-table .num { display: none; }
  .data-table .points-inline { display: block; white-space: nowrap; }
  .rewrite { grid-template-columns: minmax(0, 1fr); gap: 0.15rem; }
  .rewrite .before { margin-bottom: 0.5rem; }
  .ad-text { padding: 1rem; }
}


@media (prefers-reduced-motion: reduce) {
  * { scroll-behavior: auto !important; transition: none !important; }
}
</style>
"""


def load_theme():
    """Add the custom styles to the page."""
    st.html(CSS)
