"""Export every message of a 2D language pack to JSON, and rebuild MSBT files from that JSON.

Usage: python3 tools/extract.py [PACK] [--out DIR]

Writes one UTF-8 JSON file per message archive. Every written file is read back, rebuilt and compared
with the original MSBT byte for byte; the exit code is 1 if any of them differs.

Each message gets a "speaker": the pack's own name for its CharacterName attribute, the first attribute
byte. It is only for reading. Rebuilding uses "attributes".

Control codes become tokens that convert back without loss:
  <c:GROUP:TYPE:HEX>  control code 0x0E with its parameter bytes
  <e:GROUP:TYPE>      closing control code 0x0F
  <u:XXXX>            one UTF-16 unit that is unsafe as plain text
"""

import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
MSBT_MAGIC = b"MsgStdBn"
TOKEN = re.compile(r"<(?:c:(\d+):(\d+):((?:[0-9a-f]{2})*)|e:(\d+):(\d+)|u:([0-9a-f]{4}))>")


class FormatError(Exception):
    pass


def yaz0_decompress(data):
    if data[:4] != b"Yaz0":
        raise FormatError("not Yaz0 data")
    size = struct.unpack_from(">I", data, 4)[0]
    out = bytearray()
    pos = 16
    try:
        while len(out) < size:
            flags = data[pos]
            pos += 1
            for bit in range(7, -1, -1):
                if len(out) >= size:
                    break
                if flags >> bit & 1:
                    out.append(data[pos])
                    pos += 1
                    continue
                first, second = data[pos], data[pos + 1]
                pos += 2
                length = first >> 4
                if length:
                    length += 2
                else:
                    length = data[pos] + 0x12
                    pos += 1
                start = len(out) - (((first & 0xF) << 8 | second) + 1)
                if start < 0:
                    raise FormatError("Yaz0 reference before the start of the data")
                for i in range(start, start + length):
                    out.append(out[i])
    except IndexError:
        raise FormatError("truncated Yaz0 data") from None
    if len(out) != size:
        raise FormatError("Yaz0 data is longer than its header says")
    return bytes(out)


def sarc_files(data):
    """Return {name: bytes} in archive order."""
    if data[:4] != b"SARC" or data[6:8] != b"\xfe\xff":
        raise FormatError("not a big-endian SARC archive")
    sfat = struct.unpack_from(">H", data, 4)[0]
    data_offset = struct.unpack_from(">I", data, 12)[0]
    magic, header_size, count = struct.unpack_from(">4sHH", data, sfat)
    if magic != b"SFAT":
        raise FormatError("SARC has no SFAT section")
    nodes = sfat + header_size
    sfnt = nodes + 16 * count
    if data[sfnt:sfnt + 4] != b"SFNT":
        raise FormatError("SARC has no SFNT section")
    names = sfnt + struct.unpack_from(">H", data, sfnt + 4)[0]
    files = {}
    for i in range(count):
        _, attributes, start, end = struct.unpack_from(">4I", data, nodes + 16 * i)
        if not attributes >> 24:
            raise FormatError("SARC member without a name")
        name_start = names + (attributes & 0xFFFFFF) * 4
        name = data[name_start:data.index(b"\0", name_start)].decode("utf-8")
        if name in files:
            raise FormatError(f"duplicate SARC member {name}")
        if not start <= end <= len(data) - data_offset:
            raise FormatError(f"SARC member {name} is out of bounds")
        files[name] = data[data_offset + start:data_offset + end]
    return files


def decode_text(raw):
    """Convert UTF-16BE text with control codes, without its terminator, to text with tokens."""
    out = []
    pos = 0
    while pos < len(raw):
        try:
            unit = struct.unpack_from(">H", raw, pos)[0]
            if unit == 0x0E:
                group, kind, size = struct.unpack_from(">3H", raw, pos + 2)
                params = raw[pos + 8:pos + 8 + size]
                if len(params) != size:
                    raise FormatError("truncated control code parameters")
                out.append(f"<c:{group}:{kind}:{params.hex()}>")
                pos += 8 + size
                continue
            if unit == 0x0F:
                out.append("<e:%d:%d>" % struct.unpack_from(">2H", raw, pos + 2))
                pos += 6
                continue
        except struct.error:
            raise FormatError("truncated text or control code") from None
        if 0xD800 <= unit < 0xDC00 and raw[pos + 2:pos + 3] and 0xDC <= raw[pos + 2] < 0xE0:
            out.append(raw[pos:pos + 4].decode("utf-16-be"))
            pos += 4
            continue
        # Private-use characters (E000-F8FF) are icons, which are invisible in an editor.
        unsafe = (unit < 0x20 and unit != 0x0A) or unit in (0x3C, 0x7F) or 0xD800 <= unit < 0xF900
        out.append(f"<u:{unit:04x}>" if unsafe else chr(unit))
        pos += 2
    return "".join(out)


