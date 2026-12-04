#!/usr/bin/env python3
"""Offline self-test for kyber_routes.py. No network, no arguments."""
import importlib.util, json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def load():
    spec = importlib.util.spec_from_file_location("kyber_routes", os.path.join(HERE, "kyber_routes.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def main():
    m = load(); fails = []
    url = m.build_url(m.DEFAULT_API_BASE)
    print("url:", url)
    if not url.endswith("/routes") or "elysium" not in url: fails.append("url")
    payload = m.build_payload("0xAAA", "0xBBB", "1", "0xHOOK")
    if payload != {"chainId": 99901, "tokenIn": "0xAAA", "tokenOut": "0xBBB", "amountIn": "1", "hookAddress": "0xHOOK"}: fails.append("payload")
    print("payload:", payload)
    with open(os.path.join(HERE, "sample_response.json"), encoding="utf-8") as f: sample = json.load(f)
    routes = m.parse_routes(sample)
    print("routes from synthetic sample:", routes)
    if len(routes) != 2: fails.append("parse_count")
    if routes[0].get("tokenOutAmount") != "42": fails.append("parse_field")
    report = m.render_report(99901, payload, routes, "synthetic")
    if "routes_returned: 2" not in report or "route 0" not in report: fails.append("report")
    print(report)
    if m.parse_routes({}) != []: fails.append("empty")
    if m.main([]) != 2: fails.append("missing_inputs_exit2")
    else: print("missing inputs correctly exit 2 without network")
    if fails:
        print("FAIL:", ",".join(fails)); return 1
    print("PASS: all checks succeeded"); return 0
if __name__ == "__main__":
    sys.exit(main())
