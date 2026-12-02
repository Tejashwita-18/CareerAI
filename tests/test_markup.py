from src.analysis.scorer import match_skills
from src.ui.markup import mark_up_job_ad

JOB = "Graduate role\nRequirements:\n• SQL and Power BI\nNice to have:\n• AWS\nWhat we offer\n• Free Excel training"


def test_skills_are_highlighted_by_status():
    match = match_skills("Skills: SQL, Excel", JOB)
    html = mark_up_job_ad(JOB, match)
    assert '<mark class="hl found" title="SQL">SQL</mark>' in html
    assert '<mark class="hl missing" title="Power BI">Power BI</mark>' in html
    assert '<mark class="hl missing soft" title="AWS">AWS</mark>' in html


def test_skills_outside_the_requirements_are_not_highlighted():
    # Excel is only under "What we offer", so it isn't a requirement.
    match = match_skills("Skills: SQL, Excel", JOB)
    assert "Free Excel training" in mark_up_job_ad(JOB, match)


def test_bullets_and_lines():
    match = match_skills("SQL", JOB)
    html = mark_up_job_ad(JOB, match)
    assert "<p class=\"ad-title\">Graduate role</p>" in html
    assert '<p class="ad-heading">Requirements:</p>' in html
    assert '<p class="ad-heading">What we offer</p>' in html
    assert html.count('class="ad-bullet"') == 3


def test_text_from_the_ad_is_escaped():
    job = "We need SQL <script>alert(1)</script> & Python"
    match = match_skills("SQL", job)
    html = mark_up_job_ad(job, match)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "&amp;" in html


def test_very_long_ads_are_cut():
    job = "\n".join(["We need strong SQL skills for reporting work every single day."] * 200)
    html = mark_up_job_ad(job, match_skills("SQL", job))
    assert "isn't shown here" in html
