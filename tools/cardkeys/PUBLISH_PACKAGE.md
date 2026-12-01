# Publish package — cardkeys (handover, not an upload)

This step published nothing. Publishing is HivemindOS's step; no upload
script, token step or CLI command for Hugging Face is included here.
This file is the exact handover so the publish step carries the right
files unchanged and can verify them afterwards.

## Target (keep the title stable)

- Dataset id: drifterpixel/yaml-keys-in-3-dataset-cards
- Page: https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards
- Re-publishing under the same title updates the dataset in place.

## Files to publish as-is (3 only)

| file | content |
|---|---|
| data.csv | 44 data rows + header dataset,source_url,key_order,key,read_status |
| keys_overlap.csv | 16 data rows + header key,card_count,cards |
| README.md | dataset card text in this folder |

Everything else in this folder (self_test.py, check_live.py, keys_overlap.py,
FINDINGS.md, UPDATE_PLAN.md, ARTIFACTS.md, NOTE.md, POST.md, FORUM_POST.md,
this file) is repository tooling and does not go up.

Local cross-check before publishing: 14 + 16 + 14 = 44 rows in data.csv;
14 keys in all three cards + 0 in exactly two + 2 in only one = 16 distinct
keys in keys_overlap.csv (config_names, tags unique to nyu-mll/glue).

## After publishing — verification (needs network, owner/runner)

From this folder:

    python3 check_live.py

One GET per link (page, data.csv, README.md), prints HTTP status, live size,
local size and verdict match/MISMATCH. Exit 0 only when the page and both
files answer 2xx and both live sizes equal the local files.

    python3 self_test.py

Stdlib only, no network. Exit 0 only when every check passes; the runner
writes the run record to SELFTEST_OUTPUT.md. Do not transcribe a pass line
by hand into any file.

## Status record — what could not be confirmed in this step

- Live dataset page status: NOT fetched in this step (no network here).
  Recorded as NOT_READ, not as 200 and not as 404.
- Live sizes of data.csv, keys_overlap.csv, README.md: NOT_READ.
- That the dataset exists live: cannot confirm from here.
- Self-test: last runner result on record for this folder is the passed
  run of 2026-12-01 18:02 UTC (HivemindOS runner, exit 0). No new run was
  executed in this step, so no new output is claimed here.
- Until check_live.py exits 0 after the publish and its printed lines are
  recorded with the UTC time, the live dataset is unverified.

## If verification disagrees

- MISMATCH: re-publish the same 3 files under the same title, rerun checks.
- 404 on a file: upload did not land; check the dataset id spelling.
- Page 2xx but files 404: dataset exists without those files; re-publish.
