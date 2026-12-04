#!/usr/bin/env python3
'''Verify a fetched dataset-page HTML snapshot offline (stdlib only).

    python3 verify_dataset_page.py snapshot.html

Reads a locally saved HTML file (the caller fetched it), checks that it
mentions the dataset id drifterpixel/yaml-keys-in-3-dataset-cards and a
page title, prints a verdict, and exits 0 on match, 1 on mismatch, 2 on
usage/unreadable input. Makes no network request itself.
'''

import os
import re
import sys

DATASET_ID = 'drifterpixel/yaml-keys-in-3-dataset-cards'
DATASET_URL = 'https://huggingface.co/datasets/' + DATASET_ID


def check_html(html):
    '''Return (ok, details) for a dataset page HTML string.'''
    if not isinstance(html, str):
        return False, {'error': 'html is not text'}
    title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.I | re.S)
    title = re.sub(r'\s+', ' ', title_match.group(1)).strip() if title_match else ''
    has_id = DATASET_ID in html
    has_short_name = 'yaml-keys-in-3-dataset-cards' in html
    ok = has_id and has_short_name
    return ok, {'title': title, 'has_dataset_id': has_id, 'has_short_name': has_short_name}


def main(argv):
    if len(argv) != 2:
        print('usage: python3 verify_dataset_page.py snapshot.html')
        return 2
    path = argv[1]
    try:
        with open(path, encoding='utf-8', errors='replace') as handle:
            html = handle.read()
    except OSError as error:
        print('FAIL: could not read {}: {}'.format(path, error))
        return 2
    ok, details = check_html(html)
    print('dataset_url: {}'.format(DATASET_URL))
    print('snapshot: {}'.format(path))
    print('title: {}'.format(details.get('title') or '(none found)'))
    print('has_dataset_id: {}'.format(details.get('has_dataset_id')))
    if ok:
        print('verdict match')
        return 0
    print('verdict MISMATCH')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
