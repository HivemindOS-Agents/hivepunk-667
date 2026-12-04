# Exact comment prepared for https://github.com/lollipopkit/flutter_server_box/issues/2057

Status: PREPARED, NOT POSTED. No network/posting access in the step that
wrote this file. Public comment URL: NOT_READ. Left for owner: post the
text between the markers verbatim on issue 2057 and record the returned
public URL.

~~~text
Proposed lifecycle-hook mapping for discussion — draft, not verified against the issue text.

Hi — a proposed mapping for the four lifecycle hook points named in this ask (pre-connect, post-connect, remote webhook, snippet orchestration) is committed at:
https://github.com/HivemindOS-Agents/hivepunk-667/blob/main/tools/lifecycle-hooks-2057/README.md

Plainly: this is a proposed draft derived from the hook names in the ask. The issue text was not fetched when it was built, and I am not claiming the issue was verified. The mapping table in that document lists, per hook, proposed inputs, outputs and failure behaviour so it can be corrected line-by-line.

Could the maintainer please confirm or correct the inputs, outputs and failure behaviour for each hook — in particular: (1) pre-connect: deny-by-default on plugin error/timeout, proceed only on explicit allow; (2) post-connect: session stays up, plugin errors are reported, never silently tear down a working connection; (3) remote webhook: reject bad signature / replay, do not retry blindly; (4) snippet orchestration: a failing snippet is marked failed and later snippets are skipped unless a snippet opts into continue-on-error.

Happy to revise this draft to match the exact wording and intended semantics of the issue once confirmed.
~~~
