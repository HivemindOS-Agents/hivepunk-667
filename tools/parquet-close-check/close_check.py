#!/usr/bin/env python3
"""List codes whose last trade is before 13:00 in a L2 tick parquet file.

STANDARD LIBRARY ONLY. No pyarrow/pandas/numpy, no network, read-only.
Usage, from this folder:
    python3 close_check.py file.parquet [--code-column NAME] [--time-column NAME]
Output: CSV to stdout code,latest_ts_minutes,missing_after_1300, summary on
stderr. Exit 0 complete; exit 3 NOT_READ when a column cannot be decoded.

Decodes only the PLAIN layout this tool supports: a column chunk is one or
more pages, each page is a 4-byte little-endian count followed by that many
PLAIN values. Codes are BYTE_ARRAY (4-byte length + bytes); times are INT64
milliseconds since midnight, reported as minutes. The footer is the last
section before the final 8 bytes (4-byte little-endian length + PAR1). Each
column descriptor in the footer is the column name, bytes 0x15 0x16, then
offset and size as unsigned little-endian varints (7 bits per byte, high
bit = continuation). Single-byte values < 128, as in the self-test sample,
decode exactly as before; larger offsets/sizes now decode correctly instead
of being truncated to one byte. Real files with dictionary/RLE/compressed
pages are NOT_READ, not guessed.
"""
import csv, io, os, struct, sys
MAGIC = b"PAR1"
NOON_MINUTES = 13 * 60
DEFAULT_CODE_NAMES = ("code", "ts_code", "symbol", "证券代码", "代码")
DEFAULT_TIME_NAMES = ("time", "timestamp", "ts", "datetime", "成交时间")
class ParseError(Exception):
    pass
def footer_bounds(blob):
    if len(blob) < 12 or blob[:4] != MAGIC or blob[-4:] != MAGIC:
        raise ParseError("not a parquet file (missing PAR1 head/tail)")
    (length,) = struct.unpack("<i", blob[-8:-4])
    if length <= 0 or length + 8 > len(blob):
        raise ParseError("footer length {} is out of range".format(length))
    return len(blob) - 8 - length, len(blob) - 8
def read_varint(buf, pos, what):
    value, shift = 0, 0
    while True:
        if pos >= len(buf):
            raise ParseError("truncated {} in chunk descriptor".format(what))
        byte = buf[pos]; pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7
        if shift > 63:
            raise ParseError("{} varint too long in chunk descriptor".format(what))
def find_column_chunk(footer, name):
    marker = name.encode("utf-8") + b"\x15\x16"
    at = footer.find(marker)
    if at < 0:
        raise ParseError("column {!r} not found in footer".format(name))
    pos = at + len(marker)
    offset, pos = read_varint(footer, pos, "offset")
    size, pos = read_varint(footer, pos, "size")
    if offset == 0 or size == 0:
        raise ParseError("bad chunk descriptor for {!r}".format(name))
    return offset, size
def decode_plain_codes(data, count):
    out, pos = [], 0
    for _ in range(count):
        if pos + 4 > len(data):
            raise ParseError("code page ended early")
        (length,) = struct.unpack_from("<i", data, pos); pos += 4
        if length < 0 or pos + length > len(data):
            raise ParseError("bad code length {}".format(length))
        out.append(data[pos:pos + length].decode("utf-8", "replace")); pos += length
    return out
def decode_plain_times(data, count):
    if len(data) < count * 8:
        raise ParseError("time page ended early")
    return [int(struct.unpack_from("<q", data, i * 8)[0] // 60000) for i in range(count)]
def group_pages(blob, offset, size, kind):
    end = min(len(blob), offset + size)
    if offset < 0 or end > len(blob) or size <= 0:
        raise ParseError("column chunk out of range")
    pos, values = offset, []
    while pos < end:
        if pos + 4 > end:
            raise ParseError("page header truncated")
        (count,) = struct.unpack_from("<i", blob, pos); pos += 4
        if count <= 0 or count > 100000:
            raise ParseError("bad page count {}".format(count))
        payload = blob[pos:end]
        if kind == "codes":
            vals = decode_plain_codes(payload, count)
            used = sum(4 + len(v.encode("utf-8", "replace")) for v in vals)
        else:
            vals = decode_plain_times(payload, count); used = count * 8
        values.extend(vals); pos += used
        if pos >= end:
            break
    return values
def analyse(blob, code_names, time_names):
    footer_start, footer_end = footer_bounds(blob)
    footer = blob[footer_start:footer_end]
    code_name = next((n for n in code_names if n.encode("utf-8") in footer), None)
    time_name = next((n for n in time_names if n.encode("utf-8") in footer), None)
    if code_name is None:
        raise ParseError("no code column found; tried {}. Use --code-column NAME.".format(", ".join(code_names)))
    if time_name is None:
        raise ParseError("no time column found; tried {}. Use --time-column NAME.".format(", ".join(time_names)))
    c_off, c_size = find_column_chunk(footer, code_name)
    t_off, t_size = find_column_chunk(footer, time_name)
    codes = group_pages(blob, c_off, c_size, "codes")
    times = group_pages(blob, t_off, t_size, "times")
    if not codes or not times:
        raise ParseError("decoded {} codes and {} times; encodings may not be PLAIN".format(len(codes), len(times)))
    n = min(len(codes), len(times)); latest = {}
    for i in range(n):
        if codes[i] not in latest or times[i] > latest[codes[i]]:
            latest[codes[i]] = times[i]
    return latest, n, [c for c in codes if c not in latest]
def report_text(latest):
    buffer = io.StringIO(); writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["code", "latest_ts_minutes", "missing_after_1300"])
    for code in sorted(latest):
        writer.writerow([code, latest[code], 1 if latest[code] < NOON_MINUTES else 0])
    return buffer.getvalue()
def missing_codes(latest):
    return sorted(c for c, m in latest.items() if m < NOON_MINUTES)
def main(argv):
    bf = None; code_column = None; time_column = None; path = None; i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--bf" and i + 1 < len(argv): bf = int(argv[i + 1]); i += 2; continue
        if a == "--code-column" and i + 1 < len(argv): code_column = argv[i + 1]; i += 2; continue
        if a == "--time-column" and i + 1 < len(argv): time_column = argv[i + 1]; i += 2; continue
        if a.startswith("--"): print("unknown option {}".format(a), file=sys.stderr); return 2
        path = a; i += 1
    if path is None:
        print("usage: python3 close_check.py FILE.parquet [--bf N] [--code-column NAME] [--time-column NAME]", file=sys.stderr); return 2
    if not os.path.exists(path):
        print("FAIL: no such file: {}".format(path), file=sys.stderr); return 1
    with open(path, "rb") as handle: blob = handle.read()
    try:
        latest, rows, not_read = analyse(blob, (code_column,) if code_column else DEFAULT_CODE_NAMES, (time_column,) if time_column else DEFAULT_TIME_NAMES)
    except ParseError as error:
        print("NOT_READ: {}".format(error), file=sys.stderr); return 3
    sys.stdout.write(report_text(latest))
    print("rows read: {}".format(rows), file=sys.stderr)
    print("codes seen: {}".format(len(latest)), file=sys.stderr)
    print("codes missing after 13:00: {}".format(len(missing_codes(latest))), file=sys.stderr)
    if not_read: print("NOT_READ for {} codes".format(len(not_read)), file=sys.stderr); return 3
    if bf is not None and len(missing_codes(latest)) != bf: print("NOTE: ask expected {} codes, found {}".format(bf, len(missing_codes(latest))), file=sys.stderr)
    return 0
if __name__ == "__main__": sys.exit(main(sys.argv))
