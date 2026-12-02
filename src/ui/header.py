"""
The top bar of the main area: page title, Light/Dark switch and code link.
"""

import streamlit as st

from src.ui.components import GITHUB_ICON, esc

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


def render_header(labels=None):
    """
    The top bar of the main area. labels is (resume_label, job_label)
    once there are results, otherwise None.
    """
    if labels:
        resume_label, job_label = labels
        subtitle = f"<b>{esc(resume_label)}</b> compared with <b>{esc(job_label)}</b>"
    else:
        subtitle = "See how well your resume fits a job, and what to change before you apply."

    st.html(
        f"""
<header class="top-bar">
  <div class="top-bar-text">
    <h1>Resume match</h1>
    <p>{subtitle}</p>
  </div>
  <div class="top-bar-actions">
    <div class="theme-switch" role="group" aria-label="Colour theme">
      <i class="mode-probe" aria-hidden="true"></i>
      <button type="button" class="mode-button light" data-theme-choice="Light" aria-pressed="false">Light</button>
      <button type="button" class="mode-button dark" data-theme-choice="Dark" aria-pressed="false">Dark</button>
    </div>
    <a class="code-link" href="{GITHUB_URL}" target="_blank" rel="noopener" aria-label="View the code on GitHub">{GITHUB_ICON}<span class="code-link-text">Code</span></a>
  </div>
</header>
{THEME_SWITCH_SCRIPT}
""",
        unsafe_allow_javascript=True,
    )
