# Self-test of parquet-close-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-04T03:41:25Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47261003600
- Tested commit: f1fb368514572fcc75467dc6b77d7361f3c66233
- Verified by: runner
- Check from: base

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
