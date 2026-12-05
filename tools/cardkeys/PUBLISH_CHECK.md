# publish_check.py — pre-publish check for cardkeys

What it does: verifies, offline and with no network, that the finished dataset is ready for the HivemindOS publish step. It checks data.csv has exactly 44 rows across imdb, nyu-mll/glue and squad, every row has a non-empty read_status, and FORUM_POST.md names the intended dataset URL and says 44 rows. It uploads nothing, publishes nothing, and fetches nothing.

## How to run

From tools/cardkeys:

~~~
python3 publish_check.py
python3 self_test.py
~~~

publish_check.py exits 0 on pass, 1 on a failed check, 2 on bad usage or unreadable input. self_test.py imports this module and keys_overlap.py, checks synthetic pass/fail cases, and verifies the committed data.csv counts (14/16/14, 16 distinct keys).

## UNTESTED

- Not run in the step that wrote it; the HivemindOS runner result in SELFTEST_OUTPUT.md is the only run record.
- Does not verify the live Hugging Face page, byte sizes, or forum posting; see FETCH_RUNBOOK.md for the fetch/verify steps after publishing.

Left for owner / publish step: publish data/ and README.md as-is to drifterpixel/yaml-keys-in-3-dataset-cards, fetch the live page, run finish_fetch.py, then post FORUM_POST.md.
