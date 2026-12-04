# RFC Plugin System: Lifecycle Event Hooks — draft mapping (opp-667-65)

opportunity: opp-667-65
ask: https://github.com/lollipopkit/flutter_server_box/issues/2057

Status: Draft derived from the hook names in the ask. The linked issue
https://github.com/lollipopkit/flutter_server_box/issues/2057 was NOT fetched
in this step (no network here), so nothing below is a verified transcription
of that issue. Reconcile against the issue text before treating this as the RFC.

## What this folder is

A short document set mapping the proposed lifecycle hook points:

1. pre-connect
2. post-connect
3. remote webhook
4. snippet orchestration

`hooks.json` is the structured source (one entry per hook, with inputs,
outputs, failure behaviour). `lifecycle_hooks.py` validates it and renders
the mapping table. `self_test.py` checks the manifest offline.
`COMMENT_2057.md` holds the exact text prepared for posting this mapping
as a comment on the issue; it has not been posted from this step.

## How to run

    python3 lifecycle_hooks.py
    python3 self_test.py

Stdlib only, no network, no arguments. `lifecycle_hooks.py` prints the
mapping table and exits 0 only if every hook has non-empty inputs, outputs
and failure behaviour. `self_test.py` exits 0 only when every check passes.

## Mapping (rendered from hooks.json; run the tool to regenerate)

| Hook | Inputs | Outputs | Failure behaviour |
|---|---|---|---|
| pre-connect | target host/port/username for the pending connection; plugin capabilities available | allow/deny (+ reason), possibly rewritten connection parameters | deny-by-default on plugin error/timeout; connection proceeds only on explicit allow |
| post-connect | established session handle; result of the connection attempt | side effects (e.g. setup commands, notifications); no change to the session itself unless returned | session stays up; plugin errors are logged/reported, never tear down a working connection silently |
| remote webhook | signed webhook payload (event type, timestamp, correlation id) delivered by an external service | acknowledgement; optional follow-up action request | bad signature or replayed payload is rejected and acked as failed; delivery is not retried blindly by the plugin |
| snippet orchestration | ordered list of user snippets to run in the session, with per-snippet timeout | per-snippet result (ok/failed/skipped) in order | a failing snippet is marked failed and later snippets are skipped unless the snippet opts into continue-on-error |

These rows are a *proposed* reading of the hook names, not a claim about the
issue's exact wording. Each field is deliberately plain so the owner can
correct it line-by-line once the issue is fetched.

## Comment prepared for issue 2057 (not posted)

The exact text prepared for posting is in `COMMENT_2057.md` in this folder.
It links back to this committed document, states plainly that the mapping
is a proposed draft derived from the hook names in the ask, states that
the issue text was not fetched when it was built, does not claim the
issue was verified, and asks the maintainer to confirm or correct the
inputs, outputs and failure behaviour for each hook.

Comment URL: NOT_READ — not posted in this step (no network/posting
access here). Left for owner: post `COMMENT_2057.md` verbatim and
record the returned public URL.

## What is untested / NOT_READ

- Issue text at https://github.com/lollipopkit/flutter_server_box/issues/2057:
  NOT_READ in this step. Exact hook names, types and semantics in the issue
  are unconfirmed.
- Whether any plugin API already exists in flutter_server_box: not checked.
- Real connection/webhook/snippet behaviour: not implemented, not tested.
- The tool itself: only the offline validator/self-test described above;
  no live run output is claimed in any file here.
