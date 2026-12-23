"""Offline Hugging Face Space MCP-readiness checker (no network).

Grades a Space from supplied JSON metadata plus an optional supplied
/mcp probe result. It never fetches anything.

A missing, null or empty probe means the /mcp endpoint was not
actually checked, so the grade is UNKNOWN (never READY) and the
score is not renormalised: probe points simply stay un-earned, so
an otherwise perfect Space without a probe scores 75/100 rather
than 100/100. Uncertainty is visible in the score, not hidden.
"""
import argparse
import json
import re
import sys

SPACE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\/[A-Za-z0-9][A-Za-z0-9._-]*$")
SPACE_URL_RE = re.compile(
    r"^https?://(?:www\.)?huggingface\.co/spaces/"
    r"([A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*)/?$",
    re.IGNORECASE,
)
KNOWN_SDKS = {"gradio", "streamlit", "docker", "static", "react", "svelte", "nextjs", "fastapi", "flask", "mcp", "mcp-server"}
TOTAL_POINTS = 100


def normalize_space_id(value):
    """Return canonical owner/name or None if invalid."""
    if not isinstance(value, str):
        return None
    text = value.strip()
    match = SPACE_URL_RE.match(text)
    if match:
        text = match.group(1)
    if not SPACE_ID_RE.match(text):
        return None
    return text


def _as_list(value):
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str):
        return [value]
    return []


def _tags(metadata):
    tags = []
    for key in ("tags", "Tags"):
        tags.extend(_as_list(metadata.get(key)))
    card = metadata.get("cardData")
    if isinstance(card, dict):
        tags.extend(_as_list(card.get("tags")))
    return [tag.strip().lower() for tag in tags if tag.strip()]


def _sdk(metadata):
    for key in ("sdk", "SDK", "sdk_name"):
        value = metadata.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().lower()
    runtime = metadata.get("runtime")
    if isinstance(runtime, dict):
        for key in ("sdk", "sdk_name"):
            value = runtime.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip().lower()
    return ""


def _runtime_info(metadata):
    runtime = metadata.get("runtime")
    if isinstance(runtime, dict):
        return runtime
    return {}


def _probe(metadata, probe):
    """Return a non-empty probe dict, else None.

    Absent, null (None) and empty ({}) probes -- passed directly or
    embedded in metadata -- all count as "not probed", so a Space
    can never be READY on the basis of an empty probe result.
    """
    if isinstance(probe, dict) and probe:
        return probe
    if isinstance(probe, dict) and not probe:
        return None
    for key in ("probe", "mcp_probe", "mcp", "endpoint_probe"):
        value = metadata.get(key)
        if isinstance(value, dict) and value:
            return value
    return None


def grade(space_id, metadata, probe=None):
    """Grade readiness. metadata/probe are dicts; probe may be None.

    Without a (non-empty) probe the grade is UNKNOWN and the score
    is the raw earned points out of 100: the 25 probe-related
    points are never renormalised, so a missing probe caps an
    otherwise perfect Space at 75 and below the READY threshold.
    """
    if not isinstance(metadata, dict):
        metadata = {}
    canonical = normalize_space_id(space_id)
    if canonical is None:
        for key in ("id", "space_id", "name"):
            canonical = normalize_space_id(metadata.get(key))
            if canonical:
                break
    tags = _tags(metadata)
    sdk = _sdk(metadata)
    runtime = _runtime_info(metadata)
    probe_data = _probe(metadata, probe)
    checks = []

    def add(name, ok, points, detail):
        checks.append({"name": name, "ok": bool(ok), "points": int(points) if ok else 0, "max_points": int(points), "detail": detail})

    add("space_id_valid", canonical is not None, 10, canonical or "invalid Space ID/URL")
    add("mcp_server_tag", "mcp-server" in tags, 25, "tags=" + ",".join(tags) if tags else "no tags")
    add("sdk_present", bool(sdk), 15, sdk or "missing sdk")
    add("sdk_recognised", sdk in KNOWN_SDKS, 10, sdk or "unknown sdk")
    hardware = runtime.get("hardware") if isinstance(runtime, dict) else metadata.get("hardware")
    stage = runtime.get("stage") if isinstance(runtime, dict) else metadata.get("stage")
    add("runtime_hardware", bool(hardware), 10, str(hardware) if hardware else "missing runtime.hardware")
    add("runtime_stage", bool(stage), 5, str(stage) if stage else "missing runtime.stage")
    add("probe_supplied", probe_data is not None, 5, "probe supplied" if probe_data is not None else "no probe supplied (not probed live)")
    if probe_data is not None:
        status = probe_data.get("status")
        if not isinstance(status, int):
            status = probe_data.get("http_status")
        add("probe_http_200", status == 200, 10, "status=" + str(status))
        reachable = probe_data.get("reachable")
        if reachable is None:
            reachable = probe_data.get("ok", status == 200)
        add("probe_reachable", reachable is True, 5, "reachable=" + str(reachable))
        tools = probe_data.get("tools")
        if not isinstance(tools, list):
            tools = probe_data.get("tool_names", [])
        tool_count = len(tools) if isinstance(tools, list) else 0
        add("probe_tools_listed", tool_count > 0, 5, str(tool_count) + " tools")
    earned = sum(c["points"] for c in checks)
    # Score is earned points out of a fixed 100. When there is no
    # probe, possible is 80 and the missing 20 probe points plus
    # the 5 probe_supplied points stay un-earned -- deliberately
    # not renormalised, so uncertainty lowers the score.
    possible = sum(c["max_points"] for c in checks)
    score = int(earned)
    if probe_data is None:
        grade_label = "UNKNOWN"
    elif score >= 85:
        grade_label = "READY"
    elif score >= 65:
        grade_label = "LIKELY_READY"
    elif score >= 40:
        grade_label = "NOT_READY"
    else:
        grade_label = "NOT_MCP"
    return {"space_id": canonical, "score": score, "grade": grade_label, "earned": earned, "possible": possible, "total_points": TOTAL_POINTS, "sdk": sdk, "tags": tags, "probe_supplied": probe_data is not None, "checks": checks}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline MCP-readiness grader for a Hugging Face Space.")
    parser.add_argument("space_id", help="Space ID (owner/name) or https://huggingface.co/spaces/owner/name URL")
    parser.add_argument("--metadata", required=True, help="JSON file with Space metadata")
    parser.add_argument("--probe", required=False, default="", help="Optional JSON file with supplied /mcp probe result")
    args = parser.parse_args(argv)
    try:
        with open(args.metadata, "r", encoding="utf-8") as handle:
            metadata = json.load(handle)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": "cannot read metadata: " + str(exc)}), file=sys.stderr)
        return 2
    probe = None
    if args.probe:
        try:
            with open(args.probe, "r", encoding="utf-8") as handle:
                probe = json.load(handle)
        except (OSError, ValueError) as exc:
            print(json.dumps({"error": "cannot read probe: " + str(exc)}), file=sys.stderr)
            return 2
    result = grade(args.space_id, metadata, probe)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["space_id"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
