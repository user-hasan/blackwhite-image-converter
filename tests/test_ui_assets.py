from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display


ROOT = Path(__file__).parents[1]
FONT = ROOT / "assets" / "fonts" / "NotoSansArabic.ttf"


def shape_arabic(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))


def test_arabic_font_is_bundled():
    assert FONT.exists()
    assert FONT.stat().st_size > 100_000


def test_arabic_text_is_shaped_for_kivy():
    shaped = shape_arabic("اختيار صورة من الهاتف")
    assert shaped
    assert shaped != "اختيار صورة من الهاتف"
