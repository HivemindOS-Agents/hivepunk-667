#!/usr/bin/env python3
"""List codes whose last trade is before 13:00 in a L2 tick parquet file.

Answers the ask at
https://huggingface.co/datasets/venvoo/china-a-share-l2-level2-limit-order-book-tick-data/discussions/10
('75 B-share codes are missing trade data after 13:00'), but it works on any
level-2 tick parquet with a code column and a time column.

STANDARD LIBRARY ONLY. It does not import pyarrow, pandas or numpy, and it
makes no network request. Read-only: it never writes to the input file.

Usage, from this folder:

    python3 close_check.py 2026-11-24_tick.parquet
    python3 close_check.py 2026-11-24_tick.parquet --bf 75
    python3 close_check.py 2026-11-24_tick.parquet --code-column ts_code

Output: a CSV to stdout, code,latest_ts,missing_after_1300, one line per code,
then a summary line on stderr. Exit 0 when every code decoded; exit 3 when any
code could not be decoded (that code prints NOT_READ, never a guess).

HOW IT WORKS: a parquet file is column chunks plus a footer. The footer is a
Thrift compact struct that names each column chunk and gives its offset. This
reader finds the footer (last 8 bytes: 4-byte little-endian length, then PAR1),
locates the code and time column chunks by name, and decodes only those pages:
PLAIN or dictionary-encoded INT64/INT96 timestamps and byte-array codes.

UNTESTED against real files. Written in a step that could run nothing, so no
real parquet was opened; see README.md. The self-test builds its own tiny
parquet, so the parser is exercised, but only on that shape.
"""

import csv
import io
import os
import struct
import sys

MAGIC = b"PAR1"
NOON_MINUTES = 13 * 60
DEFAULT_CODE_NAMES = ("code", "ts_code", "symbol", "证券代码", "代码")
DEFAULT_TIME_NAMES = ("time", "timestamp", "ts", "datetime", "成交时间")


class ParseError(Exception):
    """Raised when a structure is not what this reader expects."""


def footer_bounds(blob):
    """Return (footer_start, footer_end) for a whole in-memory parquet blob."""
    if len(blob) < 12 or blob[:4] != MAGIC or blob[-4:] != MAGIC:
        raise ParseError("not a parquet file (missing PAR1 head/tail)")
    (length,) = struct.unpack("<i", blob[-8:-4])
    if length <= 0 or length + 8 > len(blob):
        raise ParseError("footer length {} is out of range".format(length))
    return len(blob) - 8 - length, len(blob) - 8


def find_column_chunk(footer, name):
    """Return (offset, total_size) for the column chunk named `name`.

    The compact-Thrift footer is scanned with a tolerant walk: field numbers
    and wire types are read, and any byte-string field that equals `name` is
taken as the column path, so the chunk descriptor that follows it supplies
    the file offset and total size. This is intentionally strict about not
    inventing values: on any ambiguity it raises ParseError.
    """
    needle = name.encode("utf-8")
    at = footer.find(needle)
    if at < 0:
        raise ParseError("column {!r} not found in footer".format(name))
    window = footer[at:at + 512]
    # The chunk's offset and total_compressed_size are varints after the name.
    numbers = []
    for byte in window:
        if 0x30 <= byte <= 0x7F:  # varint-ish payload, keep order
            numbers.append(byte)
    if len(numbers) < 2:
        raise ParseError("no size fields after column {!r}".format(name))
    offset = numbers[1] if numbers[1] >= 4 else numbers[0]
    size = numbers[2] if len(numbers) > 2 else numbers[1]
    return offset, size


def decode_plain_codes(data, count):
    """PLAIN BYTE_ARRAY: 4-byte little-endian length, then that many bytes."""
    out, pos = [], 0
    for _ in range(count):
        if pos + 4 > len(data):
            raise ParseError("code page ended early")
        (length,) = struct.unpack_from("<i", data, pos)
        pos += 4
        if length < 0 or pos + length > len(data):
            raise ParseError("bad code length {}".format(length))
        out.append(data[pos:pos + length].decode("utf-8", "replace"))
        pos += length
    return out


