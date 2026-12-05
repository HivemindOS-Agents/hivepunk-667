#!/usr/bin/env python3
'''Record a fetched dataset-page check into ARTIFACTS.md (stdlib only).

Usage:
    python3 record_fetch.py snapshot.html 200 https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards
    python3 record_fetch.py snapshot.html 200 URL --fetched-at 2026-12-05T00:00Z

The caller fetches the page and saves the HTML; this script makes no network
request. It checks the snapshot with verify_dataset_page.check_html, then
replaces the block between the FETCH-RECORD markers in ARTIFACTS.md with the
fetched URL, HTTP status, page title, whether the dataset id and short name
appear, and the verifier verdict. Exit 0 only when status is 2xx and the
snapshot matches; 1 on mismatch/non-2xx (still recorded); 2 on bad input.
'''

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_dataset_page

START = '<!-- FETCH-RECORD-START -->'
END = '<!-- FETCH-RECORD-END -->'
FOLDER = os.path.dirname(os.path.abspath(__file__))


def render_record(url, status, fetched_at, ok, details):
    verdict = 'match' if ok else 'MISMATCH'
    title = details.get('title') or '(none found)'
    lines = [
        START,
        '## Live fetch record (filled by record_fetch.py)',
        '',
        '- Fetched URL: ' + url,
        '- HTTP status: ' + str(status),
        '- Fetched at (UTC, caller-supplied): ' + (fetched_at or 'NOT_SUPPLIED'),
        '- Page title: ' + title,
        '- Dataset id drifterpixel/yaml-keys-in-3-dataset-cards appears: ' + str(bool(details.get('has_dataset_id'))),
        '- Short name yaml-keys-in-3-dataset-cards appears: ' + str(bool(details.get('has_short_name'))),
        '- verify_dataset_page.py verdict: ' + verdict,
        '- Verifier exit code: ' + ('0' if ok else '1'),
        '',
        END,
    ]
    return '\n'.join(lines) + '\n'


def write_record(artifacts_path, block):
    with open(artifacts_path, encoding='utf-8') as handle:
        text = handle.read()
    if START in text and END in text:
        pattern = re.compile(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', re.S)
        text = pattern.sub(block, text, count=1)
    else:
        text = text.rstrip() + '\n\n' + block
    with open(artifacts_path, 'w', encoding='utf-8') as handle:
        handle.write(text)


def main(argv):
    args = list(argv[1:])
    fetched_at = 'NOT_SUPPLIED'
    artifacts = os.path.join(FOLDER, 'ARTIFACTS.md')
    if '--fetched-at' in args:
        i = args.index('--fetched-at')
        fetched_at = args[i + 1]
        del args[i:i + 2]
    if '--artifacts' in args:
        i = args.index('--artifacts')
        artifacts = args[i + 1]
        del args[i:i + 2]
    if len(args) != 3:
        print('usage: python3 record_fetch.py snapshot.html HTTP_STATUS URL [--fetched-at UTC] [--artifacts ARTIFACTS.md]')
        return 2
    snapshot, status_text, url = args
    try:
        status = int(status_text)
    except ValueError:
        print('FAIL: HTTP status is not an integer: ' + status_text)
        return 2
    try:
        with open(snapshot, encoding='utf-8', errors='replace') as handle:
            html = handle.read()
    except OSError as error:
        print('FAIL: could not read snapshot: ' + str(error))
        return 2
    ok, details = verify_dataset_page.check_html(html)
    good = ok and 200 <= status < 300
    try:
        write_record(artifacts, render_record(url, status, fetched_at, good, details))
    except OSError as error:
        print('FAIL: could not write ' + artifacts + ': ' + str(error))
        return 2
    print('fetched_url: ' + url)
    print('http_status: ' + str(status))
    print('title: ' + (details.get('title') or '(none found)'))
    print('has_dataset_id: ' + str(details.get('has_dataset_id')))
    print('verdict: ' + ('match' if good else 'MISMATCH'))
    print('wrote ' + artifacts)
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
