#!/usr/bin/env python3
"""Run the network-free registry regression gate shared by local and hosted environments."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def verify(report, browser=False):
    commands = [
        [sys.executable, 'scripts/publication.py', 'audit'],
        [sys.executable, 'scripts/catalog.py', 'check'],
        [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
        ['node', '--test', 'tests/search.test.mjs'],
        ['node', 'evals/retrieval.mjs', str(report)],
        [sys.executable, 'experiments/registry-v3/reproduce.py'],
    ]
    if browser:
        commands.extend([[sys.executable, 'tests/browser.py', '--offline'],
                         [sys.executable, 'tests/browser.py']])
    for command in commands:
        subprocess.run(command, cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retrieval-report', type=Path)
    parser.add_argument('--browser', action='store_true')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        report = args.retrieval_report.resolve() if args.retrieval_report else Path(tmp)/'retrieval.json'
        verify(report, args.browser)


if __name__ == '__main__':
    main()
