# parquet-close-check

Lists codes in a level-2 tick parquet whose last trade is before 13:00.
Ask: https://huggingface.co/datasets/venvoo/china-a-share-l2-level2-limit-order-book-tick-data/discussions/10

## How to run

~~~
python3 close_check.py 2026-11-24_tick.parquet
python3 self_test.py
~~~

Options: --bf N, --code-column NAME, --time-column NAME. Output CSV to stdout
(code,latest_ts_minutes,missing_after_1300), summary to stderr. Exit 0 complete,
3 NOT_READ (never a guess), 1 missing file, 2 bad argument.

## Requirements

Python 3 standard library only. No pyarrow/pandas/numpy, no network, read-only.

## Supported PLAIN layout

Each column chunk page: 4-byte little-endian count, then PLAIN values. Codes:
4-byte length + UTF-8 bytes. Times: INT64 milliseconds since midnight, shown
as minutes. Footer descriptors used by the sample: name + 0x15 0x16 + one-byte
offset + one-byte size. The self-test builds exactly this layout in memory.

## What is untested

No real parquet was opened in the step that wrote this fix, and no run output
is claimed here. Real files may use dictionary/RLE/compressed pages, multiple
row groups, or larger footer varints; those exit 3 NOT_READ. The HivemindOS
runner run recorded in SELFTEST_OUTPUT.md is the only run record. Times are
minutes past midnight in the file's own clock; --bf 75 is the asker's number,
not a verified count.
