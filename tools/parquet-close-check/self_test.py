#!/usr/bin/env python3
"""Self-test for close_check.py. No arguments, no network.
Builds a PLAIN parquet-shaped blob in memory: 4-byte count + PLAIN values
per page, footer descriptors name+0x15+0x16+offset+size. Checks exact output
and the NOT_READ path. Exits 0 only when every check passes."""
import importlib.util, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def load_tool():
    spec = importlib.util.spec_from_file_location("close_check", os.path.join(HERE, "close_check.py"))
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
def build_footer(code_offset, code_size, time_offset, time_size):
    def descriptor(name, offset, size):
        return name.encode("utf-8") + b"\x15\x16" + bytes([offset]) + bytes([size]) + b"\x00"
    return b"\x15\x02" + descriptor("code", code_offset, code_size) + descriptor("time", time_offset, time_size) + b"\x00"
def build_sample(times_by_code):
    codes = list(times_by_code)
    code_page = struct.pack("<i", len(codes))
    for c in codes:
        raw = c.encode("utf-8"); code_page += struct.pack("<i", len(raw)) + raw
    time_page = struct.pack("<i", len(codes))
    for c in codes:
        time_page += struct.pack("<q", times_by_code[c] * 60000)
    body = code_page + time_page
    footer = build_footer(4, len(code_page), 4 + len(code_page), len(time_page))
    footer += b"\x00" * max(0, 64 - len(footer))
    return b"PAR1" + body + footer + struct.pack("<i", len(footer)) + b"PAR1"
def main():
    tool = load_tool(); failures = []; checks = 0
    sample = {"900001": 690, "900002": 545, "900003": 860}
    blob = build_sample(sample)
    checks += 1
    try:
        start, end = tool.footer_bounds(blob); ok_footer = b"code" in blob[start:end] and b"time" in blob[start:end]
    except tool.ParseError: ok_footer = False
    print("footer located:", ok_footer)
    if not ok_footer: failures.append("footer")
    checks += 1
    latest, rows, not_read = tool.analyse(blob, ("code",), ("time",))
    missing = tool.missing_codes(latest); ok_missing = missing == ["900001", "900002"]
    print("missing codes:", missing, "expected:", ["900001", "900002"])
    if not ok_missing: failures.append("missing")
    checks += 1
    expected = "code,latest_ts_minutes,missing_after_1300\n900001,690,1\n900002,545,1\n900003,860,0\n"
    got = tool.report_text(latest); print("report matches:", got == expected)
    if got != expected: print("--- got ---\n" + got); failures.append("report")
    checks += 1; ok_rows = rows == len(sample); print("rows read:", rows, "expected:", len(sample))
    if not ok_rows: failures.append("rows")
    checks += 1
    try: tool.footer_bounds(blob[:8]); ok_bad = False
    except tool.ParseError: ok_bad = True
    print("truncated file rejected:", ok_bad)
    if not ok_bad: failures.append("reject")
    checks += 1
    try: tool.analyse(blob, ("nope_column",), ("time",)); ok_missing_col = False
    except tool.ParseError: ok_missing_col = True
    print("unknown code column rejected:", ok_missing_col)
    if not ok_missing_col: failures.append("column")
    checks += 1; ok_clean = not_read == []; print("no NOT_READ codes on clean file:", ok_clean)
    if not ok_clean: failures.append("not_read")
    if failures: print("FAIL: {}".format(", ".join(failures))); return 1
    print("PASS: all {} checks succeeded".format(checks)); return 0
if __name__ == "__main__": sys.exit(main())
