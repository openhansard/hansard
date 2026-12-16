import pytest

from utils.markdown_text import strip_markdown


@pytest.mark.parametrize(
    ("text", "expected_text"),
    [
        ("A*STAR funds research", "A*STAR funds research"),
        ("**A*STAR** funds research", "A*STAR funds research"),
        ("<mark>A*STAR</mark> funds", "<mark>A*STAR</mark> funds"),
        ("A*<mark>STAR</mark> funds", "A*<mark>STAR</mark> funds"),
        ("*<mark>Star</mark>* funds", "<mark>Star</mark> funds"),
        ("**The Minister**: yes", "The Minister: yes"),
        ("*The Minister* said so*", "The Minister said so"),
        ("* * *", ""),
        ("* first point", "first point"),
    ],
)
def test_only_an_asterisk_inside_a_word_is_kept(text: str, expected_text: str) -> None:
    assert strip_markdown(text) == expected_text
