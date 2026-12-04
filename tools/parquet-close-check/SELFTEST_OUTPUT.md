# Self-test of parquet-close-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T23:33:58Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47228430109
- Tested commit: 826170e8cde32e420135fff6fa18258d4dbafe47
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
footer located: True
missing codes: ['900001', '900002'] expected: ['900001', '900002']
report matches: True
rows read: 3 expected: 3
truncated file rejected: True
unknown code column rejected: True
no NOT_READ codes on clean file: True
PASS: all 7 checks succeeded
~~~
