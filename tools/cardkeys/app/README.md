# cardkeys app/ shelf page — UNTESTED rendering

What this folder is: a browser shelf page wrapping the existing cardkeys checker. It changes nothing in the parent folder: tool code, data/ and the parent README.md are untouched, and the existing self_test.py is unchanged.

## Files

- index.html — self-contained page, no external calls (no scripts, styles or data fetched). It ports keys_overlap.py analyse() to JavaScript: per-card key counts, per-key membership, in-all / exactly-two / only-one groups. It shows the embedded sample first, and accepts pasted CSV with header dataset,source_url,key_order,key,read_status (card in column 1, key in column 4, as in keys_overlap.py).
- app.json — shelf metadata (slug, title, purpose, fixtures, prior art).
- fixtures/sample/cli.out — expected CLI report lines for the committed data (imdb 14, nyu-mll/glue 16, squad 14; 14 in all, 0 in exactly two, config_names and tags only-one). Treat as a fixture derived from the committed keys_overlap.csv, not as captured run output.

## How to use

Open index.html in any browser (double-click, or python3 -m http.server from this folder). No build step, no network needed.

## Offline fixture check (added later)

From the parent folder, no network and no browser needed:

~~~
python3 check_app_fixture.py
~~~

This exits 0 only when app/fixtures/sample/cli.out equals keys_overlap.report_lines() computed from the committed data.csv, and the SAMPLE JSON embedded in index.html has exactly the per-card key lists derived from data.csv. The parent self_test.py also runs this check. It proves the embedded sample data matches the Python checker; it does not prove the page renders.

## UNTESTED — plainly

- Page rendering was NOT confirmed in a browser in this step. Nothing here was executed in a browser.
- The JavaScript port was hand-checked against keys_overlap.py logic and the committed keys_overlap.csv counts (14/16/14, 14 in all, 0 in two, 2 in one) but not run in a browser.
- CSV parsing is minimal (comma split, no quoted-field handling), matching simple committed-style CSV only.
- CSV parsing caveat: source_url values containing commas would break the split; the embedded sample avoids this.
- The parent folder self_test.py is the only test record; this page adds no browser test.

Left for owner: open index.html in a browser and confirm the sample output matches fixtures/sample/cli.out.
