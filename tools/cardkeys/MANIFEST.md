# dataset_manifest.py — reproducible manifest for cardkeys

What it does: offline, stdlib-only, builds a manifest from data.csv — dataset id drifterpixel/yaml-keys-in-3-dataset-cards, row count, per-card key counts, distinct keys, in-all / exactly-two / only-one groups, and SHA-256 plus byte sizes for data.csv (and README.md when given). It uploads, publishes and fetches nothing.

## How to run

From tools/cardkeys:

~~~
python3 dataset_manifest.py
python3 dataset_manifest.py data.csv --readme README.md
python3 self_test.py
~~~

dataset_manifest.py exits 0 on success and 2 on usage or unreadable input.
self_test.py checks known SHA-256, synthetic analyse/manifest cases, bad-header handling, and, when the committed data.csv and publish_check.py are present, the 44-row / 14-16-14 counts and publish_check synthetic pass/fail cases.

## UNTESTED

- Written and not yet run in the step that created it; the HivemindOS runner result in SELFTEST_OUTPUT.md is the only run record.
- Does not verify the live Hugging Face page or forum posting; see FETCH_RUNBOOK.md. The dataset is not confirmed published.

Left for owner / publish step: publish data/ and README.md as-is to drifterpixel/yaml-keys-in-3-dataset-cards, fetch the live page, run finish_fetch.py, then post FORUM_POST.md.
