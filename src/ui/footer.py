"""
Page footer.
"""

from src.ui.components import show
from src.ui.header import GITHUB_URL

LINKEDIN_URL = "https://www.linkedin.com/in/tejashwita-priya-4302311b9/"


def render_footer():
    show(f"""
<footer class="site-footer">
  <p>
    Your files are read in memory and never saved. When AI feedback is on, the text of your
    resume and the job ad is sent to Google Gemini to write the feedback.
  </p>
  <p>
    Built by Tejashwita Priya. The code is on
    <a href="{GITHUB_URL}" target="_blank" rel="noopener">GitHub</a>, and you can find me on
    <a href="{LINKEDIN_URL}" target="_blank" rel="noopener">LinkedIn</a>.
  </p>
</footer>
""")
