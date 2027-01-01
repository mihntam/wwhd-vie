"""Tests for tools/build_test_mod.py and its texts, without game data."""

import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_font  # noqa: E402
import build_test_mod  # noqa: E402

TEXTS = json.loads((ROOT / "fonts/test-text.json").read_text(encoding="utf-8"))


class TestModTest(unittest.TestCase):
    def test_dialogue_shows_all_letters(self):
        self.assertLessEqual(set(build_font.vietnamese_letters()), set("".join(TEXTS["message_msbt"].values())))

    def test_large_font_shows_its_texts(self):
        shown = [text for archive, messages in TEXTS.items() for text in messages.values()
                 if build_test_mod.MAIN_FONTS.get(archive) == "CKingMainL"]
        self.assertEqual(sorted(shown), sorted(build_font.LARGE_SAMPLES))

    def test_problems_are_reported(self):
        fonts = {"CKingMsg": SimpleNamespace(characters={"a": 0})}
        sources = {"message_msbt": {"1": "<c:2:0:>", "2": "x"}}
        problems = build_test_mod.check_texts({"message_msbt": {"1": "a", "2": "b", "3": "a"}}, sources, fonts)
        self.assertEqual([p.split(":")[0] + p.split(":")[1] for p in problems],
                         ["message_msbt 1 tokens differ, missing ['<c", "message_msbt 2 letters missing from the font",
                          "message_msbt 3 no such message"])


if __name__ == "__main__":
    unittest.main()
