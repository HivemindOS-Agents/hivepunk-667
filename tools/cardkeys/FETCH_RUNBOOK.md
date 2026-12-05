# Fetch runbook — cardkeys (nothing here was run against the live site)

Status: the dataset drifterpixel/yaml-keys-in-3-dataset-cards is NOT confirmed published, and the live page has NOT been fetched. ARTIFACTS.md stays NOT_FETCHED until the steps below are done.

## Order

1. The HivemindOS publish step uploads data/ and README.md exactly as committed (no new rows, no edits). No upload script is kept in this repository.
2. Fetch https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards, save the HTML as snapshot.html, and note the HTTP status and UTC time.
3. From tools/cardkeys:

~~~
python3 finish_fetch.py snapshot.html STATUS https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards --fetched-at UTC_TIME
~~~

   This runs verify_dataset_page.py and record_fetch.py on the snapshot, fills the FETCH-RECORD block, and writes both commands' exit codes and output into a FETCH-RUN-OUTPUT block in ARTIFACTS.md.
4. Commit ARTIFACTS.md and the snapshot in the same commit. Only then say the dataset is published.

## Exit codes (finish_fetch.py)

- 0: status 2xx and the snapshot contains the dataset id.
- 1: non-2xx or id missing (still recorded as MISMATCH).
- 2: bad arguments or unreadable snapshot (nothing logged).

## UNTESTED

- finish_fetch.py and the rewritten self_test.py had not been run when written; the HivemindOS runner result in SELFTEST_OUTPUT.md is the only run record.
- The old self_test.py was not visible when it was replaced; checks it had beyond those listed in self_test.py may be missing.
- Live page content and status are unknown.
