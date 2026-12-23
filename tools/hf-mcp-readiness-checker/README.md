# hf-mcp-readiness-checker

opportunity: none

Offline grader: does a Hugging Face Space look ready to serve as an MCP server?

## Usage

```
python3 hf_mcp_readiness.py owner/space --metadata metadata.json
python3 hf_mcp_readiness.py https://huggingface.co/spaces/owner/space --metadata metadata.json --probe probe.json
```

- `metadata.json`: Space metadata as a JSON object, e.g. HF API shape `{"id":"owner/space","tags":["mcp-server"],"sdk":"gradio","runtime":{"hardware":"cpu-basic","stage":"RUNNING"}}`. A `probe`/`mcp_probe` object may also be embedded here.
- `probe.json`: optional supplied `/mcp` probe result, e.g. `{"status":200,"reachable":true,"tools":["check"]}`. You supply it; the tool never fetches it.

Output is JSON: `space_id`, `score` (0-100), `grade`, `checks[]`. Grades: `READY` (>=85 with probe), `LIKELY_READY` (>=65), `NOT_READY` (>=40), `NOT_MCP` (<40), `UNKNOWN` (no probe supplied - never claims READY without a probe).

## Missing / empty probe

A missing, `null`, or empty (`{}`) probe - passed directly or embedded in metadata - is treated as "not probed": grade `UNKNOWN` (never `READY`), `probe_supplied: false`, and the score is the raw earned points out of 100 with no renormalisation. An otherwise perfect Space with no probe therefore scores 75, not 100, so the uncertainty is visible in the score.

## Checks

Space ID/URL validity, `mcp-server` tag, SDK present/recognised, `runtime.hardware`, `runtime.stage`, probe supplied, probe HTTP 200, reachable, tools listed.

## What is untested

Live probing is **untested / not implemented**: this tool makes no network calls, does not query Hugging Face, and does not call `/mcp`. Probe results must be supplied by the caller. Metadata shapes beyond the documented fields are best-effort. Run `python3 self_test.py` for offline checks.