def encode_text(text):
    """Inverse of decode_text."""
    out = bytearray()
    pos = 0
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if match:
            group, kind, params, end_group, end_kind, unit = match.groups()
            if group is not None:
                params = bytes.fromhex(params)
                out += struct.pack(">4H", 0x0E, int(group), int(kind), len(params)) + params
            elif end_group is not None:
                out += struct.pack(">3H", 0x0F, int(end_group), int(end_kind))
            else:
                out += bytes.fromhex(unit)
            pos = match.end()
            continue
        if text[pos] == "<":
            raise FormatError(f"invalid token at {text[pos:pos + 20]!r}")
        end = text.find("<", pos)
        end = len(text) if end < 0 else end
        out += text[pos:end].encode("utf-16-be")
        pos = end
    return bytes(out)


def parse_msbt(data):
    if data[:8] != MSBT_MAGIC or data[8:10] != b"\xfe\xff":
        raise FormatError("not a big-endian MSBT file")
    encoding, version, section_count = struct.unpack_from(">BBH", data, 12)
    if encoding != 1:
        raise FormatError(f"unsupported MSBT encoding {encoding}")
    sections = {}
    pos = 0x20
    for _ in range(section_count):
        magic, size = struct.unpack_from(">4sI", data, pos)
        payload = data[pos + 16:pos + 16 + size]
        name = magic.decode("ascii")
        if len(payload) != size or name in sections:
            raise FormatError(f"truncated or duplicate section {name}")
        sections[name] = payload
        pos = (pos + 16 + size + 15) & ~15
    if "TXT2" not in sections:
        raise FormatError("MSBT has no TXT2 section")

    result = {"version": version, "sections": list(sections)}
    raw_sections = {k: v.hex() for k, v in sections.items() if k not in ("LBL1", "ATR1", "TSY1", "TXT2")}
    if raw_sections:
        result["raw_sections"] = raw_sections

    texts = sections["TXT2"]
    count = struct.unpack_from(">I", texts)[0]
    offsets = [*struct.unpack_from(f">{count}I", texts, 4), len(texts)]
    messages = [{"id": None} for _ in range(count)]

    if "LBL1" in sections:
        labels = sections["LBL1"]
        result["label_buckets"] = struct.unpack_from(">I", labels)[0]
        for bucket in range(result["label_buckets"]):
            label_count, at = struct.unpack_from(">2I", labels, 4 + 8 * bucket)
            for _ in range(label_count):
                length = labels[at]
                label = labels[at + 1:at + 1 + length].decode("ascii")
                index = struct.unpack_from(">I", labels, at + 1 + length)[0]
                if index >= count or messages[index]["id"] is not None:
                    raise FormatError(f"label {label} has a bad or repeated message index {index}")
                messages[index]["id"] = label
                at += 5 + length

    if "ATR1" in sections:
        attributes = sections["ATR1"]
        entries, size = struct.unpack_from(">2I", attributes)
        if entries != count:
            raise FormatError(f"ATR1 has {entries} entries for {count} messages")
        result["attribute_size"] = size
        result["attribute_tail"] = attributes[8 + size * count:].hex()
        for i, message in enumerate(messages):
            message["attributes"] = attributes[8 + size * i:8 + size * (i + 1)].hex()

    if "TSY1" in sections:
        if len(sections["TSY1"]) != 4 * count:
            raise FormatError("TSY1 size does not match the message count")
        for message, style in zip(messages, struct.unpack(f">{count}I", sections["TSY1"])):
            message["style"] = style

    for message, start, end in zip(messages, offsets, offsets[1:]):
        raw = texts[start:end]
        if raw[-2:] != b"\0\0":
            raise FormatError(f"message {message['id']} has no terminator")
        message["text"] = decode_text(raw[:-2])
    result["messages"] = messages
    return result


def label_hash(label, buckets):
    value = 0
    for byte in label.encode("ascii"):
        value = (value * 0x492 + byte) & 0xFFFFFFFF
    return value % buckets


