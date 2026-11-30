from src.utils.text_cleaner import clean_text, count_words, shorten


def test_ligatures_and_quotes_are_normalised():
    assert clean_text("proﬁcient “data” – team") == 'proficient "data" - team'


def test_spaces_and_blank_lines_are_collapsed():
    assert clean_text("a   b\r\n\r\n\r\n\r\nc\t d") == "a b\n\nc d"


def test_word_bullets_become_plain_bullets():
    assert clean_text(" Python") == "• Python"


def test_empty_text():
    assert clean_text("") == ""
    assert clean_text(None) == ""


def test_count_words():
    assert count_words("one two  three\nfour") == 4


def test_shorten_keeps_whole_words():
    text = "word " * 100
    short = shorten(text, 52)
    assert short.endswith(" …")
    assert len(short) <= 54
    assert "wor …" not in short
    assert shorten("short", 100) == "short"
