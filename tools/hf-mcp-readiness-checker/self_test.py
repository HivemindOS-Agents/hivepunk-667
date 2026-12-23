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
    # Missing probe: UNKNOWN, never READY, and score reflects uncertainty
    # (probe points are not renormalised away, so an otherwise perfect
    # Space without a probe scores 75, not 100).
    no_probe = tool.grade("owner/space", meta)
    results.append(check(no_probe["grade"] == "UNKNOWN" and no_probe["grade"] != "READY", "no probe is UNKNOWN not READY"))
    results.append(check(no_probe["score"] == 75 and no_probe["score"] < 85, "no probe score reflects uncertainty (75 not 100)"))
    results.append(check(no_probe["probe_supplied"] is False, "no probe flag false"))
    # Empty / null probe in every form is also UNKNOWN, never READY.
    empty_arg = tool.grade("owner/space", meta, {})
    results.append(check(empty_arg["grade"] == "UNKNOWN" and empty_arg["probe_supplied"] is False and empty_arg["score"] < 85, "empty dict probe arg is UNKNOWN"))
    null_arg = tool.grade("owner/space", meta, None)
    results.append(check(null_arg["grade"] == "UNKNOWN" and null_arg["score"] < 85, "null probe arg is UNKNOWN"))
    null_field = tool.grade("owner/space", json.loads('{"tags":["mcp-server"],"sdk":"gradio","runtime":{"hardware":"cpu-basic","stage":"RUNNING"},"probe":null}'))
    results.append(check(null_field["grade"] == "UNKNOWN" and null_field["probe_supplied"] is False, "null embedded probe is UNKNOWN"))
    empty_field = tool.grade("owner/space", json.loads('{"tags":["mcp-server"],"sdk":"gradio","runtime":{"hardware":"cpu-basic","stage":"RUNNING"},"probe":{}}'))
    results.append(check(empty_field["grade"] == "UNKNOWN" and empty_field["probe_supplied"] is False, "empty embedded probe is UNKNOWN"))
    results.append(check(tool.grade("owner/space", meta, {})["grade"] != "READY", "empty probe never READY"))
    weak = tool.grade("owner/space", json.loads('{"tags":[],"sdk":""}'), json.loads('{"status":404,"reachable":false,"tools":[]}'))
    results.append(check(weak["grade"] == "NOT_MCP" and weak["score"] < 40, "weak is NOT_MCP"))
    results.append(check(isinstance(full["checks"], list) and len(full["checks"]) > 5, "checks listed"))
    results.append(check(json.dumps(full) != "", "json serialisable"))
    passed = sum(1 for item in results if item)
    print(str(passed) + "/" + str(len(results)) + " passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
