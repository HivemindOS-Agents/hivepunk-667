#!/usr/bin/env python3
"""Validate and render the lifecycle-hooks manifest (hooks.json).

Stdlib only, no network, no arguments. Exit 0 only when every hook has
non-empty name, inputs, outputs and failure_behaviour. UNTESTED: written in
a step that could run nothing; see README.md.
"""

import json
import os
import sys

REQUIRED = ("name", "inputs", "outputs", "failure_behaviour")
EXPECTED = ("pre-connect", "post-connect", "remote webhook", "snippet orchestration")


def folder():
    return os.path.dirname(os.path.abspath(__file__))


def load_manifest(path=None):
    path = path or os.path.join(folder(), "hooks.json")
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("hooks"), list):
        raise ValueError("manifest must be an object with a hooks list")
    return data


def validate(data):
    """Return a list of problems; empty means the manifest is complete."""
    problems = []
    names = [h.get("name") for h in data["hooks"] if isinstance(h, dict)]
    if names != list(EXPECTED):
        problems.append("hook names/order mismatch: {!r}".format(names))
    for hook in data["hooks"]:
        if not isinstance(hook, dict):
            problems.append("hook entry is not an object: {!r}".format(hook))
            continue
        for field in REQUIRED:
            value = hook.get(field)
            if not isinstance(value, str) or not value.strip():
                problems.append("hook {!r}: missing/empty {}".format(hook.get("name"), field))
    return problems


def render_table(data):
    lines = ["| Hook | Inputs | Outputs | Failure behaviour |",
             "|---|---|---|---|"]
    for hook in data["hooks"]:
        lines.append("| {} | {} | {} | {} |".format(
            hook["name"], hook["inputs"], hook["outputs"], hook["failure_behaviour"]))
    return "\n".join(lines)


def main():
    try:
        data = load_manifest()
    except (OSError, ValueError) as error:
        print("FAIL: {}".format(error))
        return 1
    problems = validate(data)
    if problems:
        for problem in problems:
            print("FAIL: {}".format(problem))
        return 1
    print(render_table(data))
    print("PASS: {} hooks validated".format(len(data["hooks"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
