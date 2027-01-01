"""Tests for tools/batches.py with synthetic data."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import validate  # noqa: E402

CHOICES = "Do you\nagree?\n<c:1:7:>Yes\nNo"
# Every character of the synthetic font is 10 wide.
WIDTHS = dict.fromkeys(map(chr, range(32, 0x2000)), 10)


class FlowTest(unittest.TestCase):
    def test_soft_breaks_are_joined_and_boxes_marked(self):
        self.assertEqual(batches.flow("One\ntwo.\n\n\nThree\nfour."), "One two.\n\nThree four.")
        # A full box: a sentence that ends there starts a new box, a sentence that goes on does not.
        self.assertEqual(batches.flow("a\nb\nc\nd.\ne"), "a b c d.\n\ne")
        self.assertEqual(batches.flow("a\nb\nc\nd\ne"), "a b c d e")

    def test_choices_keep_their_lines(self):
        self.assertEqual(batches.flow(CHOICES), "Do you agree?\n<c:1:7:>Yes\nNo")
        self.assertEqual(batches.flow("a\nb.\n\n\n<c:1:7:>Yes\nNo"), "a b.\n\n<c:1:7:>Yes\nNo")

    def test_blank_lines_inside_a_box_are_kept(self):
        self.assertEqual(batches.flow("a\nb\n\nc"), "a b\n~\nc")
        self.assertEqual(batches.flow("\na\nb"), "~\na b")
        self.assertEqual(batches.flow("a\n\n\n<c:1:7:>Yes\nNo"), "a\n~\n~\n<c:1:7:>Yes\nNo")
        # A run of blank lines that goes over a box boundary starts a new box, and the rest of it stays.
        self.assertEqual(batches.flow("a\n\n\n\n\n\nb"), "a\n\n~\n~\nb")
        self.assertEqual(batches.flow("a\n\n\n\n<c:1:2:005a>\nb"), "a\n\n~<c:1:2:005a>\nb")

    def test_line_breaks_at_the_end_are_dropped(self):
        self.assertEqual(batches.flow("a\nb\n\n"), "a b")
        self.assertIsNone(batches.flow("\n"))

    def test_values_on_a_line_of_their_own_stay_there(self):
        self.assertEqual(batches.flow("How many?\n<c:2:34:>\nThen\npress."), "How many?\n<c:2:34:>\nThen press.")

    def test_tokens_on_blank_lines_survive(self):
        self.assertEqual(batches.flow("a\n<c:0:3:ffff>\n\n\nb"), "a<c:0:3:ffff>\n\nb")

    def test_labels_and_prices_keep_their_lines(self):
        self.assertEqual(batches.flow("Aryll\nBirthplace: Outset\n\n\nShe is\nkind.", labels=True),
                         "Aryll\nBirthplace: Outset\n\nShe is kind.")
        self.assertEqual(batches.flow("a\nb: 1\nc: 2\nd: 3\nShe is\nkind.", labels=True), "a\nb: 1\nc: 2\nd: 3\n\nShe is kind.")
        self.assertEqual(batches.flow("Bag  20 Rupees\nIt holds\nbait."), "Bag  20 Rupees\nIt holds bait.")

    def test_lay_out(self):
        self.assertEqual(batches.lay_out("a\n\nb\n<c:1:7:>Yes\nNo", WIDTHS, 862), "a\n\n\n\nb\n<c:1:7:>Yes\nNo")


class GroupTest(unittest.TestCase):
    def sizes(self, *scenes):
        return [[len(scene) for scene in batch] for batch in batches.group([[0] * size for size in scenes])]

    def test_sizes(self):
        self.assertEqual(self.sizes(10, 10, 25, 50, 20), [[10, 10], [25], [50], [20]])
        # Filling the first batch up would leave a tiny one.
        self.assertEqual(self.sizes(15, 15, 10, 10), [[15, 15], [10, 10]])
        self.assertEqual(self.sizes(41, 5), [[41], [5]])

    def test_order(self):
        rows = [{"id": f"m:{i}", "message_id": i, "scene": "s", "notes": notes}
                for i, notes in (("1", ""), ("2", ""), ("3", "aside; after:1"), ("4", "after:start"))]
        self.assertEqual([row["message_id"] for row in batches.reading_order(rows)], ["4", "1", "3", "2"])
        rows[0]["notes"] = "after:3"
        with self.assertRaises(ValueError):
            batches.reading_order(rows)
        rows[0]["notes"] = "after:9"
        with self.assertRaises(ValueError):
            batches.reading_order(rows)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data, self.work = Path(folder.name) / "data", Path(folder.name) / "work"
        for name in ("source", "translation"):
            (self.data / name).mkdir(parents=True)
        # Two scenes of 25, one sign, one unclear line, one empty message.
        texts = {f"{i:05}": f"Line {i}\n<c:0:3:0001>sword<c:0:3:ffff>." for i in range(50)}
        texts |= {"00050": "Sign\ntext", "00051": "Who?", "00052": ""}
        self.source("message_msbt", texts, {"00050": 299})
        self.source("Menu_00_msbt", {"T_A": "Do you\nquit?"})
        rows = [f"{i:05},{'Orca' if i < 25 else 'Aryll'},Link,{'00000' if i < 25 else '00025'}-outset-x,high," for i in range(50)]
        rows += ["00050,Sign,-,00050-menu-sign,high,", "00051,UNCLEAR,Link,00051-outset-y,low,reason:two people near",
                 "00052,Sign,-,-,high,empty"]
        self.table("characters.csv", rows)
        self.table("pronouns.csv", ["Orca,Link,ta,con,,all,approved,", "Grandma,Link,bà,cháu,,all,approved,"])
        self.table("glossary.csv", ["sword,,kiếm,,approved,", "shield,,khiên,,approved,", "line,,dòng,,proposed,"])

    def source(self, archive, texts, styles=()):
        messages = [{"id": i, "text": text, "style": dict(styles).get(i, 298), "speaker": "-"} for i, text in texts.items()]
        (self.data / f"source/{archive}.json").write_text(json.dumps({"files": [{"messages": messages}]}))

    def table(self, name, rows):
        (self.data / name).write_text("\n".join([validate.HEADERS[name], *rows]) + "\n", encoding="utf-8")

    def translate(self, name, change=None, verdict="approved"):
        corpus = {entry["id"]: entry for entry in
                  map(json.loads, (self.work / "corpus.jsonl").read_text(encoding="utf-8").splitlines())}
        batch = next(b for b in batches.read_manifest(self.work) if b["name"] == name)
        lines = [{"id": i, "vi": corpus[i]["en"].replace("Line", "Dòng")} | (change or {}).get(i, {}) for i in batch["ids"]]
        path = self.work / f"E/{name}.part1.jsonl"
        path.write_text("\n".join(json.dumps(line) for line in lines), encoding="utf-8")
        os.utime(path, (1, 1))
        if verdict:
            (self.work / f"R/{name}.json").write_text(json.dumps({"verdict": verdict, "round": 1}))

    def exported(self, archive="message_msbt"):
        path = self.data / f"translation/{archive}.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def states(self):
        return {batch["name"]: batches.state(self.work, batch) for batch in batches.read_manifest(self.work)}

    def test_every_message_is_in_one_batch(self):
        manifest, silent = batches.make(self.data, self.work)
        ids = [i for batch in manifest for i in batch["ids"] + batch["parked"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids) | set(silent), {f"message_msbt:{i:05}" for i in range(53)} | {"Menu_00_msbt:T_A"})
        self.assertEqual(silent, ["message_msbt:00052"])
        self.assertEqual([batch["lines"] for batch in manifest], [25, 27, 1])

    def test_batch_text(self):
        batches.make(self.data, self.work)
        first, second = ((self.work / f"B/{name}.txt").read_text(encoding="utf-8") for name in ("d001", "d002"))
        self.assertIn("@message_msbt:00003 | Orca | to Link\nEN: Line 3 <c:0:3:0001>sword", first)
        self.assertIn("| Orca | Link | ta | con |", first)
        self.assertIn("| sword |", first)
        for absent in ("Grandma", "shield", "| line |", "previous scene"):
            self.assertNotIn(absent, first)
        self.assertIn("End of the previous scene, 00000-outset-x", second)
        self.assertIn("Orca to Link: Line 24", second)
        self.assertIn("EN: Sign\\ntext", second)
        self.assertIn("PARKED, do not translate: message_msbt:00051", second)

    def test_split_mark(self):
        rows = (self.data / "characters.csv").read_text(encoding="utf-8")
        (self.data / "characters.csv").write_text(rows.replace("00003,Orca,Link,00000-outset-x,high,",
                                                               "00003,Orca,Link,00000-outset-x,high,split"), encoding="utf-8")
        self.assertEqual([b["lines"] for b in batches.make(self.data, self.work)[0]], [3 + 22, 27, 1])

    def test_missing_row_is_refused(self):
        self.table("characters.csv", ["00000,Orca,Link,00000-outset-x,high,"])
        with self.assertRaisesRegex(ValueError, "no row"):
            batches.make(self.data, self.work)

    def test_export(self):
        batches.make(self.data, self.work)
        self.translate("d001", {"message_msbt:00001": {"vi": "UNCLEAR", "reason": "term", "suggestion": "ask"}})
        (self.data / "translation/message_msbt.json").write_text('{"00001": "old", "00040": "kept"}')
        count, parked, errors, _, _ = batches.export(self.data, self.work, WIDTHS)
        self.assertEqual((count, errors, len(parked)), (24, [], 2))
        texts = self.exported()
        self.assertEqual(texts["00000"], "Dòng 0 <c:0:3:0001>sword<c:0:3:ffff>.")
        self.assertEqual(texts["00040"], "kept")
        self.assertNotIn("00001", texts)
        report = (self.work / "parked.md").read_text(encoding="utf-8")
        self.assertIn("`message_msbt:00001`: term\n  - Suggestion: ask", report)
        self.assertIn("`message_msbt:00051`: two people near", report)

    def test_bad_lines_stop_their_batch(self):
        for text, error in (("Dòng 2 <c:0:3:0001>sword.", "tokens differ"), ("Dòng 2 <c:0:3:0002>sword<c:0:3:ffff>.", "tokens differ"),
                            ("Dòng 2\n<c:0:3:0001>sword<c:0:3:ffff>.", "line break"), ("", "empty"), ("Dòng 2\\n<c:0:3:0001>sword<c:0:3:ffff>.", "backslash")):
            batches.make(self.data, self.work)
            self.translate("d001", {"message_msbt:00002": {"vi": text}})
            errors = batches.export(self.data, self.work, WIDTHS)[2]
            self.assertTrue(any(error in e for e in errors), errors)
            self.assertEqual(self.exported(), {})

    def test_check_before_the_review(self):
        batches.make(self.data, self.work)
        self.table("pronouns.csv", ["Orca,Link,ta,con,mày,all,approved,"])
        self.table("glossary.csv", ["sword,,kiếm,,approved,"])
        text = "{} <c:0:3:0001>kiếm<c:0:3:ffff>."
        self.translate("d001", {f"message_msbt:{i:05}": {"vi": text.format("Dòng")} for i in range(25)}, verdict=None)
        self.assertEqual(batches.check_batches(self.data, self.work, WIDTHS, ["d001"]), ([], []))
        self.translate("d001", {"message_msbt:00001": {"vi": text.format("mày")}, "message_msbt:00002": {"vi": "Dòng"},
                                "message_msbt:00003": {"vi": "UNCLEAR"}, "message_msbt:00004": {"id": "message_msbt:00006"},
                                "message_msbt:00005": {"vi": text.format("\uffff")}}, verdict=None)
        errors, warnings = batches.check_batches(self.data, self.work, WIDTHS, ["d001", "d999"])
        for part in ("00001: forbidden pronoun 'mày'", "00002: tokens differ", "00003: parked without a reason", "00004: not translated",
                     "d999: no such batch"):
            self.assertTrue(any(part in e for e in errors), (part, errors))
        self.assertTrue(any("00000: glossary term 'kiếm' is not used" in w for w in warnings), warnings)
        self.assertTrue(any("00005: letters missing" in w for w in warnings), warnings)
        self.assertEqual(self.exported(), {})
        self.source("message_msbt", {"00001": "New"})
        errors, _ = batches.check_batches(self.data, self.work, WIDTHS, ["d001"])
        self.assertTrue(any("source text changed" in e for e in errors), errors)

    def test_kept_line_breaks(self):
        batches.make(self.data, self.work)
        self.translate("l001", {"Menu_00_msbt:T_A": {"vi": "Thoát?"}})
        self.assertIn("line breaks", batches.export(self.data, self.work, WIDTHS)[2][0])
        self.translate("l001", {"Menu_00_msbt:T_A": {"vi": "Bạn muốn\nthoát?"}})
        self.assertEqual(batches.export(self.data, self.work, WIDTHS)[2], [])
        self.assertEqual(self.exported("Menu_00_msbt"), {"T_A": "Bạn muốn\nthoát?"})

    def test_lines_as_in_the_source_are_not_exported(self):
        batches.make(self.data, self.work)
        path = self.data / "translation/Menu_00_msbt.json"
        path.write_text('{"T_A": "Do you\\nquit?"}')
        self.translate("l001")
        count, _, errors, _, kept = batches.export(self.data, self.work, WIDTHS)
        self.assertEqual((count, errors, kept), (0, [], 1))
        self.assertFalse(path.exists())
        batches.export(self.data, self.work, WIDTHS)
        self.assertFalse(path.exists())

    def test_choices_are_checked(self):
        # Tokens can stand before the choice token.
        entry = {"id": "m:1", "flow": True, "style": 298, "en": "Do you agree?\n<c:0:3:ffff><c:1:7:>Yes\nNo"}
        entry["source"] = entry["en"]
        for text, good in (("Đồng ý chứ?\n<c:0:3:ffff><c:1:7:>Có\nKhông", True), ("Đồng ý chứ? <c:0:3:ffff><c:1:7:>Có\nKhông", False),
                           ("Đồng ý chứ?\n<c:0:3:ffff><c:1:7:>Có Không", False), ("Đồng\ný chứ?\n<c:0:3:ffff><c:1:7:>Có\nKhông", False)):
            self.assertEqual(batches.check_line(entry, {"vi": text}, WIDTHS)[1] == [], good, text)

    def test_states(self):
        batches.make(self.data, self.work)
        self.assertEqual(self.states(), {"d001": "todo", "d002": "todo", "l001": "todo"})
        self.translate("d001", verdict=None)
        self.translate("d002", verdict="changes")
        (self.work / "E/l001.part1.jsonl").write_text("{broken")
        self.assertEqual(self.states(), {"d001": "translated", "d002": "changes", "l001": "partial"})
        self.translate("d001")
        self.assertEqual(self.states()["d001"], "approved")
        # A correction after the review needs a new review.
        (self.work / "E/d001.partz_fix.jsonl").write_text('{"id": "message_msbt:00000", "vi": "x"}')
        review = self.work / "R/d001.json"
        os.utime(review, (2, 2))
        self.assertEqual(self.states()["d001"], "translated")

    def test_bad_review_is_named(self):
        batches.make(self.data, self.work)
        for text in ("{broken", "[]", '{"verdict": "ok"}'):
            self.translate("d001")
            (self.work / "R/d001.json").write_text(text)
            with self.assertRaisesRegex(ValueError, "d001.json"):
                self.states()

    def change_rows(self, old, new):
        path = self.data / "characters.csv"
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_changed_batch_needs_a_new_review(self):
        batches.make(self.data, self.work)
        self.translate("d001")
        batches.make(self.data, self.work)
        self.assertEqual(self.states()["d001"], "approved")
        self.assertEqual(batches.export(self.data, self.work, WIDTHS)[3], [])
        self.change_rows("00003,Orca,Link", "00003,Orca,Aryll")
        batches.make(self.data, self.work)
        self.assertEqual(self.states()["d001"], "translated")
        self.assertIn("review no longer counts", batches.export(self.data, self.work, WIDTHS)[3][0])

    def test_decided_line_reopens_its_batch(self):
        batches.make(self.data, self.work)
        self.translate("d002")
        self.change_rows("00051,UNCLEAR,Link,00051-outset-y,low,reason:two people near", "00051,Orca,Link,00051-outset-y,high,")
        batches.make(self.data, self.work)
        self.assertEqual(self.states()["d002"], "partial")
        # The other way round: the translation of a line that became UNCLEAR is ignored.
        self.translate("d002")
        self.change_rows("00050,Sign,-,00050-menu-sign,high,", "00050,UNCLEAR,-,00050-menu-sign,low,reason:x")
        batches.make(self.data, self.work)
        self.assertEqual(self.states()["d002"], "translated")

    def test_bad_rows_are_refused(self):
        rows = (self.data / "characters.csv").read_text(encoding="utf-8")
        for old, new, error in (("00001,Orca", "00000,Orca", "twice"), ("00050-menu-sign", "-", "no scene")):
            (self.data / "characters.csv").write_text(rows.replace(old, new), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, error):
                batches.make(self.data, self.work)

    def test_started_batch_is_protected(self):
        batches.make(self.data, self.work)
        self.translate("d001")
        batches.make(self.data, self.work)
        rows = (self.data / "characters.csv").read_text(encoding="utf-8")
        (self.data / "characters.csv").write_text(rows.replace("00024,Orca,Link,00000-", "00024,Orca,Link,00024-"), encoding="utf-8")
        before = (self.work / "B/manifest.json").read_text()
        with self.assertRaisesRegex(ValueError, "was started"):
            batches.make(self.data, self.work)
        self.assertEqual((self.work / "B/manifest.json").read_text(), before)


if __name__ == "__main__":
    unittest.main()
