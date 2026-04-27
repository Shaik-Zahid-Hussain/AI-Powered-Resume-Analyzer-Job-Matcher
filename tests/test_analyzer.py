from analyzer import analyze_match, extract_keywords, normalize_text


def test_normalize_text_compacts_whitespace_and_lowercases():
    assert normalize_text(" Python   Developer ") == "python developer"


def test_extract_keywords_prefers_known_skill_phrases():
    keywords = extract_keywords("Need machine learning, Python, and data analysis skills.")
    assert "machine learning" in keywords
    assert "python" in keywords


def test_analyze_match_reports_missing_skills():
    resume = "Python developer with Flask and SQL project experience."
    job = "We need Python, Flask, SQL, Docker, and AWS experience."

    result = analyze_match(resume, job)

    assert result["score"] > 40
    assert "python" in result["matched_skills"]
    assert "docker" in result["missing_skills"]
    assert result["suggestions"]
