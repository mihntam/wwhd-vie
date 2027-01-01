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
    def check(self, texts, characters="", pronouns="", glossary="", font=None):
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            rows = {"characters.csv": characters, "pronouns.csv": pronouns, "glossary.csv": glossary}
            for name, content in rows.items():
                (data / name).write_text(validate.HEADERS[name] + "\n" + content, encoding="utf-8")
            messages = [{"id": k, "text": v} for k, v in SOURCE.items()]
            for name, content in (("source", {"files": [{"messages": messages}]}), ("translation", texts)):
                (data / name).mkdir()
                content = content if isinstance(content, str) else json.dumps(content)
                (data / name / "message_msbt.json").write_text(content, encoding="utf-8")
            return validate.check(data, font)[1:]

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

    def test_glossary(self):
        self.assert_error("forbidden word 'gươm'", {"2": "Cầm kiếm, gươm."}, glossary="sword,,kiếm,gươm,approved,\n")
        warnings = self.check({"2": "Cầm nó."}, glossary="sword,,kiếm,,approved,\n")[1]
        self.assertTrue(any("'kiếm' is not used" in w for w in warnings))

    def test_warnings(self):
        warnings = self.check({"2": "ế\n\n\n\nb"}, font=set("b"))[1]
        self.assertTrue(any("more lines" in w for w in warnings))
        self.assertTrue(any(w.endswith("font: ế") for w in warnings))

    def test_font_characters(self):
        def cmap(first, last, method, data):
            return struct.pack(">4sI4HI", b"CMAP", 20 + len(data), first, last, method, 0, 0) + data
        font = b"FFNT\xfe\xff" + struct.pack(">H12x", 20)
        font += cmap(65, 66, 0, bytes(4)) + cmap(97, 98, 1, struct.pack(">2H", 5, 0xFFFF))
        font += cmap(0, 0xFFFF, 2, struct.pack(">5H2x", 2, 0x1EBF, 7, 0x1EC7, 0xFFFF))
        self.assertEqual(validate.font_characters(font), set("ABaế"))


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
