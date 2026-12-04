#!/usr/bin/env python3
"""Self-test for lifecycle_hooks.py. No arguments, no network.
Loads hooks.json via the tool's own loader, checks the four expected
hooks and required fields, and that the rendered table contains each
hook's inputs/outputs/failure behaviour verbatim. Exits 0 only on pass."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_tool():
    spec = importlib.util.spec_from_file_location(
        "lifecycle_hooks", os.path.join(HERE, "lifecycle_hooks.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    tool = load_tool()
    failures = []
    checks = 0
    data = tool.load_manifest()
    checks += 1
    problems = tool.validate(data)
    print("validate() problems:", problems)
    if problems:
        failures.append("validate")
    checks += 1
    names = [h["name"] for h in data["hooks"]]
    ok_names = names == list(tool.EXPECTED)
    print("hook names:", names, "expected:", list(tool.EXPECTED))
    if not ok_names:
        failures.append("names")
    table = tool.render_table(data)
    checks += 1
    ok_table = all(field in table for h in data["hooks"] for field in
                   (h["name"], h["inputs"], h["outputs"], h["failure_behaviour"]))
    print("rendered table contains every field verbatim:", ok_table)
    if not ok_table:
        failures.append("table")
    checks += 1
    bad = {"hooks": [{"name": "pre-connect", "inputs": "", "outputs": "x",
                       "failure_behaviour": "y"}]}
    ok_reject = bool(tool.validate(bad))
    print("incomplete manifest rejected:", ok_reject)
    if not ok_reject:
        failures.append("reject")
    if failures:
        print("FAIL: {}".format(", ".join(failures)))
        return 1
    print("PASS: all {} checks succeeded".format(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
