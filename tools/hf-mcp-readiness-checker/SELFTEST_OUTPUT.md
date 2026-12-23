# Self-test of hf-mcp-readiness-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-23T12:32:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/51332916527
- Tested commit: 670a9bb3a2beec550c91afb82e46b2313c67b198
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok - null probe arg is UNKNOWN
ok - null embedded probe is UNKNOWN
ok - empty embedded probe is UNKNOWN
ok - empty probe never READY
ok - weak is NOT_MCP
ok - checks listed
ok - json serialisable
21/21 passed
~~~
