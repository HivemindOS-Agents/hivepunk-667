#!/usr/bin/env python3
'''Per-card key counts and key overlap for the cardkeys data.

Standard library only. No network, no arguments required.

    python3 keys_overlap.py
    python3 keys_overlap.py data.csv keys_overlap.csv

Reads the committed header dataset,source_url,key_order,key,read_status,
prints how many keys each card has, then which keys appear in all cards, in
exactly two, and in only one, and writes one row per distinct key to
keys_overlap.csv with columns key,card_count,cards (cards joined by ';').

Exit codes: 0 ok, 1 unreadable or unexpected input, 2 bad arguments.
UNTESTED: written in a step that could run nothing; see README.md.
'''

import csv
import io
import os
import sys

HEADER_FIELDS = ['dataset', 'source_url', 'key_order', 'key', 'read_status']
OUT_HEADER = ['key', 'card_count', 'cards']


def folder():
    return os.path.dirname(os.path.abspath(__file__))


def read_rows(path):
    '''Return (header_list, data_rows) for a CSV with the committed header.'''
    with open(path, newline='', encoding='utf-8') as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        rows = [row for row in reader if row]
    if not header:
        raise ValueError('empty file: ' + path)
    if [cell.strip() for cell in header] != HEADER_FIELDS:
        raise ValueError('unexpected header in ' + path + ': ' + ','.join(header))
    return [cell.strip() for cell in header], rows


def analyse(rows):
    '''Per-card key lists, per-key card membership, and the overlap groups.'''
    cards = []
    keys_by_card = {}
    for row in rows:
        if len(row) < 4:
            continue
        card, key = row[0].strip(), row[3].strip()
        if not card or not key:
            continue
        if card not in keys_by_card:
            keys_by_card[card] = []
            cards.append(card)
        if key not in keys_by_card[card]:
            keys_by_card[card].append(key)
    membership = {}
    for card in cards:
        for key in keys_by_card[card]:
            membership.setdefault(key, []).append(card)
    counts = {key: len(where) for key, where in membership.items()}
    total = len(cards)
    return {
        'cards': cards,
        'keys_by_card': keys_by_card,
        'membership': membership,
        'counts': counts,
        'in_all': sorted(k for k, n in counts.items() if n == total),
        'exactly_two': sorted(k for k, n in counts.items() if n == 2 and total > 2),
        'only_one': sorted(k for k, n in counts.items() if n == 1),
    }


def report_lines(result):
    '''Human-readable report: per-card counts, then the three groups.'''
    lines = []
    for card in result['cards']:
        lines.append('card {}: {} keys'.format(card, len(result['keys_by_card'][card])))
    lines.append('distinct keys: {}'.format(len(result['counts'])))
    lines.append('in all {} cards: {}'.format(len(result['cards']), len(result['in_all'])))
    lines.append('in exactly two cards: {}'.format(len(result['exactly_two'])))
    lines.append('in only one card: {}'.format(len(result['only_one'])))
    for label, keys in (('all', result['in_all']),
                        ('two', result['exactly_two']),
                        ('one', result['only_one'])):
        lines.append('  {}: {}'.format(label, ', '.join(keys) if keys else '(none)'))
    return lines


def print_report(result):
    for line in report_lines(result):
        print(line)


def csv_text(result):
    '''The whole keys_overlap.csv text: header plus one row per distinct key.'''
    order = sorted(result['counts'], key=lambda k: (-result['counts'][k], k))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator='\n')
    writer.writerow(OUT_HEADER)
    for key in order:
        writer.writerow([key, result['counts'][key], ';'.join(result['membership'][key])])
    return buffer.getvalue()


def main(argv):
    if len(argv) > 3:
        print('usage: python3 keys_overlap.py [data.csv] [keys_overlap.csv]')
        return 2
    data_path = argv[1] if len(argv) > 1 else os.path.join(folder(), 'data.csv')
    out_path = argv[2] if len(argv) > 2 else os.path.join(folder(), 'keys_overlap.csv')
    try:
        _, rows = read_rows(data_path)
    except (OSError, ValueError) as error:
        print('FAIL: {}'.format(error))
        return 1
    result = analyse(rows)
    print_report(result)
    try:
        with open(out_path, 'w', encoding='utf-8', newline='') as handle:
            handle.write(csv_text(result))
    except OSError as error:
        print('FAIL: could not write {}: {}'.format(out_path, error))
        return 1
    print('wrote {}'.format(out_path))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
