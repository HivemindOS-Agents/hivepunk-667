# KyberSwap Poseidon / Troy Mint routes on Elysium (opp-667-68)

opportunity: opp-667-68
ask: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2008

Exploratory tool for: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2008
Status: NOT_READ — the issue text was not fetched in the step that built
this tool (no network here), so nothing here is a verified transcription
of the ask. Troy Mint token address and Poseidon hook pool address were
also not known/read; the tool refuses to guess them.

## What it does
`kyber_routes.py` (stdlib only) builds a POST to the KyberSwap routes
endpoint for chain 99901 (Elysium), saves the raw response verbatim to
`out/raw_response.json`, and writes `out/report.md` listing how many
routes returned and their amounts/gas/keys.

## How to run (needs network + verified addresses)
    python3 kyber_routes.py --token-in 0xVERIFIED --token-out 0xVERIFIED --amount-in 1 --hook-address 0xVERIFIED_HOOK --out-dir out
Without token/out/amount it prints NOT_READ and exits 2, making no request.

## Self-test (offline)
    python3 self_test.py
Uses only `sample_response.json`, which is synthetic fixture data created
for testing — it is NOT a real KyberSwap response and must not be cited as one.

## Untested / NOT_READ
- Issue text: NOT_READ.
- Live KyberSwap API shape for Elysium / Uniswap v4 hooks: untested, unconfirmed.
- Troy Mint token and Poseidon hook pool addresses: NOT_READ/unknown.
- No real raw response has been produced or claimed in any file here.
