"""Self-test: imports only json/re/sys plus the tool itself."""
import json
import re
import sys

import hf_mcp_readiness as tool


def check(condition, label):
    print(("ok - " if condition else "FAIL - ") + label)
    return bool(condition)


def main():
    results = []
    results.append(check(tool.normalize_space_id("owner/space") == "owner/space", "plain id"))
    results.append(check(tool.normalize_space_id("https://huggingface.co/spaces/owner/space/") == "owner/space", "url id"))
    results.append(check(tool.normalize_space_id("http://huggingface.co/spaces/owner/space") == "owner/space", "http url"))
    results.append(check(tool.normalize_space_id("not a space") is None, "invalid rejected"))
    results.append(check(tool.normalize_space_id("") is None, "empty rejected"))
    results.append(check(tool.normalize_space_id(123) is None, "non-string rejected"))
    if not re.match(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$", tool.normalize_space_id("a/b") or ""):
        results.append(check(False, "regex sanity"))
    else:
        results.append(check(True, "regex sanity"))
    meta = json.loads('{"id":"owner/space","tags":["mcp-server","gradio"],"sdk":"gradio","runtime":{"hardware":"cpu-basic","stage":"RUNNING"}}')
    probe = json.loads('{"status":200,"reachable":true,"tools":["check"]}')
    full = tool.grade("owner/space", meta, probe)
    results.append(check(full["score"] == 100 and full["grade"] == "READY", "full ready scores 100"))
    results.append(check(full["probe_supplied"] is True, "probe flag"))
    embedded = tool.grade("owner/space", json.loads('{"id":"owner/space","tags":["mcp-server"],"sdk":"docker","runtime":{"hardware":"cpu-basic","stage":"RUNNING"},"probe":{"status":200,"reachable":true,"tools":["x"]}}'))
    results.append(check(embedded["probe_supplied"] is True and embedded["score"] == 100, "embedded probe"))
    no_probe = tool.grade("owner/space", meta)
    results.append(check(no_probe["grade"] == "UNKNOWN" and no_probe["score"] == 100, "no probe is UNKNOWN not READY"))
    weak = tool.grade("owner/space", json.loads('{"tags":[],"sdk":""}'), json.loads('{"status":404,"reachable":false,"tools":[]}'))
    results.append(check(weak["grade"] == "NOT_MCP" and weak["score"] < 40, "weak is NOT_MCP"))
    results.append(check(isinstance(full["checks"], list) and len(full["checks"]) > 5, "checks listed"))
    results.append(check(json.dumps(full) != "", "json serialisable"))
    passed = sum(1 for item in results if item)
    print(str(passed) + "/" + str(len(results)) + " passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
