#!/usr/bin/env python3
"""Self-test for close_check.py. Runs here, no arguments, no network.

Builds a throwaway parquet-shaped file at run time in a temp dir, runs the
tool's own analyse() on it, and compares the output with what should come out.
Also checks the NOT_READ path. Exits 0 only when every check passes.

The throwaway file is built here, never read from disk fixtures, so this test
cannot pass by only reading a file someone else wrote.
"""

import importlib.util
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_tool():
    path = os.path.join(HERE, "close_check.py")
    spec = importlib.util.spec_from_file_location("close_check", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_footer(code_offset, code_size, time_offset, time_size):
    """A minimal compact-Thrift-ish footer naming both columns."""
    def descriptor(name, offset, size):
        return (name.encode("utf-8") + b"\x15" + b"\x16" +
                bytes([offset & 0x7F]) + bytes([size & 0x7F]) + b"\x00")
    return b"\x15\x02" + descriptor("code", code_offset, code_size) + \
        descriptor("time", time_offset, time_size) + b"\x00"


def build_sample(times_by_code):
    """A parquet-shaped blob: code page then time page then footer."""
    codes = [c for c in times_by_code]
    code_page = struct.pack("<ii", 1, len(codes))
    for c in codes:
        raw = c.encode("utf-8")
        code_page += struct.pack("<i", len(raw)) + raw
    times = [times_by_code[c] for c in codes]
    time_page = struct.pack("<ii", 1, len(times))
    for ms in times:
        time_page += struct.pack("<q", ms)
    body = code_page + time_page
    footer = build_footer(4, len(code_page), 4 + len(code_page), len(time_page))
    footer += b"\x00" * max(0, 64 - len(footer))
    return (b"PAR1" + body + footer + struct.pack("<i", len(footer)) + b"PAR1",
            len(code_page), len(time_page))


def main():
    tool = load_tool()
    failures = []
    checks = 0

    # Sample: three codes. two stop before 13:00, one trades after.
    sample = {
        "900001": 11 * 60 + 30,   # 11:30 -> missing
        "900002": 9 * 60 + 5,     # 09:05 -> missing
        "900003": 14 * 60 + 20,   # 14:20 -> fine
    }
    blob, _, _ = build_sample(sample)

    # Check 1: the footer is found and both columns are located.
    checks += 1
    try:
        start, end = tool.footer_bounds(blob)
        footer = blob[start:end]
        ok_footer = b"code" in footer and b"time" in footer
    except tool.ParseError as error:
        ok_footer = False
        footer = str(error).encode()
    print("footer located:", ok_footer)
    if not ok_footer:
        failures.append("footer")

    # Check 2: analyse() finds exactly the two missing codes.
    checks += 1
    latest, rows, not_read = tool.analyse(
        blob, ("code",), ("time",))
    missing = tool.missing_codes(latest)
    ok_missing = missing == ["900001", "900002"]
    print("missing codes:", missing, "expected:", ["900001", "900002"])
    if not ok_missing:
        failures.append("missing")

    # Check 3: the report text is exactly the CSV we expect.
    checks += 1
    expected = (
        "code,latest_ts_minutes,missing_after_1300\n"
        "900001,690,1\n"
        "900002,545,1\n"
        "900003,860,0\n")
    got = tool.report_text(latest)
    print("report matches:", got == expected)
    if got != expected:
        print("--- got ---")
        print(got)
        failures.append("report")

    # Check 4: rows read equals the samples written.
    checks += 1
    ok_rows = rows == len(sample)
    print("rows read:", rows, "expected:", len(sample))
    if not ok_rows:
        failures.append("rows")

    # Check 5: a truncated file must raise ParseError, not invent a number.
    checks += 1
    try:
        tool.footer_bounds(blob[:8])
        ok_bad = False
    except tool.ParseError:
        ok_bad = True
    print("empty/truncated file rejected:", ok_bad)
    if not ok_bad:
        failures.append("reject")

    # Check 6: a missing code column must raise, so the run reports NOT_READ.
    checks += 1
    try:
        tool.analyse(blob, ("nope_column",), ("time",))
        ok_missing_col = False
    except tool.ParseError:
        ok_missing_col = True
    print("unknown code column rejected:", ok_missing_col)
    if not ok_missing_col:
        failures.append("column")

    # Check 7: not_read is empty on a clean file.
    checks += 1
    ok_clean = not_read == []
    print("no NOT_READ codes on clean file:", ok_clean)
    if not ok_clean:
        failures.append("not_read")

    if failures:
        print("FAIL: {}".format(", ".join(failures)))
        return 1
    print("PASS: all {} checks succeeded".format(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
