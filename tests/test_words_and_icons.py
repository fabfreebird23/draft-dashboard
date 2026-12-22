"""The house style, held in place: three typefaces, one icon set, words that agree."""
import re
from pathlib import Path

from draftkit import theme
from draftkit.names import league_name, plural
from draftkit.ui import components as C, icons as I

UI = Path(__file__).resolve().parent.parent / "draftkit"


def test_three_typefaces():
    css = theme.CSS + theme.DARK
    assert "Playfair" not in css and "Roboto Mono" not in css
    assert set(re.findall(r"family=([A-Za-z+]+)", css)) == {"Inter", "Oswald", "Anton"}


def test_the_stylesheet_is_balanced():
    for css in (theme.CSS, theme.DARK):
        body = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        depth = 0
        for ch in body:
            depth += (ch == "{") - (ch == "}")
            assert depth >= 0
        assert depth == 0
        # "\\00a0" in a plain Python string is a NUL and two letters, on the page
        assert not re.search(r"[\x00-\x08\x0b-\x1f]", css)


def test_every_icon_named_in_the_pages_exists():
    src = "".join(p.read_text() for p in (UI / "ui").glob("*.py"))
    named = set(re.findall(r'\bicon\("([a-z-]+)"', src)) | set(re.findall(r'"icon": "([^"]+)"', src))
    named |= set(re.findall(r'action_html\(\s*"[a-z]*",\s*"([^"]+)"', src)) | set(re.findall(r'_alert\("[a-z]+", "([^"]+)"', src))
    assert named and named <= set(I.PATHS), named - set(I.PATHS)


def test_an_icon_is_hidden_unless_it_carries_the_meaning():
    assert 'aria-hidden="true"' in I.icon("check")
    assert 'aria-label="playoff week"' in I.icon("star", label="playoff week")
    assert "up" in I.delta(3) and "down" in I.delta(-3) and I.delta(-3).endswith("3</span>")


def test_counts_agree_with_their_words():
    assert plural(1, "week") == "1 week" and plural(3, "week") == "3 weeks" and plural(0, "re-seat") == "0 re-seats"


def test_the_half_is_one_character():
    assert league_name("7 1/2 Men") == "7½ Men" and league_name("The Kreeper League") == "The Kreeper League"


def test_a_short_cover_keeps_its_number_and_sentence():
    h = C.hero_html("Across 4 leagues", "15", "things need you", short=True)
    assert "bh red short" in h and ">15<" in h and "things need you" in h
