"""Tests for tools/linewrap.py and the wrapping on export, with synthetic data."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import linewrap  # noqa: E402

# Every character is 10 wide.
WIDTHS = dict.fromkeys(map(chr, range(32, 0x2000)), 10)
NAME, VALUE, ICON = "<c:2:0:>", "<c:2:1:>", "<c:3:0:>"
RED, PLAIN = "<c:0:3:0001>", "<c:0:3:ffff>"
DOUBLE, NORMAL = "<c:0:2:00c8>", "<c:0:2:0064>"


def width(line):
    return linewrap.measure(line, WIDTHS)[0]


class MeasureTest(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(width(f"ab{RED}c{PLAIN}"), 30)
        self.assertEqual(width(NAME), linewrap.NAME_WIDTH)
        self.assertEqual(width(VALUE), linewrap.NUMBER_WIDTH)
        self.assertEqual(width("<c:2:4:>"), linewrap.VALUE_WIDTH)
        self.assertEqual(width("<c:2:5:>"), linewrap.NUMBER_WIDTH + linewrap.UNITS["Rupee"])
        self.assertEqual(width("<c:2:34:>"), linewrap.SELECTOR_WIDTH)

    def test_wider_translated_units_need_more_room(self):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            (data / "translation").mkdir()
            texts = {"Unit_Rupee_01": "a" * 20, "Unit_Blow_00": "a", "Unit_Crest_01": "a" * 30, "Unit_Seed_02": "a" * 40}
            (data / "translation/unitString_msbt.json").write_text(json.dumps(texts))
            widths = linewrap.with_units(WIDTHS, data)
        for kind, unit in (("5", 200), ("8", linewrap.UNITS["Blow"]), ("27", 300)):
            self.assertEqual(linewrap.measure(f"<c:2:{kind}:>", widths)[0], linewrap.NUMBER_WIDTH + unit, kind)
        self.assertEqual(linewrap.measure("<c:2:36:>", widths)[0], 400)
        self.assertEqual(width(f"{ICON}<u:0061>"), linewrap.ICON_WIDTH + 10)

    def test_text_size(self):
        self.assertEqual(linewrap.measure(f"a{DOUBLE}bc", WIDTHS), (50, 200))
        self.assertEqual(linewrap.measure(f"ab{NORMAL}c", WIDTHS, 200), (50, 100))


class WrapTest(unittest.TestCase):
    def wrap(self, line, limit=70):
        return linewrap.wrap(line, WIDTHS, limit)[0]

    def test_breaks_at_spaces(self):
        self.assertEqual(self.wrap("aaa bbb ccc"), ["aaa bbb", "ccc"])
        self.assertEqual(self.wrap("aaaaaaaaa b"), ["aaaaaaaaa", "b"])
        self.assertEqual(self.wrap("aaa  bbb  ccc", 80), ["aaa  bbb", "ccc"])
        self.assertEqual(self.wrap("aaa bbb "), ["aaa bbb"])

    def test_compounds_stay_on_one_line(self):
        self.assertEqual(self.wrap("aa kiếm thuật", 90), ["aa", "kiếm thuật"])
        self.assertEqual(self.wrap("aa Kiếm thuật.", 100), ["aa", "Kiếm thuật."])
        self.assertEqual(self.wrap("aa kiếm thuậtx", 90), ["aa kiếm", "thuậtx"])

    def test_tokens_stay_in_place(self):
        self.assertEqual(self.wrap(f"aaa {RED}bbbb{PLAIN} c"), ["aaa", f"{RED}bbbb{PLAIN} c"])
        # Tokens alone never start a line, and never stand on a line before a long word.
        self.assertEqual(self.wrap(f"aaaaaaa {PLAIN}"), [f"aaaaaaa {PLAIN}"])
        self.assertEqual(self.wrap(f"{RED} aaaaaaaaa"), [f"{RED} aaaaaaaaa"])

    def test_reserved_room(self):
        self.assertEqual(self.wrap(f"aa {NAME}", linewrap.NAME_WIDTH + 30), [f"aa {NAME}"])
        self.assertEqual(self.wrap(f"aaa {NAME}", linewrap.NAME_WIDTH + 30), ["aaa", NAME])

    def test_text_size_carries_over(self):
        self.assertEqual(linewrap.wrap(f"{DOUBLE}aa bb cc", WIDTHS, 100), ([f"{DOUBLE}aa bb", "cc"], 200))
        self.assertEqual(linewrap.wrap("aa bb", WIDTHS, 60, 200), (["aa", "bb"], 200))


class LayOutTest(unittest.TestCase):
    def lay_out(self, text, limit=50):
        return batches.lay_out(text, WIDTHS, limit)

    def test_paragraphs_start_new_boxes(self):
        self.assertEqual(self.lay_out("aa bb cc\n\ndd"), "aa bb\ncc\n\n\ndd")
        # A paragraph of 5 lines takes 2 boxes; the next one starts in a third.
        self.assertEqual(self.lay_out("a b c d e\n\nf", 10).split("\n").index("f"), 8)

    def test_kept_breaks(self):
        self.assertEqual(self.lay_out("aa bb cc\ndd"), "aa bb\ncc\ndd")

    def test_choices_are_not_wrapped_and_stay_in_one_box(self):
        choices = "<c:1:7:>yes yes yes\nno no no"
        self.assertEqual(self.lay_out(f"aa bb\n{choices}"), f"aa bb\n{choices}")
        self.assertEqual(self.lay_out(choices), choices)
        # 3 lines of question: the last 2 move to the box of the choices.
        self.assertEqual(self.lay_out(f"aaaaa bbbbb ccccc\n{choices}"), f"aaaaa\n\n\n\nbbbbb\nccccc\n{choices}")
        four = "<c:1:7:>a\nb\nc\nd"
        self.assertEqual(self.lay_out(f"q\n{four}"), f"q\n\n\n\n{four}")


    def test_kept_empty_lines(self):
        self.assertEqual(self.lay_out("aa\n~\nbb"), "aa\n\nbb")
        self.assertEqual(self.lay_out("~\naa"), "\naa")
        # Wrapped to the top of a box, the empty line is dropped, unless it holds a token.
        self.assertEqual(self.lay_out("a b c d\n~\ne", 10), "a\nb\nc\nd\ne")
        self.assertEqual(self.lay_out("a b c d\n~<c:1:2:005a>\ne", 10), "a\nb\nc\nd\n<c:1:2:005a>\ne")

    def test_choices_of_the_original_over_a_box_end_are_not_moved(self):
        source = "a\nb\nc\n<c:1:7:>Yes\nNo"
        self.assertTrue(batches.choices_cross(source))
        entry = {"id": "m:1", "flow": True, "style": 298, "en": batches.flow(source), "source": source}
        self.assertEqual(batches.check_line(entry, {"vi": entry["en"]}, WIDTHS)[0], "a b c\n<c:1:7:>Yes\nNo")


class CheckTest(unittest.TestCase):
    def test_widths(self):
        warnings = []
        limit = linewrap.LIMITS[298]
        linewrap.check_widths(f"{'a' * (limit // 10)}\n{'a' * (limit // 10 + 1)}", 298, WIDTHS, "m:1", warnings)
        linewrap.check_widths("a" * 999, 122, WIDTHS, "m:2", warnings)
        self.assertEqual(warnings, [f"m:1: line 2 is too wide ({limit // 10 * 10 + 10} of {limit})"])

    def test_choice_lines_are_narrower(self):
        warnings = []
        long = "a" * (linewrap.CHOICE_LIMIT // 10 + 1)
        linewrap.check_widths(f"{long}\n<c:1:7:>yes\n{long}", 298, WIDTHS, "m:1", warnings)
        self.assertEqual([w.split(" is")[0] for w in warnings], ["m:1: line 3"])

    def test_export_checks_widths_and_keeps_the_last_break(self):
        entry = {"id": "m:1", "flow": True, "style": 298, "en": "a", "source": "a\n"}
        self.assertEqual(batches.check_line(entry, {"vi": "b"}, WIDTHS)[0], "b\n")
        _, _, warnings = batches.check_line(entry, {"vi": "a" * 99}, WIDTHS)
        self.assertTrue(any("too wide" in w for w in warnings), warnings)

    def test_value_with_unit_is_wrapped(self):
        line = f"{'a' * 60} <c:2:5:>"
        self.assertEqual(linewrap.wrap(line, WIDTHS, 800)[0], ["a" * 60, "<c:2:5:>"])

    def test_extra_box(self):
        entry = {"id": "m:1", "flow": True, "style": 298, "en": "a", "source": "a"}
        _, errors, warnings = batches.check_line(entry, {"vi": " ".join(["aaaaaaaaaa"] * 40)}, WIDTHS)
        self.assertEqual(errors, [])
        self.assertTrue(any(w.startswith("m:1: more lines") for w in warnings), warnings)


if __name__ == "__main__":
    unittest.main()
