# Self-test of parquet-close-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T20:30:19Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47196557983
- Tested commit: 6fb653710451f1feba772c514db0798e2e325870
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
                             ~~^
        blob, ("code",), ("time",))
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 154, in analyse
    raise ParseError(
        "decoded {} codes and {} times; encodings may not be PLAIN".format(
            len(codes), len(times)))
close_check.ParseError: decoded 0 codes and 0 times; encodings may not be PLAIN
~~~
