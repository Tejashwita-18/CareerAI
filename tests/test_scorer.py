from src.analysis.scorer import calculate_match_score, match_skills, round_half_up


def test_round_half_up():
    assert round_half_up(62.5) == 63    # Python's round() would give 62
    assert round_half_up(62.49) == 62
    assert round_half_up(0) == 0


def test_score_formula():
    # (2 + 0.5 x 1) / (4 + 0.5 x 2) = 2.5 / 5 = 50%
    assert calculate_match_score(2, 4, 1, 2) == 50
    # 7.5 / 12 = 62.5% -> 63%
    assert calculate_match_score(7, 10, 1, 4) == 63
    assert calculate_match_score(3, 3, 0, 0) == 100
    assert calculate_match_score(0, 0, 0, 0) == 0


def test_required_and_preferred_matching():
    jd = "Requirements:\n- Python\n- SQL\n- Power BI\nNice to have:\n- AWS\n- Airflow"
    match = match_skills("Skills: Python, Power BI, AWS, Docker", jd)
    assert match.required_matched == ["Python", "Power BI"]
    assert match.required_missing == ["SQL"]
    assert match.preferred_matched == ["AWS"]
    assert match.preferred_missing == ["Airflow"]
    assert match.extra_skills == ["Docker"]
    # (2 + 0.5) / (3 + 1) = 62.5% -> 63%
    assert match.score == 63


def test_skill_in_both_sections_counts_as_required():
    match = match_skills("Python", "Requirements: Python, SQL\nNice to have: SQL, Kafka")
    assert "SQL" in match.required_missing
    assert "SQL" not in match.preferred_missing


def test_implied_skills():
    match = match_skills("Queried MySQL databases and built Tableau dashboards", "Requirements: SQL, data visualisation")
    assert match.required_matched == ["SQL", "Data Visualisation"]
    assert match.implied_by == {"SQL": "MySQL", "Data Visualisation": "Tableau"}
    assert match.score == 100


def test_either_or_skills():
    match = match_skills("Python, Tableau, SQL", "Requirements:\n- Power BI or Tableau\n- SQL")
    assert "Power BI" not in match.required_missing
    assert match.covered_by == {"Power BI": "Tableau"}
    assert match.score == 100


def test_either_or_skill_still_needed_if_mentioned_alone():
    jd = "Requirements:\n- Power BI or Tableau\nResponsibilities:\n- Build dashboards in Power BI"
    match = match_skills("Tableau", jd)
    assert "Power BI" in match.required_missing
    assert match.covered_by == {}


def test_job_without_known_skills():
    match = match_skills("Python", "We need a friendly barista who loves coffee and people.")
    assert match.job_skill_count == 0
    assert match.score == 0
