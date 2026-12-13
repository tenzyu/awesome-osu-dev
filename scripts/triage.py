#!/usr/bin/env python3
"""Prepare review packets from unresolved candidates. Never admit or execute code."""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from maintenance import GitHub, BudgetExhausted, APIBlocked, load_candidates
from registry import ROOT, digest, now, read, valid_path, write

TECH = re.compile(r'\b(?:parser|replay|beatmap|difficulty|performance|render(?:er|ing)?|realm|storage|editor|mapping|hitsound|input|telemetry|dataset|classif\w*|model|library|bindings?|framework|timing|analysis|analy[sz]er|collection|benchmark|ruleset|coach|practice|converter)\b', re.I)
SHA = re.compile(r'[0-9a-f]{40}')
MAX_README = 128 * 1024


def queue(candidates, focus=()):
    """Priority is a review-order heuristic, not a relevance judgment."""
    rows = []
    for cid, c in candidates.items():
        if c['state'] != 'unresolved':
            continue
        if (c['provider'] != 'github' or cid != 'github:' + str(c['provider_id'])
                or not str(c['provider_id']).isdigit() or not valid_path(c['name'])):
            raise ValueError('invalid candidate identity: ' + cid)
        text = c['name'] + ' ' + (c.get('description') or '')
        terms = sorted({m.casefold() for m in TECH.findall(text)})
        focused = sorted({f.casefold() for f in focus if f.casefold() in text.casefold()})
        rows.append({'candidate_id': cid, 'name': c['name'], 'description': c.get('description'),
                     'matched_terms': terms, 'focus_matches': focused,
                     'receipts': sorted({o['receipt'] for o in c['observations']})})
    return sorted(rows, key=lambda r: (-len(r['focus_matches']), -len(r['matched_terms']),
                                      r['name'].casefold(), r['candidate_id']))


def metadata_projection(body):
    # Do not retain arbitrary API fields, credentials, URLs or private parents.
    keys = ('id', 'full_name', 'private', 'visibility', 'stargazers_count', 'forks_count',
            'created_at', 'pushed_at', 'archived', 'language', 'default_branch')
    data = {k: body[k] for k in keys if k in body}
    license_id = (body.get('license') or {}).get('spdx_id')
    if license_id:
        data['license'] = {'spdx_id': license_id}
    parent = body.get('parent')
    if (isinstance(parent, dict) and parent.get('private') is False
            and parent.get('visibility', 'public') == 'public'
            and valid_path(parent.get('full_name')) and str(parent.get('id', '')).isdigit()):
        data['parent'] = {k: parent[k] for k in ('id', 'full_name', 'private')}
    return data


