#!/usr/bin/env python3
'''Pre-publish check for the cardkeys dataset (stdlib only, no network).

    python3 publish_check.py [data.csv] [FORUM_POST.md]

Checks, without contacting Hugging Face:
  1. data.csv has the committed header and exactly 44 data rows.
  2. Exactly three dataset cards appear in column 1.
  3. Every row has a non-empty read_status (column 5).
  4. The forum post text names the intended dataset URL and says 44 rows.
Exit 0 when all checks pass, 1 on any failure, 2 on usage/unreadable input.
This checker does not upload, publish, or fetch anything.
UNTESTED: written in a step that could run nothing; see PUBLISH_CHECK.md.
'''

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keys_overlap

EXPECTED_ROWS = 44
EXPECTED_CARDS = ['imdb', 'nyu-mll/glue', 'squad']
DATASET_URL = 'https://huggingface.co/datasets/drifterpixel/yaml-keys-in-3-dataset-cards'


def folder():
    return os.path.dirname(os.path.abspath(__file__))


def check_rows(rows):
    '''Return (ok, problems) for parsed data.csv rows.'''
    problems = []
    if len(rows) != EXPECTED_ROWS:
        problems.append('row count {} != {}'.format(len(rows), EXPECTED_ROWS))
    cards = sorted({row[0].strip() for row in rows if len(row) >= 1 and row[0].strip()})
    if cards != EXPECTED_CARDS:
        problems.append('cards {} != {}'.format(cards, EXPECTED_CARDS))
    for i, row in enumerate(rows, start=1):
        if len(row) < 5 or not row[4].strip():
            problems.append('row {} has empty read_status'.format(i))
    return (not problems), problems


def check_forum(text):
    '''Return (ok, problems) for the forum post text.'''
    problems = []
    if DATASET_URL not in text:
        problems.append('forum post does not contain the intended dataset URL')
    if '44 rows' not in text:
        problems.append('forum post does not say 44 rows')
    if 'imdb' not in text or 'nyu-mll/glue' not in text or 'squad' not in text:
        problems.append('forum post does not name all three cards')
    return (not problems), problems


def check(data_path, forum_path):
    '''Return (ok, problems) reading both files from disk.'''
    problems = []
    try:
        _, rows = keys_overlap.read_rows(data_path)
    except (OSError, ValueError) as error:
        return False, ['could not read data: ' + str(error)]
    ok, found = check_rows(rows)
    problems.extend(found)
    try:
        with open(forum_path, encoding='utf-8') as handle:
            text = handle.read()
    except OSError as error:
        problems.append('could not read forum post: ' + str(error))
        return False, problems
    ok2, found2 = check_forum(text)
    problems.extend(found2)
    return (ok and ok2), problems


def main(argv):
    if len(argv) > 3:
        print('usage: python3 publish_check.py [data.csv] [FORUM_POST.md]')
        return 2
    base = folder()
    data_path = argv[1] if len(argv) > 1 else os.path.join(base, 'data.csv')
    forum_path = argv[2] if len(argv) > 2 else os.path.join(base, 'FORUM_POST.md')
    ok, problems = check(data_path, forum_path)
    if ok:
        print('PASS: 44 rows, 3 cards, read_status filled, forum post names URL and 44 rows')
        return 0
    for problem in problems:
        print('FAIL: ' + problem)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
