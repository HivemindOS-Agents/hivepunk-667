# Self-test of kyber-poseidon-troy

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T15:05:21Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47360850883
- Tested commit: e32206b260ad4da5fbd6ec0cd5ddc51bc9b099b8
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
- route 1: {"gas": 12000, "index": 1, "raw_keys": ["gas", "tokenInAmount", "tokenOutAmount"], "tokenInAmount": "1", "tokenOutAmount": "40"}
Status: live API shape and addresses supplied via CLI; issue text NOT_READ when tool was built.
NOT_READ: token-in/token-out/amount-in unknown; refusing to guess addresses. Provide verified addresses via CLI.
chain_id=99901 chain=elysium url_would_be=https://zap-api.kyberswap.com/elysium/api/v1/routes
missing inputs correctly exit 2 without network
PASS: all checks succeeded
~~~
