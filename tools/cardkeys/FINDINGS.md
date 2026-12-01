# FINDINGS — keys_overlap.csv

One page. Input: `keys_overlap.csv` in this folder, produced by `keys_overlap.py`
from the committed `data.csv` (44 rows, three cards: **imdb**, **nyu-mll/glue**,
**squad**).

## Headline

- **16 distinct top-level keys** across the three cards.
- **14 keys appear in all three cards.**
- **0 keys appear in exactly two cards** — there is no partial overlap.
- **2 keys appear in only one card, both nyu-mll/glue:** `config_names`, `tags`.
- Per-card key counts: **imdb 14, nyu-mll/glue 16, squad 14**.

## The 14 keys in all three cards

| key | card_count | cards |
|---|---|---|
| builder | 3 | imdb; nyu-mll/glue; squad |
| citation | 3 | imdb; nyu-mll/glue; squad |
| config | 3 | imdb; nyu-mll/glue; squad |
| configs | 3 | imdb; nyu-mll/glue; squad |
| data_files | 3 | imdb; nyu-mll/glue; squad |
| dataset_info | 3 | imdb; nyu-mll/glue; squad |
| dataset_size | 3 | imdb; nyu-mll/glue; squad |
| description | 3 | imdb; nyu-mll/glue; squad |
| download_size | 3 | imdb; nyu-mll/glue; squad |
| features | 3 | imdb; nyu-mll/glue; squad |
| homepage | 3 | imdb; nyu-mll/glue; squad |
| license | 3 | imdb; nyu-mll/glue; squad |
| splits | 3 | imdb; nyu-mll/glue; squad |
| supervised_keys | 3 | imdb; nyu-mll/glue; squad |

## The 2 keys unique to nyu-mll/glue

| key | card_count | cards |
|---|---|---|
| config_names | 1 | nyu-mll/glue |
| tags | 1 | nyu-mll/glue |

nyu-mll/glue is the only one of the three cards that declares extra top-level
keys: 16 = the 14 shared keys plus these 2. imdb and squad carry exactly the
shared 14.

## Arithmetic cross-checks

- Rows in `data.csv`: 14 + 16 + 14 = **44**.
- Distinct keys: 14 (in all) + 0 (in exactly two) + 2 (in only one) = **16**.
- `keys_overlap.csv` holds 16 data rows plus the header `key,card_count,cards`.

## What is not checked

- **No run output is attached to this page.** I could not execute anything, so
  nothing here is confirmed by execution. `SELFTEST_OUTPUT.md` is written by the
  HivemindOS runner when it runs `python3 self_test.py` in this folder; until
  that file shows a run, every number above is a hand read of the committed
  CSVs and the self-test is **untested**.
- Note on the folder's earlier `README.md`: the `PASS` block quoted there was
  typed by an earlier step, not captured from a run. Treat `SELFTEST_OUTPUT.md`
  as the only run record.
- Keys only: no key's meaning, type or value was checked, only the top-level key
  names copied verbatim from each card's raw README as recorded in `source_url`.
- The three source READMEs were **not re-read** in this step; the key lists are
  as committed in `data.csv`.
- Three cards only. This is not a survey of Hugging Face dataset cards.
- No claim is made that any dataset has been published; no upload was performed.

## How to reproduce

From this folder:

~~~
python3 keys_overlap.py
python3 self_test.py
~~~

The first prints the per-card counts and the three groups and rewrites
`keys_overlap.csv`; the second re-checks these same numbers and exits 0 only if
all checks pass.
