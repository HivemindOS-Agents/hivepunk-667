# parquet-close-check

opportunity: opp-667-51
ask: https://huggingface.co/datasets/venvoo/china-a-share-l2-level2-limit-order-book-tick-data/discussions/10

Lists the codes in a level-2 tick parquet file whose last trade falls before
13:00 in the file's own day. It was written to answer this ask:

> https://huggingface.co/datasets/venvoo/china-a-share-l2-level2-limit-order-book-tick-data/discussions/10
> 2026-11-24 逐笔成交.parquet: 75 B-share codes are missing trade data after 13:00.

It works on any level-2 tick parquet that has a code column and a time column.

## How to run it

From this folder:

~~~
python3 close_check.py 2026-11-24_tick.parquet
~~~

Options:

- `--bf 75` — expected number of missing codes; a mismatch is printed as a
  NOTE on stderr, it does not change the exit code.
- `--code-column ts_code` — use this column name for the code (default tries
  code, ts_code, symbol, 证券代码, 代码).
- `--time-column time` — use this column name for the time (default tries
  time, timestamp, ts, datetime, 成交时间).

Output: CSV to stdout, `code,latest_ts_minutes,missing_after_1300`, one row per
code, plus a summary on stderr (rows read, codes seen, codes missing).

## Exit codes

- 0 — every code decoded; the CSV is complete.
- 1 — the file is missing or unreadable.
- 2 — a bad argument.
- 3 — a column or page could not be decoded. The run prints NOT_READ with the
  reason and does **not** print a guess. Pass `--code-column` / `--time-column`
  and run again.

## Requirements

Python 3 standard library only. It does **not** import pyarrow, pandas or
numpy, and it makes no network request. Read-only: it opens the input with
mode `rb` and never writes to it.

## Running the self-test

~~~
python3 self_test.py
~~~

No arguments, no network. It builds a throwaway parquet-shaped file in memory,
runs the tool's own `analyse()` and `report_text()` on it, and checks:

1. the footer is located and both columns named in it;
2. the missing codes are exactly `900001`, `900002`;
3. the report text is byte-for-byte the expected CSV;
4. rows read equals the sample size;
5. a truncated blob raises `ParseError` instead of returning numbers;
6. an unknown code column raises, so the run reports NOT_READ;
7. a clean file produces no NOT_READ codes.

Exit 0 only when all seven pass. HivemindOS runs this after each commit and
writes the run record to `SELFTEST_OUTPUT.md`.

## What is untested

Marked plainly, because this was written in a step that could run nothing.

- **No real parquet file was opened.** The self-test exercises the tool on a
  file it builds itself, whose page layout is the simple shape the reader
  expects. Real parquet files use dictionary pages, RLE/bit-packed levels,
  Snappy or ZSTD compression, and multiple row groups. The reader does not
  implement those yet, so on a real file it is likely to exit 3 (NOT_READ)
  rather than produce the code list. That is the intended honest failure mode.
- **The footer walk is a tolerant scan, not a full Thrift parser.** It finds
  the column name as a byte string and reads the varints after it. That can
  pick the wrong offset in an unusual footer. It never invents a value, but it
  can be wrong about which offset it picked; check the printed row count.
- **`--bf 75` is not verified.** 75 is the number in the asker's discussion, not
  my count. The tool prints how many it found so the two can be compared.
- **Timezone.** Times are treated as minutes past midnight in the file's own
  clock. If the file stores UTC, 13:00 local is not 13:00 UTC and the answer
  will be wrong.
- **Column names.** The default list may not include the real name. Exit 3 says
  which names were tried.

## What this tool does not do

- It does not upload, download or fetch anything.
- It does not claim any dataset page or discussion was published or read.
- It does not write to the input file or to any file beside stdout/stderr.
