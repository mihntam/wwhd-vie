"""Tests for tools/validate.py and tools/build_mod.py with synthetic data."""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests")]
import build_mod  # noqa: E402
import extract  # noqa: E402
import validate  # noqa: E402
from test_extract import make_msbt, make_sarc, yaz0_literals  # noqa: E402

SOURCE = {"1": "Hi <c:0:3:0001>Link<c:0:3:ffff>", "2": "Take the sword.", "3": "<c:2:0:>!"}


class ValidateTest(unittest.TestCase):
    def check(self, texts, characters="1,Sign,-,s,high,\n2,Sign,-,s,high,\n", pronouns="", glossary="", fonts=None, layouts=None, archive="message_msbt"):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            rows = {"characters.csv": characters, "pronouns.csv": pronouns, "glossary.csv": glossary}
            for name, content in rows.items():
                (data / name).write_text(validate.HEADERS[name] + "\n" + content, encoding="utf-8")
            messages = [{"id": k, "text": v} for k, v in SOURCE.items()]
            for name, content in (("source", {"files": [{"messages": messages}]}), ("translation", texts)):
                (data / name).mkdir()
                content = content if isinstance(content, str) else json.dumps(content)
                (data / name / f"{archive}.json").write_text(content, encoding="utf-8")
            return validate.check(data, fonts, layouts)[1:]

    def assert_error(self, part, *args, **kwargs):
        errors = self.check(*args, **kwargs)[0]
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(part, errors[0])

    def test_good_translation(self):
        errors, warnings = self.check({"1": "Chào <c:0:3:0001>Link<c:0:3:ffff>"}, "1,A,Link,s,high,\n",
                                      "A,Link,ta,cháu,mày,all,approved,\n")
        self.assertEqual((errors, warnings), ([], []))

    def test_text_errors(self):
        self.assert_error("no such message", {"9": "x"})
        self.assert_error("tokens differ", {"1": "Chào <c:0:3:0001>Link"})
        self.assert_error("invalid token", {"1": "Chào <c:0:3:1>Link"})
        self.assert_error("not NFC", {"2": "Cầm kie\u0302\u0301m."})
        self.assert_error("UNCLEAR", {"2": "UNCLEAR"})
        self.assert_error("repeated ids: 2", '{"2": "a", "2": "b"}')

    def test_pronoun_errors(self):
        row = "2,A,Link,s,high,\n"
        self.assert_error("missing", {"2": "Cầm kiếm."}, row)
        self.assert_error("not approved", {"2": "Cầm kiếm."}, row, "A,Link,ta,cháu,,all,proposed,\n")
        self.assert_error("forbidden pronoun 'mày'", {"2": "Mày cầm kiếm."}, row, "A,Link,ta,cháu,tao; mày,all,approved,\n")
        self.assert_error("UNCLEAR", {"2": "Cầm kiếm."}, "2,A,UNCLEAR,s,low,\n")

    def test_listener_nobody(self):
        row = "2,Sign,-,s,high,\n"
        self.assertEqual(self.check({"2": "Cầm kiếm."}, row), ([], []))
        self.assert_error("tokens differ", {"1": "Chào Link"}, "1,Sign,-,s,high,\n")
        self.assert_error("forbidden word 'gươm'", {"2": "Cầm kiếm, gươm."}, row, glossary="sword,,kiếm,gươm,approved,\n")

    def test_unknown_speaker_or_listener(self):
        for speaker, listener in (("UNCLEAR", "-"), ("", "-"), ("?", "-"), ("unknown", "-"), (" ", "-"), ("A", ""), ("A", "UNCLEAR")):
            self.assert_error("UNCLEAR or unknown", {"2": "Cầm kiếm."}, f"2,{speaker},{listener},s,low,\n")
        self.assert_error("1 messages have no row", {"2": "Cầm kiếm."}, "")

    def test_menu_font_letters(self):
        fonts = {"CKingMsg": set("aế"), "CKingMainL": set("a")}

        def warnings(panes, archive="Pause_00_msbt"):
            return self.check({"2": "aế"}, fonts=fonts, layouts={"Pause_00_msbt": panes}, archive=archive)[1]
        unknown = "font unknown or not in the pack, letters of 1 messages not fully checked"
        missing = ["Pause_00_msbt: letters missing from the font CKingMainL: ế"]
        self.assertEqual(warnings({"2": "CKingMainL", "3": "CKingMsg"}), missing)
        self.assertEqual(warnings({"2": "CKingMsg", "3": "CKingMainL"}), [])
        # No pane fits the id: every font of the layout counts.
        self.assertEqual(warnings({"3": "CKingMsg", "4": "CKingMainL"}), missing)
        self.assertEqual(warnings({}, "Title_00_msbt"),
                         ["Title_00_msbt: " + unknown])
        self.assertEqual(warnings({"2": "CafeStd"}), ["Pause_00_msbt: " + unknown])
        self.assertEqual(warnings({"3": "CafeStd", "4": "CKingMsg"}), ["Pause_00_msbt: " + unknown])

    def test_message_fonts(self):
        panes = {"T_Msg_00": "A", "T_Msg_00_01": "B"}
        self.assertEqual(validate.message_fonts("T_Msg_00_SAVE", panes), {"A"})
        self.assertEqual(validate.message_fonts("T_Msg_00_01", panes), {"B"})
        self.assertEqual(validate.message_fonts("T_Msg_001", panes), {"A", "B"})

    def test_glossary(self):
        self.assert_error("forbidden word 'gươm'", {"2": "Cầm kiếm, gươm."}, glossary="sword,,kiếm,gươm,approved,\n")
        warnings = self.check({"2": "Cầm nó."}, glossary="sword,,kiếm,,approved,\n")[1]
        self.assertTrue(any("'kiếm' is not used" in w for w in warnings))

    def test_glossary_terms(self):
        rows = [{"source": term} for term in ("", "Rose", "Rupee", "swordsman", "Fairy", "Great Fairy", "goddess", "Mr. Fairy")]
        for source, terms in (("the rose grows, Rosette", []), ("Ask Rose!", ["Rose"]), ("20 Rupees", ["Rupee"]),
                              ("Swordsmen! The goddesses", ["swordsman", "goddess"]), ("Great\nFairies", ["Great Fairy"]),
                              ("Mr. Fairy", ["Mr. Fairy"]), ("A Fairy, Mr. Fairy", ["Fairy", "Mr. Fairy"])):
            self.assertEqual([row["source"] for row in validate.used_terms(source, rows)], terms, source)

    def test_warnings(self):
        warnings = self.check({"2": "ế\n\n\n\nb"}, fonts={"CKingMsg": set("b")})[1]
        self.assertTrue(any("more lines" in w for w in warnings))
        self.assertTrue(any(w.endswith("font CKingMsg: ế") for w in warnings))


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.pack = make_sarc([
            ("a_font.szs", b"old font"),
            ("message_msbt.szs", yaz0_literals(make_sarc([("message.msbt", make_msbt())]))),
            ("z.szs", b"untouched"),
        ])

    def test_no_change_gives_the_same_pack(self):
        self.assertEqual(build_mod.build_pack(self.pack, {}, {}), self.pack)
        same = {"message_msbt": {"B": ""}}
        self.assertEqual(build_mod.build_pack(self.pack, same, {}), self.pack)

    def test_translation_and_font(self):
        text = "Tiếng Việt <u:e001>" * 9
        built = build_mod.build_pack(self.pack, {"message_msbt": {"B": text}}, {"a_font.szs": b"a longer new font"})
        files = extract.sarc_files(built)
        self.assertEqual((files["a_font.szs"], files["z.szs"]), (b"a longer new font", b"untouched"))
        before, after = (extract.parse_msbt(extract.msbt_files(f["message_msbt.szs"])["message.msbt"])["messages"]
                         for f in (extract.sarc_files(self.pack), files))
        before[1]["text"] = text
        self.assertEqual(after, before)
        self.assertEqual(struct.unpack_from(">I", built, 8)[0], len(built))

    def test_unknown_font_is_refused(self):
        with self.assertRaises(extract.FormatError):
            build_mod.build_pack(self.pack, {}, {"other.szs": b""})


if __name__ == "__main__":
    unittest.main()
