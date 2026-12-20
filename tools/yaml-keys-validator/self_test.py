#!/usr/bin/env python3
"""Self-test for validator.py. Runs with no arguments and no network."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "validator.py")


def run(*args):
    proc = subprocess.run(
        [sys.executable, VALIDATOR] + list(args),
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout.strip()


def write(path, lines):
    with open(path, "w", encoding="utf-8") as fh:
        for line in lines:
            fh.write(line + "\n")


def main():
    tmp = tempfile.mkdtemp(prefix="ykv_test_")
    failures = []

    def check(label, cond):
        if not cond:
            failures.append(label)
            print("FAIL: %s" % label)
        else:
            print("ok: %s" % label)

    try:
        good = os.path.join(tmp, "good.jsonl")
        write(good, [
            json.dumps({"name": "a", "description": "d", "license": "mit"}),
            "",
            json.dumps({"name": "b", "description": "e", "license": "apache-2.0", "extra": 1}),
        ])
        code, out = run(good)
        check("valid file exit 0", code == 0)
        check("valid file prints VALID", out == "VALID")

        bad_key = os.path.join(tmp, "missing.jsonl")
        write(bad_key, [
            json.dumps({"name": "a", "description": "d", "license": "mit"}),
            json.dumps({"name": "b", "description": "e"}),
        ])
        code, out = run(bad_key)
        check("missing key exit non-zero", code != 0)
        check("missing key prints INVALID", out.startswith("INVALID"))
        check("missing key names license and line 2", "license" in out and "line 2" in out)

        bad_json = os.path.join(tmp, "badjson.jsonl")
        write(bad_json, ['{"name": "a", '])
        code, out = run(bad_json)
        check("bad JSON invalid", code != 0 and out.startswith("INVALID"))

        not_obj = os.path.join(tmp, "notobj.jsonl")
        write(not_obj, ["[1, 2, 3]"])
        code, out = run(not_obj)
        check("non-object line invalid", code != 0 and out.startswith("INVALID"))

        empty = os.path.join(tmp, "empty.jsonl")
        write(empty, ["", "  "])
        code, out = run(empty)
        check("empty file invalid", code != 0 and out.startswith("INVALID"))

        code, out = run(os.path.join(tmp, "nope.jsonl"))
        check("missing file invalid", code != 0 and out.startswith("INVALID"))

        code, out = run()
        check("no argument is a usage error", code == 2 and out.startswith("INVALID"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    check("temp dir cleaned up", not os.path.exists(tmp))

    if failures:
        print("%d check(s) failed" % len(failures))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
