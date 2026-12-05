#!/usr/bin/env python3
'''Check app/ shelf page fixture against the Python checker (stdlib only).

    python3 check_app_fixture.py

Reads the committed data.csv via keys_overlap.analyse, then verifies:
  1. app/fixtures/sample/cli.out equals keys_overlap.report_lines(result)
     exactly (line for line).
  2. The SAMPLE JSON embedded in app/index.html has, per card, exactly the
     key lists keys_overlap derived from data.csv (order-insensitive).
Exit 0 only when both hold; 1 on mismatch; 2 on unreadable input.
No network, no browser, no arguments.
'''

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keys_overlap


def folder():
    return os.path.dirname(os.path.abspath(__file__))


def extract_sample(html):
    '''Return the SAMPLE dict embedded in app/index.html, or None.'''
    match = re.search(r'var SAMPLE=(\{.*?\});', html, re.S)
    if not match:
        return None
    try:
        sample = json.loads(match.group(1))
    except ValueError:
        return None
    if not isinstance(sample, dict):
        return None
    return sample


def check(base=None):
    '''Return (ok, problems) checking the app fixture against data.csv.'''
    base = base or folder()
    problems = []
    data_path = os.path.join(base, 'data.csv')
    try:
        _, rows = keys_overlap.read_rows(data_path)
    except (OSError, ValueError) as error:
        return False, ['could not read data.csv: ' + str(error)]
    result = keys_overlap.analyse(rows)
    cli_path = os.path.join(base, 'app', 'fixtures', 'sample', 'cli.out')
    try:
        with open(cli_path, encoding='utf-8') as handle:
            fixture_lines = handle.read().splitlines()
    except OSError as error:
        problems.append('could not read cli.out: ' + str(error))
        fixture_lines = None
    if fixture_lines is not None:
        expected = keys_overlap.report_lines(result)
        if fixture_lines != expected:
            problems.append('cli.out differs from keys_overlap.report_lines: fixture=' + repr(fixture_lines) + ' expected=' + repr(expected))
    html_path = os.path.join(base, 'app', 'index.html')
    try:
        with open(html_path, encoding='utf-8') as handle:
            html = handle.read()
    except OSError as error:
        problems.append('could not read app/index.html: ' + str(error))
        html = None
    if html is not None:
        sample = extract_sample(html)
        if sample is None:
            problems.append('no parseable SAMPLE JSON in app/index.html')
        else:
            if sorted(sample.keys()) != sorted(result['cards']):
                problems.append('SAMPLE cards ' + repr(sorted(sample.keys())) + ' != data cards ' + repr(sorted(result['cards'])))
            for card in result['cards']:
                embedded = sample.get(card)
                if not isinstance(embedded, list):
                    problems.append('SAMPLE[' + card + '] is not a list')
                elif sorted(embedded) != sorted(result['keys_by_card'][card]):
                    problems.append('SAMPLE[' + card + '] keys differ from data.csv keys')
    return (not problems), problems


def main(argv):
    if len(argv) != 1:
        print('usage: python3 check_app_fixture.py')
        return 2
    ok, problems = check()
    if ok:
        print('PASS: app/index.html SAMPLE and fixtures/sample/cli.out match data.csv via keys_overlap')
        return 0
    for problem in problems:
        print('FAIL: ' + problem)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
