#!/usr/bin/env python3
"""Query KyberSwap route API for Poseidon/Troy Mint on Elysium (chain 99901).

Stdlib only. By default performs NO network access: without --token-in,
--token-out and --amount-in it prints usage/NOT_READ and exits 2.
With those arguments it POSTs JSON to the configured KyberSwap base URL,
saves the raw response verbatim, and writes report.md listing routes.

The live API shape, Troy Mint token address and Poseidon hook pool address
were NOT_READ when this was written; see README.md. Do not treat defaults
as verified addresses.

Usage:
  python3 kyber_routes.py --token-in 0x... --token-out 0x... --amount-in 1
  python3 kyber_routes.py --token-in 0x... --token-out 0x... --amount-in 1 --api-base https://zap-api.kyberswap.com/elysium/api/v1 --out-dir out
Exit codes: 0 ok, 2 missing/unknown inputs (no network), 3 network/API failure.
"""
import argparse, json, os, sys, urllib.request, urllib.error
CHAIN_ID = 99901
CHAIN_SLUG = "elysium"
DEFAULT_API_BASE = "https://zap-api.kyberswap.com/elysium/api/v1"

def build_url(api_base):
    return api_base.rstrip("/") + "/routes"

def build_payload(token_in, token_out, amount_in, hook_address=None):
    payload = {"chainId": CHAIN_ID, "tokenIn": token_in, "tokenOut": token_out, "amountIn": str(amount_in)}
    if hook_address:
        payload["hookAddress"] = hook_address
    return payload

def parse_routes(data):
    """Return list of route summaries from a KyberSwap-style response dict."""
    routes = []
    if not isinstance(data, dict):
        return routes
    raw = data.get("data") or data.get("routes") or []
    if isinstance(raw, dict):
        raw = raw.get("routes") or raw.get("route") or []
    if not isinstance(raw, list):
        return routes
    for i, r in enumerate(raw):
        if isinstance(r, dict):
            routes.append({"index": i, "tokenInAmount": r.get("tokenInAmount") or r.get("amountIn"), "tokenOutAmount": r.get("tokenOutAmount") or r.get("amountOut"), "gas": r.get("gas"), "raw_keys": sorted(r.keys())})
        else:
            routes.append({"index": i, "value": str(r)})
    return routes

def render_report(chain_id, payload, routes, raw_text):
    lines = ["# KyberSwap routes report (opp-667-68)", "", f"chain_id: {chain_id}", f"request: {json.dumps(payload, sort_keys=True)}", f"routes_returned: {len(routes)}", ""]
    if not routes:
        lines.append("No routes returned. Raw response saved alongside this report; inspect it before concluding there is no route.")
    for r in routes:
        lines.append(f"- route {r['index']}: {json.dumps(r, sort_keys=True)}")
    lines += ["", "Status: live API shape and addresses supplied via CLI; issue text NOT_READ when tool was built.", ""]
    return "\n".join(lines)

def fetch_json(url, payload, timeout=20):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "Accept": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")

def main(argv=None):
    p = argparse.ArgumentParser(description="KyberSwap routes for Elysium 99901")
    p.add_argument("--token-in", default=None, help="Troy Mint token address (required, NOT guessed)")
    p.add_argument("--token-out", default=None, help="Output token address (required, NOT guessed)")
    p.add_argument("--amount-in", default=None, help="Amount in, smallest units or human amount as string (required)")
    p.add_argument("--hook-address", default=None, help="Poseidon hook/pool address if known")
    p.add_argument("--api-base", default=DEFAULT_API_BASE)
    p.add_argument("--out-dir", default="out")
    p.add_argument("--timeout", type=int, default=20)
    a = p.parse_args(argv)
    if not a.token_in or not a.token_out or not a.amount_in:
        print("NOT_READ: token-in/token-out/amount-in unknown; refusing to guess addresses. Provide verified addresses via CLI.")
        print(f"chain_id={CHAIN_ID} chain={CHAIN_SLUG} url_would_be={build_url(a.api_base)}")
        return 2
    payload = build_payload(a.token_in, a.token_out, a.amount_in, a.hook_address)
    url = build_url(a.api_base)
    try:
        status, raw_text = fetch_json(url, payload, a.timeout)
    except Exception as e:
        print(f"FAIL: network/API error: {e}")
        return 3
    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "raw_response.json"), "w", encoding="utf-8") as f:
        f.write(raw_text)
    try:
        data = json.loads(raw_text)
    except ValueError:
        data = {}
    routes = parse_routes(data)
    report = render_report(CHAIN_ID, payload, routes, raw_text)
    with open(os.path.join(a.out_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write(report)
    print(f"status={status} routes={len(routes)} saved_to={a.out_dir}")
    print(report)
    return 0

if __name__ == "__main__":
    sys.exit(main())
