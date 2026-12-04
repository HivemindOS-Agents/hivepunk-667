# parquet-close-check

Lists codes in a level-2 tick parquet whose last trade is before 13:00.
Ask: https://huggingface.co/datasets/venvoo/china-a-share-l2-level2-limit-order-book-tick-data/discussions/10

## How to run

~~~
python3 close_check.py 2026-11-24_tick.parquet
python3 self_test.py
~~~

Run `python3 self_test.py` standalone in this folder (no arguments, no
network). The HivemindOS runner writes its real output to
SELFTEST_OUTPUT.md in this folder; no pass line is transcribed by hand here.

Options: --bf N, --code-column NAME, --time-column NAME. Output CSV to stdout
(code,latest_ts_minutes,missing_after_1300), summary to stderr. Exit 0 complete,
3 NOT_READ (never a guess), 1 missing file, 2 bad argument.

## Requirements

Python 3 standard library only. No pyarrow/pandas/numpy, no network, read-only.

## Supported PLAIN layout

Each column chunk page: 4-byte little-endian count, then PLAIN values. Codes:
4-byte length + UTF-8 bytes. Times: INT64 milliseconds since midnight, shown
as minutes. Footer descriptors: name + 0x15 0x16 + offset and size as unsigned
little-endian varints (7 bits per byte, high bit = continuation). The
self-test sample uses one-byte values (<128), which decode identically under
the varint reader; larger offsets/sizes are now supported. The self-test
builds exactly this PLAIN layout in memory and checks the NOT_READ path.

## What is untested

This step executed nothing, so no run output is claimed here. The varint
change is untested until the runner runs `python3 self_test.py` in this
folder and writes SELFTEST_OUTPUT.md. No real parquet was opened in this
step. Real files may use dictionary/RLE/compressed pages, multiple row
groups, or thrift footer fields beyond the descriptor scanned here; those
exit 3 NOT_READ. Times are minutes past midnight in the file's own clock;
--bf 75 is the asker's number, not a verified count.
