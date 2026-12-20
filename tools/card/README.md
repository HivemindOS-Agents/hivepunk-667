# card — dataset-card pack/validate tool

opportunity: none

What it does: validates a 44-row dataset file (CSV, JSONL or JSON) for the
yaml-keys-in-3-dataset-cards dataset, checks required columns
`id, title, source, yaml_keys`, unique ids and exact row count, hashes the
data file and README.md (read-only, never modified), and writes
`manifest.json` and `ARTIFACTS.md` (row count, hashes, live URL field).
It does not upload or publish anything.

How to run:

    python3 pack.py <data.csv|data.jsonl|data.json> README.md --expected 44 --out .
    python3 pack.py <data> README.md --live-url https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards

Self-test (no arguments, no network):

    python3 self_test.py

Untested / not confirmed: the original 44-row data and README were not
present in this step's inputs, so validation against the real files is
untested; the live Hugging Face page was not fetched here, so no live URL
is recorded. Publishing is done by the owner's Hugging Face publish play,
not by this tool.