def build_msbt(msbt):
    """Inverse of parse_msbt."""
    messages = msbt["messages"]
    count = len(messages)
    body = bytearray()
    for name in msbt["sections"]:
        if name == "LBL1":
            buckets = [[] for _ in range(msbt["label_buckets"])]
            for index, message in enumerate(messages):
                if message["id"] is not None:
                    label = message["id"].encode("ascii")
                    buckets[label_hash(message["id"], len(buckets))].append(
                        bytes([len(label)]) + label + struct.pack(">I", index))
            payload = struct.pack(">I", len(buckets))
            at = 4 + 8 * len(buckets)
            for bucket in buckets:
                payload += struct.pack(">2I", len(bucket), at)
                at += sum(map(len, bucket))
            payload += b"".join(entry for bucket in buckets for entry in bucket)
        elif name == "ATR1":
            payload = struct.pack(">2I", count, msbt["attribute_size"])
            payload += bytes.fromhex("".join(m["attributes"] for m in messages) + msbt["attribute_tail"])
        elif name == "TSY1":
            payload = struct.pack(f">{count}I", *(m["style"] for m in messages))
        elif name == "TXT2":
            texts = [encode_text(m["text"]) + b"\0\0" for m in messages]
            payload = struct.pack(">I", count)
            at = 4 + 4 * count
            for text in texts:
                payload += struct.pack(">I", at)
                at += len(text)
            payload += b"".join(texts)
        else:
            payload = bytes.fromhex(msbt["raw_sections"][name])
        body += struct.pack(">4sI8x", name.encode("ascii"), len(payload)) + payload
        body += b"\xab" * (-len(body) % 16)
    header = struct.pack(">8sHHBBHHI10x", MSBT_MAGIC, 0xFEFF, 0, 1, msbt["version"],
                         len(msbt["sections"]), 0, 0x20 + len(body))
    return header + bytes(body)


def first_difference(a, b):
    """Return the first offset where a and b differ, or None."""
    if a == b:
        return None
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def speaker_names(msbp):
    """Return the names of the CharacterName values from an MSBP project file."""
    sections = {}
    pos = 0x20
    for _ in range(struct.unpack_from(">H", msbp, 14)[0]):
        magic, size = struct.unpack_from(">4sI", msbp, pos)
        sections[magic] = msbp[pos + 16:pos + 16 + size]
        pos = (pos + 16 + size + 15) & ~15
    # The first attribute must be an enum (type 9) at offset 0 that uses the first list.
    if sections[b"ATI2"][4:12] != b"\x09" + bytes(7):
        raise FormatError("the first message attribute is not the expected enum")
    lists = sections[b"ALI2"]
    start = struct.unpack_from(">I", lists, 4)[0]
    count = struct.unpack_from(">I", lists, start)[0]
    offsets = struct.unpack_from(f">{count}I", lists, start + 4)
    return [lists[start + o:lists.index(b"\0", start + o)].decode("utf-8") for o in offsets]


def msbt_files(member):
    """Return {name: bytes} of the MSBT files in one pack member."""
    data = yaz0_decompress(member) if member[:4] == b"Yaz0" else member
    if data[:8] == MSBT_MAGIC:
        return {"": data}
    if data[:4] != b"SARC":
        return {}
    return {name: file for name, file in sarc_files(data).items() if file[:8] == MSBT_MAGIC}


def extract(pack, out_dir):
    """Write one JSON file per message archive. Return (archives, messages, differences)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    archives = messages = 0
    differences = []
    written = set()
    members = sarc_files(pack)
    speakers = []
    if "CKing_msbp.szs" in members:
        speakers = speaker_names(sarc_files(yaz0_decompress(members["CKing_msbp.szs"]))["CKing.msbp"])
    for member_name, member in members.items():
        try:
            originals = msbt_files(member)
            if not originals:
                continue
            document = {"archive": member_name,
                        "files": [{"name": name, **parse_msbt(data)} for name, data in originals.items()]}
            for file in document["files"]:
                for message in file["messages"]:
                    if speakers and message.get("attributes"):
                        message["speaker"] = speakers[int(message["attributes"][:2], 16)]
        except (FormatError, struct.error, ValueError, IndexError) as error:
            raise FormatError(f"{member_name}: {error}") from error
        path = out_dir / (PurePosixPath(member_name).stem + ".json")
        if path in written:
            raise FormatError(f"two archives would be written to {path.name}")
        written.add(path)
        path.write_text(json.dumps(document, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

        for file in json.loads(path.read_text(encoding="utf-8"))["files"]:
            offset = first_difference(build_msbt(file), originals[file["name"]])
            if offset is not None:
                differences.append(f"{member_name}/{file['name']}: first difference at 0x{offset:x}")
            messages += len(file["messages"])
        archives += 1
    return archives, messages, differences


def main():
    parser = argparse.ArgumentParser(description="Export the messages of a 2D language pack to JSON.")
    parser.add_argument("pack", nargs="?", type=Path, default=ROOT / "original/permanent_2d_UsEnglish.pack")
    parser.add_argument("--out", type=Path, default=ROOT / "data/source")
    args = parser.parse_args()
    if not args.pack.is_file():
        sys.exit(f"Pack not found: {args.pack}")
    pack = args.pack.read_bytes()
    print(f"SHA-256: {hashlib.sha256(pack).hexdigest()}")
    try:
        archives, messages, differences = extract(pack, args.out)
    except FormatError as error:
        sys.exit(f"Error: {error}")
    print(f"{archives} archives, {messages} messages, {len(differences)} MSBT files differ after rebuild")
    for difference in differences:
        print(f"  {difference}")
    return 1 if differences or not archives else 0


if __name__ == "__main__":
    sys.exit(main())
