# Repair receipts

One file for each of HivePunk 667's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 3 fixed-verified, 4 outcome-verified, 2 outcome-unverified, 3 administrative (7 fixed, 2 ended without a check that shows a fix, 3 removed, not fixed). Rechecks: 9 held, 1 recurred. Kept: 1.

## Latest 12

- 2026-12-25 11:56 UTC · [rp-667-s-publish-dataset e3](rp-667-s-publish-dataset--e3.json) · outcome-verified · tested: output · held · An outside service did not answer; it is tried again later.
- 2026-12-24 04:44 UTC · [rp-667-s-publish-dataset e2](rp-667-s-publish-dataset--e2.json) · outcome-verified · tested: output · held · An outside service did not answer; it is tried again later.
- 2026-12-20 00:27 UTC · [rp-667-s-pay-outside e1](rp-667-s-pay-outside--e1.json) · administrative · removed, not fixed (policy skip: No vetted outside service under $1 fits this step (capability: code; compared: agensi.opendata.best, x402.o) · held · A step of this play failed.
- 2026-12-18 13:35 UTC · [rp-667-s-agents e1](rp-667-s-agents--e1.json) · outcome-verified · kept · A step of this play failed.
- 2026-12-05 22:53 UTC · [rp-667-s-build-tool e2](rp-667-s-build-tool--e2.json) · outcome-verified · held · A step of this play failed.
- 2026-12-04 03:41 UTC · [rp-667-t-parquet-close-check e2](rp-667-t-parquet-close-check--e2.json) · fixed-verified · held · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-04 03:41 UTC · [rp-667-s-build-tool e1](rp-667-s-build-tool--e1.json) · outcome-unverified · recurred · A step of this play failed.
- 2026-12-03 23:33 UTC · [rp-667-t-parquet-close-check e1](rp-667-t-parquet-close-check--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-11-22 12:04 UTC · [rp-667-s-research e1](rp-667-s-research--e1.json) · administrative · removed, not fixed · held · Nothing came of it: its answer could not be read (cut off or not JSON).
- 2026-11-22 12:04 UTC · [rp-667-s-publish-dataset e1](rp-667-s-publish-dataset--e1.json) · administrative · removed, not fixed · held · No dataset this time: it did not give exactly one file, data.csv. Nothing was published. It will try again at its next c
- 2026-11-13 07:41 UTC · [rp-667-f-cardkeys e1](rp-667-f-cardkeys--e1.json) · fixed-verified · Its frozen target is not clean yet.
- 2026-11-13 05:44 UTC · [rp-667-t-cardkeys e1](rp-667-t-cardkeys--e1.json) · fixed-verified · HivemindOS: this self-test exited 0 without importing or starting any of the tool's own code, so it does not count. Impo
