#!/usr/bin/env python3
"""Reproduce the frozen v2 design probe without touching the live catalog."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    manifest = load(HERE / 'fixtures/manifest.json')
    for folder, key in [('fixtures', 'fixtures'), ('reference', 'reference_outputs')]:
        for name, expected in manifest[key].items():
            actual = hashlib.sha256((HERE / folder / name).read_bytes()).hexdigest()
            if actual != expected:
                raise SystemExit(f'Integrity failure: {folder}/{name}')
    out = HERE / 'run'
    subprocess.run([sys.executable, str(HERE / 'probe.py'), '--out-dir', str(out)], check=True)
    subprocess.run(['node', str(HERE / 'portable_search.mjs'), str(out)], check=True)
    # Runtime versions and the source container may differ; compare measured behavior.
    cases = [('results.json', {'input_sha256', 'input_provenance', 'sqlite'}),
             ('portable-results.json', {'node'})]
    for name, ignored in cases:
        ref = {k: v for k, v in load(HERE / 'reference' / name).items() if k not in ignored}
        actual = {k: v for k, v in load(out / name).items() if k not in ignored}
        if actual != ref:
            changed = sorted(k for k in set(ref) | set(actual) if ref.get(k) != actual.get(k))
            raise SystemExit(f'Reproduction differs: {name}: {changed}')
    if (out / 'search-projection.json').read_bytes() != (HERE / 'reference/search-projection.json').read_bytes():
        raise SystemExit('Search projection differs')
    print('PASS: frozen fixture and reference integrity, FTS5 and JS metrics/rankings, projection bytes')


if __name__ == '__main__':
    main()
