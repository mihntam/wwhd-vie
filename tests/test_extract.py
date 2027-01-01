"""Tests for tools/extract.py. All samples are synthetic and assembled here, without the tool's own code."""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import extract  # noqa: E402


def utf16(text):
    return text.encode("utf-16-be")


def yaz0_literals(data):
    """Yaz0 stream without back-references."""
    out = b"Yaz0" + struct.pack(">I8x", len(data))
    for i in range(0, len(data), 8):
        out += b"\xff" + data[i:i + 8]
    return out


def make_sarc(files):
    nodes = names = blob = b""
    for name, data in files:
        blob += b"\0" * (-len(blob) % 16)
        nodes += struct.pack(">4I", 0, 0x01000000 | len(names) // 4, len(blob), len(blob) + len(data))
        encoded = name.encode() + b"\0"
        names += encoded + b"\0" * (-len(encoded) % 4)
        blob += data
    tables = struct.pack(">4sHHI", b"SFAT", 12, len(files), 0x65) + nodes
    tables += struct.pack(">4sHH", b"SFNT", 8, 0) + names
    data_offset = 0x14 + len(tables)
    header = struct.pack(">4sHHIIHH", b"SARC", 0x14, 0xFEFF, data_offset + len(blob), data_offset, 0x100, 0)
    return header + tables + blob


def section(magic, payload):
    out = magic + struct.pack(">I8x", len(payload)) + payload
    return out + b"\xab" * (-len(out) % 16)


COLOR = bytes.fromhex("000e 0000 0003 0002 0001")
RAW_TEXTS = [
    utf16("Hi ") + COLOR + utf16("Việt\n") + bytes.fromhex("000f 0000 0003"),
    b"",
    utf16("a<b") + bytes.fromhex("e001"),
]


def make_msbt(extra=b"", extra_count=0):
    # Two buckets. "A" = 65 and "C" = 67 hash to bucket 1, "B" = 66 to bucket 0.
    labels = struct.pack(">5I", 2, 1, 20, 2, 26)
    labels += b"\x01B" + struct.pack(">I", 1)
    labels += b"\x01A" + struct.pack(">I", 0) + b"\x01C" + struct.pack(">I", 2)
    attributes = struct.pack(">2I", 3, 2) + bytes.fromhex("0501 0602 0703") + b"tail"
    styles = struct.pack(">3I", 7, 0xFFFFFFFF, 9)
    strings = [raw + b"\0\0" for raw in RAW_TEXTS]
    starts = [16, 16 + len(strings[0]), 16 + len(strings[0]) + len(strings[1])]
    texts = struct.pack(">4I", 3, *starts) + b"".join(strings)
    body = section(b"LBL1", labels) + extra + section(b"ATR1", attributes)
    body += section(b"TSY1", styles) + section(b"TXT2", texts)
    header = b"MsgStdBn" + bytes.fromhex("feff 0000 01 03") + struct.pack(">HHI10x", 4 + extra_count, 0, 32 + len(body))
    return header + body


class Yaz0Test(unittest.TestCase):
    def test_literals(self):
        self.assertEqual(extract.yaz0_decompress(yaz0_literals(b"hello world")), b"hello world")

    def test_short_and_long_overlapping_references(self):
        # "ab", then 4 bytes from distance 2, then 0x12 + 1 bytes from distance 1.
        data = b"Yaz0" + struct.pack(">I8x", 25) + bytes.fromhex("c0 6162 2001 0000 01")
        self.assertEqual(extract.yaz0_decompress(data), b"ababab" + b"b" * 19)

    def test_bad_data(self):
        for stream in ("", "80", "00 0005"):
            with self.subTest(stream), self.assertRaises(extract.FormatError):
                extract.yaz0_decompress(b"Yaz0" + struct.pack(">I8x", 4) + bytes.fromhex(stream))


class SarcTest(unittest.TestCase):
    def test_names_data_and_order(self):
        files = [("b/long_name.szs", b"12345"), ("a.szs", b""), ("c", b"x" * 40)]
        self.assertEqual(list(extract.sarc_files(make_sarc(files)).items()), files)

    def test_little_endian_is_refused(self):
        with self.assertRaises(extract.FormatError):
            extract.sarc_files(b"SARC\x14\x00\xff\xfe" + bytes(32))


class TextTest(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual([extract.decode_text(raw) for raw in RAW_TEXTS],
                         ["Hi <c:0:3:0001>Việt\n<e:0:3>", "", "a<u:003c>b<u:e001>"])

    def test_round_trip(self):
        samples = RAW_TEXTS + [
            bytes.fromhex("000e 0001 0002 0000"),           # no parameters
            bytes.fromhex("000e 0001 0002 0004 000e0000"),  # parameters that look like a control code
            bytes.fromhex("000e 0001 0002 0003 010203") + utf16("odd"),
            bytes.fromhex("d800 0041 dc00 0000 000d"),      # lone surrogates, NUL and CR
            utf16("😀"),
        ]
        for raw in samples:
            with self.subTest(raw.hex()):
                self.assertEqual(extract.encode_text(extract.decode_text(raw)), raw)

    def test_truncated_control_code(self):
        for raw in ("000e 0001", "000e 0001 0002 0004 00", "000f 0001", "00"):
            with self.subTest(raw), self.assertRaises(extract.FormatError):
                extract.decode_text(bytes.fromhex(raw))

    def test_damaged_token_is_refused(self):
        for text in ("<c:0:3:001>", "<c:0:3", "a < b", "<x:1>"):
            with self.subTest(text), self.assertRaises(extract.FormatError):
                extract.encode_text(text)


class MsbtTest(unittest.TestCase):
    def test_parse(self):
        messages = extract.parse_msbt(make_msbt())["messages"]
        self.assertEqual([m["id"] for m in messages], ["A", "B", "C"])
        self.assertEqual([m["attributes"] for m in messages], ["0501", "0602", "0703"])
        self.assertEqual([m["style"] for m in messages], [7, 0xFFFFFFFF, 9])

    def test_rebuild_is_byte_exact(self):
        extra = section(b"XYZ1", b"unknown")
        for original in (make_msbt(), make_msbt(extra, 1)):
            parsed = json.loads(json.dumps(extract.parse_msbt(original)))
            self.assertEqual(extract.build_msbt(parsed), original)


class SpeakerTest(unittest.TestCase):
    def test_names(self):
        names = struct.pack(">3I", 2, 12, 14) + b"-\0Aryll\0"
        body = section(b"ATI2", struct.pack(">I", 1) + b"\x09" + bytes(7))
        body += section(b"ALI2", struct.pack(">2I", 1, 8) + names)
        msbp = b"MsgPrjBn" + bytes.fromhex("feff 0000 00 03") + struct.pack(">HHI10x", 2, 0, 32 + len(body)) + body
        self.assertEqual(extract.speaker_names(msbp), ["-", "Aryll"])


class ExtractTest(unittest.TestCase):
    def run_extract(self, msbt):
        pack = make_sarc([
            ("message_msbt.szs", yaz0_literals(make_sarc([("message.msbt", msbt)]))),
            ("layout.szs", yaz0_literals(make_sarc([("layout.bflyt", b"FLYT")]))),
        ])
        with tempfile.TemporaryDirectory() as folder:
            result = extract.extract(pack, Path(folder))
            files = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in Path(folder).iterdir()}
        return result, files

    def test_pack_to_json(self):
        result, files = self.run_extract(make_msbt())
        self.assertEqual(result, (1, 3, []))
        self.assertEqual(list(files), ["message_msbt.json"])
        document = files["message_msbt.json"]
        self.assertEqual(document["archive"], "message_msbt.szs")
        self.assertEqual(document["files"][0]["name"], "message.msbt")

    def test_difference_is_reported(self):
        msbt = bytearray(make_msbt())
        msbt[0x1F] = 1  # a header byte that the JSON does not keep
        self.assertEqual(self.run_extract(bytes(msbt))[0][2],
                         ["message_msbt.szs/message.msbt: first difference at 0x1f"])


if __name__ == "__main__":
    unittest.main()
