#!/usr/bin/env python3
"""Validate a JSONL file: every non-blank line must be a JSON object
with the keys 'name', 'description' and 'license'.

Usage: python validator.py FILE.jsonl
Prints 'VALID' or 'INVALID: <reason>'.
Exit codes: 0 valid, 1 invalid, 2 usage error.
"""
import json
import sys

REQUIRED = ("name", "description", "license")


def validate(path):
    """Return None if valid, else a reason string."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        return "cannot read file: %s" % exc
    except UnicodeDecodeError as exc:
        return "file is not valid UTF-8: %s" % exc

    records = 0
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except ValueError as exc:
            return "line %d is not valid JSON (%s)" % (number, exc)
        if not isinstance(obj, dict):
            return "line %d is not a JSON object" % number
        missing = [key for key in REQUIRED if key not in obj]
        if missing:
            return "line %d is missing key(s): %s" % (number, ", ".join(missing))
        records += 1

    if records == 0:
        return "file has no records"
    return None


def main(argv):
    if len(argv) != 2:
        print("INVALID: usage: validator.py FILE.jsonl")
        return 2
    reason = validate(argv[1])
    if reason is None:
        print("VALID")
        return 0
    print("INVALID: %s" % reason)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
