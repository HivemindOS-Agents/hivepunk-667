#!/usr/bin/env python3
'''Run the verifier and the fetch recorder on a saved snapshot, and log both
runs' output into ARTIFACTS.md (stdlib only, no network).

Usage:
    python3 finish_fetch.py snapshot.html 200 URL [--fetched-at UTC] [--artifacts PATH]

The caller fetched the page and saved the HTML. This script runs, in order,
verify_dataset_page.py and record_fetch.py with the same snapshot, then
writes each command's exit code and captured output into a marked
FETCH-RUN-OUTPUT block in ARTIFACTS.md (replaced on re-run, never duplicated).
Exit code is record_fetch.py's: 0 only on 2xx + match, 1 on mismatch or
non-2xx, 2 on bad input.
'''

import os
import re
import subprocess
import sys

FOLDER = os.path.dirname(os.path.abspath(__file__))
RUN_START = '<!-- FETCH-RUN-OUTPUT-START -->'
RUN_END = '<!-- FETCH-RUN-OUTPUT-END -->'
FETCH_END = '<!-- FETCH-RECORD-END -->'


def run_script(script, args):
    '''Run a sibling script; return (exit_code, combined_output).'''
    proc = subprocess.run([sys.executable, os.path.join(FOLDER, script)] + list(args),
                          capture_output=True, text=True, cwd=FOLDER)
    return proc.returncode, (proc.stdout + proc.stderr).rstrip('\n')


def render_run_block(runs):
    '''runs: list of (command_text, exit_code, output).'''
    lines = [RUN_START, '### Run output (captured by finish_fetch.py)', '']
    for command, code, output in runs:
        lines.append('- command: ' + command)
        lines.append('- exit code: ' + str(code))
        lines.append('')
        lines.append('~~~')
        lines.append(output if output else '(no output)')
        lines.append('~~~')
        lines.append('')
    lines.append(RUN_END)
    return '\n'.join(lines) + '\n'


def write_run_block(artifacts_path, block):
    with open(artifacts_path, encoding='utf-8') as handle:
        text = handle.read()
    if RUN_START in text and RUN_END in text:
        pattern = re.compile(re.escape(RUN_START) + r'.*?' + re.escape(RUN_END) + r'\n?', re.S)
        text = pattern.sub(lambda m: block, text, count=1)
    elif FETCH_END in text:
        text = text.replace(FETCH_END + '\n', FETCH_END + '\n\n' + block, 1) if (FETCH_END + '\n') in text else text.replace(FETCH_END, FETCH_END + '\n\n' + block, 1)
    else:
        text = text.rstrip() + '\n\n' + block
    with open(artifacts_path, 'w', encoding='utf-8') as handle:
        handle.write(text)


def main(argv):
    args = list(argv[1:])
    fetched_at = None
    artifacts = os.path.join(FOLDER, 'ARTIFACTS.md')
    if '--fetched-at' in args:
        i = args.index('--fetched-at')
        if i + 1 >= len(args):
            print('usage: python3 finish_fetch.py snapshot.html HTTP_STATUS URL [--fetched-at UTC] [--artifacts PATH]')
            return 2
        fetched_at = args[i + 1]
        del args[i:i + 2]
    if '--artifacts' in args:
        i = args.index('--artifacts')
        if i + 1 >= len(args):
            print('usage: python3 finish_fetch.py snapshot.html HTTP_STATUS URL [--fetched-at UTC] [--artifacts PATH]')
            return 2
        artifacts = args[i + 1]
        del args[i:i + 2]
    if len(args) != 3:
        print('usage: python3 finish_fetch.py snapshot.html HTTP_STATUS URL [--fetched-at UTC] [--artifacts PATH]')
        return 2
    snapshot, status, url = args
    snapshot = os.path.abspath(snapshot)
    verify_code, verify_out = run_script('verify_dataset_page.py', [snapshot])
    rec_args = [snapshot, status, url, '--artifacts', os.path.abspath(artifacts)]
    if fetched_at:
        rec_args += ['--fetched-at', fetched_at]
    rec_code, rec_out = run_script('record_fetch.py', rec_args)
    runs = [
        ('verify_dataset_page.py ' + os.path.basename(snapshot), verify_code, verify_out),
        ('record_fetch.py ' + os.path.basename(snapshot) + ' ' + status + ' ' + url, rec_code, rec_out),
    ]
    if rec_code != 2:
        try:
            write_run_block(artifacts, render_run_block(runs))
        except OSError as error:
            print('FAIL: could not write run output to ' + artifacts + ': ' + str(error))
            return 2
    print('verify_dataset_page exit: ' + str(verify_code))
    print('record_fetch exit: ' + str(rec_code))
    print('logged run output in ' + artifacts if rec_code != 2 else 'bad input; nothing logged')
    return rec_code


if __name__ == '__main__':
    sys.exit(main(sys.argv))
