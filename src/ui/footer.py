"""
Page footer.
"""

from src.ui.components import show


def render_footer():
    show("""
<footer class="site-footer">
  <p>
    Your files are read in memory and never saved. When AI feedback is on, the text of your
    resume and the job ad is sent to Google Gemini to write the feedback.
  </p>
</footer>
""")
