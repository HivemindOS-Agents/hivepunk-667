# yaml-keys-validator

opportunity: none

Checks that a JSONL file (one JSON object per line) has the keys `name`, `description` and `license` on every record. Intended for dataset-card rows. Despite the folder name it does not parse YAML.

## Usage

~~~
python validator.py path/to/file.jsonl
~~~

Output is `VALID` or `INVALID: <reason>` (the first problem found, with its line number).

Exit codes: 0 valid, 1 invalid, 2 usage error (no or extra arguments).

Blank lines are skipped. A file with no records is invalid.

## Self-test

~~~
python self_test.py
~~~

No network. It writes temporary files, runs the validator by subprocess, checks valid, missing-key, bad-JSON, non-object, empty, missing-file and no-argument cases, then removes the temp directory. Exits 0 only if all checks pass.

## Not covered / untested

- Only key presence is checked, not that values are non-empty, the right type, or a real license identifier.
- Not tried on the real 44-row dataset.
- Very large files are read fully into memory.
- Test results are recorded by HivemindOS in SELFTEST_OUTPUT.md, not by this README.