def prepare_one(api, row, at=None):
    result = {'candidate_id': row['candidate_id'], 'name': row['name'], 'observed_at': at or now(),
              'state': 'unresolved', 'requests': []}
    def get(path):
        try:
            status, body, _, err = api.get(path)
        except (BudgetExhausted, APIBlocked) as exc:
            result['requests'].append({'path': path, 'status': None, 'error': type(exc).__name__})
            raise ValueError('request-budget-or-transport-blocked') from exc
        result['requests'].append({'path': path, 'status': status, 'error': err})
        if status != 200 or not isinstance(body, dict):
            raise ValueError('source-unavailable')
        return body
    try:
        pid = row['candidate_id'].split(':', 1)[1]
        body = get('/repositories/' + pid)
        if (str(body.get('id')) != pid or body.get('private') is not False
                or body.get('visibility', 'public') != 'public' or not valid_path(body.get('full_name'))):
            raise ValueError('identity-or-publicity-unconfirmed')
        if body['full_name'].casefold() != row['name'].casefold():
            raise ValueError('canonical-name-changed-review-required')
        name = body['full_name']; branch = body.get('default_branch')
        if not isinstance(branch, str) or not branch:
            raise ValueError('default-branch-unknown')
        result['metadata'] = metadata_projection(body)
        commit = get('/repos/' + name + '/commits/' + quote(branch, safe='')).get('sha')
        if not isinstance(commit, str) or not SHA.fullmatch(commit):
            raise ValueError('invalid-commit-id')
        doc = get('/repos/' + name + '/readme?ref=' + commit)
        path = doc.get('path'); blob = doc.get('sha'); size = doc.get('size')
        if (not isinstance(path, str) or not path or PurePosixPath(path).is_absolute()
                or '..' in PurePosixPath(path).parts or '\\' in path
                or not isinstance(blob, str) or not SHA.fullmatch(blob)
                or type(size) is not int or size < 0 or size > MAX_README
                or doc.get('encoding') != 'base64' or not isinstance(doc.get('content'), str)):
            raise ValueError('unsupported-readme-representation')
        try:
            raw = base64.b64decode(''.join(doc['content'].split()), validate=True)
            text = raw.decode('utf-8')
        except (ValueError, UnicodeError):
            raise ValueError('invalid-readme-content') from None
        if len(raw) != size or hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest() != blob:
            raise ValueError('readme-blob-integrity-failure')
        result.update(state='prepared', source={'url': 'https://github.com/' + name + '/blob/' + commit + '/' + quote(path, safe='/'),
                      'commit_sha': commit, 'blob_sha': blob, 'size': size, 'sha256': hashlib.sha256(raw).hexdigest()},
                      untrusted_readme=text)
    except ValueError as exc:
        result['reason'] = str(exc)
    return result


def prepare(candidates, api, out, limit, focus=(), retry_failed=False):
    out = Path(out)
    packet = read(out) if out.exists() else {'schema_version': 1, 'purpose': 'local-untrusted-review-input', 'items': {}}
    if packet.get('schema_version') != 1 or packet.get('purpose') != 'local-untrusted-review-input' or not isinstance(packet.get('items'), dict):
        raise ValueError('not a triage packet')
    rows = queue(candidates, focus)
    packet['candidate_snapshot'] = digest(candidates)
    count = 0
    for row in rows:
        cid = row['candidate_id']; attempts = packet['items'].get(cid, [])
        if attempts and (attempts[-1]['state'] == 'prepared' or not retry_failed):
            continue
        if count >= limit or api.remaining < 3 or api.blocked:
            break
        packet['items'].setdefault(cid, []).append(prepare_one(api, row))
        count += 1
        write(out, packet)  # Durable per-item checkpoint, including failures.
    write(out, packet)
    return {'attempted': count, 'requests': api.used, 'prepared': sum(a[-1]['state'] == 'prepared' for a in packet['items'].values()),
            'unresolved_attempts': sum(a[-1]['state'] != 'prepared' for a in packet['items'].values()),
            'candidate_count': len(rows), 'warning': 'Raw README is untrusted data. No candidate has been admitted.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for command in ('queue', 'prepare'):
        s = sub.add_parser(command); s.add_argument('--focus', action='append', default=[])
        s.add_argument('--limit', type=int, default=20)
        if command == 'prepare':
            s.add_argument('--out', type=Path, required=True); s.add_argument('--budget', type=int, default=60)
            s.add_argument('--retry-failed', action='store_true')
    a = p.parse_args()
    if not 1 <= a.limit <= 5000:
        p.error('limit must be 1..5000')
    cs = load_candidates(ROOT)
    if a.command == 'queue':
        rows = queue(cs, a.focus)
        print(json.dumps({'candidate_snapshot': digest(cs), 'unresolved': len(rows), 'rows': rows[:a.limit]}, ensure_ascii=False, indent=2))
    else:
        if a.limit > 50 or not 3 <= a.budget <= 150:
            p.error('prepare requires limit <= 50 and budget 3..150')
        if a.out.resolve().is_relative_to(ROOT.resolve()):
            p.error('review packet must be outside the repository; raw README may be sensitive or malicious')
        print(json.dumps(prepare(cs, GitHub(a.budget), a.out, a.limit, a.focus, a.retry_failed), indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
