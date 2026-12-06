#!/usr/bin/env python3
'''Build a reproducible manifest for the cardkeys dataset (stdlib only, no network).

    python3 dataset_manifest.py [data.csv] [--readme README.md]

Reads data.csv with header dataset,source_url,key_order,key,read_status
(column 1 = card, column 4 = key), and prints a manifest: dataset id,
row count, per-card key counts, distinct-key count, in-all/exactly-two/
only-one groups, data.csv SHA-256, and byte sizes for data.csv and the
README when given. Exit 0 on success, 2 on usage/unreadable input.
It uploads, publishes and fetches nothing.
UNTESTED: see MANIFEST.md.
'''

import csv
import hashlib
import os
import sys

DATASET_ID = 'drifterpixel/yaml-keys-in-3-dataset-cards'
EXPECTED_HEADER = ['dataset', 'source_url', 'key_order', 'key', 'read_status']


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for chunk in iter(lambda: handle.read(8192), b''):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv_rows(path):
    with open(path, newline='', encoding='utf-8') as handle:
        reader = csv.reader(handle)
        rows = list(reader)
    if not rows:
        raise ValueError('empty CSV: ' + path)
    header = [c.strip() for c in rows[0]]
    if header != EXPECTED_HEADER:
        raise ValueError('unexpected header in {}: {}'.format(path, rows[0]))
    data = [r for r in rows[1:] if any(c.strip() for c in r)]
    return data


def analyse(rows):
    cards = []
    keys_by_card = {}
    membership = {}
    for row in rows:
        if len(row) < 4:
            continue
        card = row[0].strip()
        key = row[3].strip()
        if not card or not key:
            continue
        if card not in keys_by_card:
            keys_by_card[card] = []
            cards.append(card)
        if key not in keys_by_card[card]:
            keys_by_card[card].append(key)
    for card in cards:
        for key in keys_by_card[card]:
            membership.setdefault(key, []).append(card)
    counts = {k: len(v) for k, v in membership.items()}
    total = len(cards)
    def grp(n):
        return sorted(k for k, v in counts.items() if v == n)
    return {
        'cards': sorted(cards),
        'keys_by_card': {c: sorted(keys_by_card[c]) for c in sorted(cards)},
        'key_counts': {c: len(keys_by_card[c]) for c in sorted(cards)},
        'distinct_keys': len(counts),
        'in_all': grp(total) if total else [],
        'exactly_two': grp(2) if total > 2 else [],
        'only_one': grp(1),
    }


def build_manifest(data_path, readme_path=None, dataset_id=DATASET_ID):
    rows = read_csv_rows(data_path)
    result = analyse(rows)
    manifest = {
        'dataset_id': dataset_id,
        'row_count': len(rows),
        'cards': result['cards'],
        'key_counts': result['key_counts'],
        'distinct_keys': result['distinct_keys'],
        'in_all_count': len(result['in_all']),
        'exactly_two_count': len(result['exactly_two']),
        'only_one_count': len(result['only_one']),
        'only_one': result['only_one'],
        'data_csv_sha256': sha256_file(data_path),
        'data_csv_bytes': os.path.getsize(data_path),
    }
    if readme_path is not None:
        manifest['readme_bytes'] = os.path.getsize(readme_path)
        manifest['readme_sha256'] = sha256_file(readme_path)
    return manifest


def render_lines(manifest):
    lines = [
        'dataset_id: ' + manifest['dataset_id'],
        'row_count: ' + str(manifest['row_count']),
        'cards: ' + ', '.join(manifest['cards']),
    ]
    for card in manifest['cards']:
        lines.append('keys {}: {}'.format(card, manifest['key_counts'][card]))
    lines.append('distinct_keys: ' + str(manifest['distinct_keys']))
    lines.append('in_all: ' + str(manifest['in_all_count']))
    lines.append('exactly_two: ' + str(manifest['exactly_two_count']))
    lines.append('only_one: ' + str(manifest['only_one_count']))
    lines.append('only_one_keys: ' + (', '.join(manifest['only_one']) or '(none)'))
    lines.append('data_csv_bytes: ' + str(manifest['data_csv_bytes']))
    lines.append('data_csv_sha256: ' + manifest['data_csv_sha256'])
    if 'readme_bytes' in manifest:
        lines.append('readme_bytes: ' + str(manifest['readme_bytes']))
        lines.append('readme_sha256: ' + manifest['readme_sha256'])
    return lines


def main(argv):
    args = list(argv[1:])
    readme = None
    if '--readme' in args:
        i = args.index('--readme')
        if i + 1 >= len(args):
            print('usage: python3 dataset_manifest.py [data.csv] [--readme README.md]')
            return 2
        readme = args[i + 1]
        del args[i:i + 2]
    if len(args) > 1:
        print('usage: python3 dataset_manifest.py [data.csv] [--readme README.md]')
        return 2
    base = os.path.dirname(os.path.abspath(__file__))
    data_path = args[0] if args else os.path.join(base, 'data.csv')
    readme_path = readme
    if readme_path and not os.path.isabs(readme_path):
        readme_path = os.path.join(base, readme) if not os.path.exists(readme_path) else readme_path
    try:
        manifest = build_manifest(data_path, readme_path)
    except (OSError, ValueError) as error:
        print('FAIL: ' + str(error))
        return 2
    for line in render_lines(manifest):
        print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
