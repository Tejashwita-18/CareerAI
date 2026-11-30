"""
Brand bar (with the light/dark switch) and hero section.
"""

import streamlit as st

from src.ui.components import GITHUB_ICON, LOGO_IMG

GITHUB_URL = "https://github.com/Tejashwita-18/CareerAI"

# Streamlit has no Python setting for switching a visitor's theme, so the
# Light/Dark buttons use Streamlit's own theme menu behind the scenes:
# open the menu (kept invisible), pick Light or Dark, then close it.
# Streamlit remembers the choice in the browser for the next visit.
THEME_SWITCH_SCRIPT = """
<script>
(function () {
  if (window.careeraiThemeSwitch) { window.careeraiThemeSwitch.refresh(); return; }

  function currentMode() {
    var probe = document.querySelector(".mode-probe");
    if (!probe) { return "Light"; }
    return getComputedStyle(probe).color === "rgb(2, 2, 2)" ? "Dark" : "Light";
  }

  function refresh() {
    var mode = currentMode();
    document.querySelectorAll("[data-theme-choice]").forEach(function (button) {
      button.setAttribute("aria-pressed", button.getAttribute("data-theme-choice") === mode ? "true" : "false");
    });
  }

  function closeMenu() {
    var target = document.activeElement || document.body;
    target.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", code: "Escape", bubbles: true }));
  }

  function setMode(mode, button) {
    var menuButton = document.querySelector('[data-testid="stMainMenuButton"]');
    if (!menuButton) { return; }

    document.body.classList.add("careerai-quiet-menu");
    menuButton.click();

    var tries = 0;
    (function pick() {
      var item = document.querySelector('[data-testid="stMainMenuItem-theme-' + mode + '"]');
      if (item) {
        item.click();
        setTimeout(function () {
          closeMenu();
          document.body.classList.remove("careerai-quiet-menu");
          refresh();
          // Streamlit moves focus back to its (hidden) menu button after it
          // closes, so return focus to the switch a moment later.
          if (button) { setTimeout(function () { button.focus(); }, 150); }
        }, 60);
        return;
      }
      tries += 1;
      if (tries < 40) { setTimeout(pick, 25); }
      else { closeMenu(); document.body.classList.remove("careerai-quiet-menu"); }
    })();
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-theme-choice]");
    if (button) { setMode(button.getAttribute("data-theme-choice"), button); }
  });

  window.careeraiThemeSwitch = { refresh: refresh };
  refresh();
})();
</script>
"""


def render_header():
    st.html(
        f"""
<div class="brand-bar">
  <div class="brand">{LOGO_IMG}<span>CareerAI</span></div>
  <div class="brand-actions">
    <div class="theme-switch" role="group" aria-label="Colour theme">
      <i class="mode-probe" aria-hidden="true"></i>
      <button type="button" class="mode-button light" data-theme-choice="Light" aria-pressed="false">
        <span class="ms-icon" aria-hidden="true">light_mode</span><span>Light</span>
      </button>
      <button type="button" class="mode-button dark" data-theme-choice="Dark" aria-pressed="false">
        <span class="ms-icon" aria-hidden="true">dark_mode</span><span>Dark</span>
      </button>
    </div>
    <a class="brand-link" href="{GITHUB_URL}" target="_blank" rel="noopener" aria-label="View the code on GitHub">{GITHUB_ICON}<span class="brand-link-text">View the code</span></a>
  </div>
</div>

<section class="hero">
  <div>
    <h1>How well does your resume fit this job?</h1>
    <p class="lede">
      Add your resume and the job ad. CareerAI finds the skills the job asks for,
      checks which ones your resume shows, flags what applicant tracking systems
      might miss, and suggests what to change before you apply.
    </p>
  </div>

  <figure class="marked-ad" aria-label="Example of a job ad marked up by CareerAI">
    <div class="ad-head">
      <p class="ad-title">Graduate Data Analyst</p>
      <span class="badge neutral">Example</span>
    </div>
    <p class="ad-text">
      You'll write <span class="hl found">SQL</span> and <span class="hl found">Python</span>
      to answer business questions, and build dashboards in
      <span class="hl missing">Power BI</span> for store managers. Experience with
      <span class="hl missing">AWS</span> is a plus, and clear
      <span class="hl found">communication</span> is a must.
    </p>
    <figcaption class="ad-legend">
      <span><i class="swatch found"></i>On the resume</span>
      <span><i class="swatch missing"></i>Missing from the resume</span>
    </figcaption>
  </figure>
</section>
{THEME_SWITCH_SCRIPT}
""",
        unsafe_allow_javascript=True,
    )