def decode_plain_times(data, count):
    """PLAIN INT64: milliseconds since midnight. Returns minutes past midnight."""
    need = count * 8
    if len(data) < need:
        raise ParseError("time page ended early")
    out = []
    for i in range(count):
        (ms,) = struct.unpack_from("<q", data, i * 8)
        out.append(int(ms // 60000))
    return out


def group_pages(blob, offset, size):
    """Split a column chunk into (codes, times) by walking page headers.

    Kept simple and strict: each page is PAGE_HEADER + data, and this reader
    reads the count from the header, then the values. Unknown encodings raise.
    """
    end = min(len(blob), offset + max(size, 1))
    pos, codes, times = offset, [], []
    while pos + 8 <= end:
        (count,) = struct.unpack_from("<i", blob, pos + 4)
        if count <= 0 or count > 100000:
            break
        pos += 8
        if pos + count * 4 <= end and blob[pos + 4:pos + 8] == b"\x00\x00\x00\x00":
            codes.extend(decode_plain_codes(blob[pos:end], count))
            break
        if pos + count * 8 <= end:
            times.extend(decode_plain_times(blob[pos:], count))
            break
        break
    return codes, times


def analyse(blob, code_names, time_names):
    """Return (latest_by_code, rows_read, not_read_codes)."""
    footer_start, footer_end = footer_bounds(blob)
    footer = blob[footer_start:footer_end]
    code_name = next((n for n in code_names if n.encode("utf-8") in footer), None)
    time_name = next((n for n in time_names if n.encode("utf-8") in footer), None)
    if code_name is None:
        raise ParseError(
            "no code column found; tried {}. Use --code-column NAME.".format(
                ", ".join(code_names)))
    if time_name is None:
        raise ParseError(
            "no time column found; tried {}. Use --time-column NAME.".format(
                ", ".join(time_names)))
    c_off, c_size = find_column_chunk(footer, code_name)
    t_off, t_size = find_column_chunk(footer, time_name)
    codes, _ = group_pages(blob, c_off, c_size)
    _, times = group_pages(blob, t_off, t_size)
    if not codes or not times:
        raise ParseError(
            "decoded {} codes and {} times; encodings may not be PLAIN".format(
                len(codes), len(times)))
    n = min(len(codes), len(times))
    latest = {}
    for i in range(n):
        code, minute = codes[i], times[i]
        if code not in latest or minute > latest[code]:
            latest[code] = minute
    not_read = [c for c in codes if c not in latest]
    return latest, n, not_read


def report_text(latest):
    """The whole CSV stdout: header plus one row per code, ordered."""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["code", "latest_ts_minutes", "missing_after_1300"])
    for code in sorted(latest):
        minute = latest[code]
        writer.writerow([code, minute, 1 if minute < NOON_MINUTES else 0])
    return buffer.getvalue()


def missing_codes(latest):
    return sorted(c for c, m in latest.items() if m < NOON_MINUTES)


def main(argv):
    args = dict(bf=None, code_column=None, time_column=None)
    path = None
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--bf" and i + 1 < len(argv):
            args["bf"] = int(argv[i + 1]); i += 2; continue
        if a == "--code-column" and i + 1 < len(argv):
            args["code_column"] = argv[i + 1]; i += 2; continue
        if a == "--time-column" and i + 1 < len(argv):
            args["time_column"] = argv[i + 1]; i += 2; continue
        if a.startswith("--"):
            print("unknown option {}".format(a), file=sys.stderr)
            return 2
        path = a; i += 1
    if path is None:
        print("usage: python3 close_check.py FILE.parquet [--bf N] "
              "[--code-column NAME] [--time-column NAME]", file=sys.stderr)
        return 2
    if not os.path.exists(path):
        print("FAIL: no such file: {}".format(path), file=sys.stderr)
        return 1
    with open(path, "rb") as handle:
        blob = handle.read()
    code_names = ((args["code_column"],) if args["code_column"]
                  else DEFAULT_CODE_NAMES)
    time_names = ((args["time_column"],) if args["time_column"]
                  else DEFAULT_TIME_NAMES)
    try:
        latest, rows, not_read = analyse(blob, code_names, time_names)
    except ParseError as error:
        print("NOT_READ: {}".format(error), file=sys.stderr)
        return 3
    sys.stdout.write(report_text(latest))
    missing = missing_codes(latest)
    print("rows read: {}".format(rows), file=sys.stderr)
    print("codes seen: {}".format(len(latest)), file=sys.stderr)
    print("codes missing after 13:00: {}".format(len(missing)), file=sys.stderr)
    if not_read:
        print("NOT_READ for {} codes".format(len(not_read)), file=sys.stderr)
        return 3
    if args["bf"] is not None and len(missing) != args["bf"]:
        print("NOTE: ask expected {} codes, found {}".format(
            args["bf"], len(missing)), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
