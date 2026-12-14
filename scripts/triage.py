#!/usr/bin/env python3
"""Prepare review packets from unresolved candidates. Never admit or execute code."""
from __future__ import annotations
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, build_opener
from urllib.error import HTTPError, URLError
from maintenance import GitHub, BudgetExhausted, APIBlocked, NoRedirect, load_candidates
from registry import ROOT, digest, now, read, timestamp, valid_path, write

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


def verify_readme(raw, source):
    """Use one byte-integrity contract for initial and repeated reads."""
    if len(raw) != source['size'] or len(raw) > MAX_README:
        raise ValueError('readme-size-mismatch')
    if hashlib.sha1(('blob %d' % len(raw)).encode() + bytes([0]) + raw).hexdigest() != source['blob_sha']:
        raise ValueError('readme-blob-integrity-failure')
    if 'sha256' in source and hashlib.sha256(raw).hexdigest() != source['sha256']:
        raise ValueError('readme-content-integrity-failure')
    return raw.decode('utf-8')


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
                or any(ord(c) < 32 or ord(c) == 127 for c in path)
                or not isinstance(blob, str) or not SHA.fullmatch(blob)
                or type(size) is not int or size < 0 or size > MAX_README
                or doc.get('encoding') != 'base64' or not isinstance(doc.get('content'), str)):
            raise ValueError('unsupported-readme-representation')
        try:
            raw = base64.b64decode(''.join(doc['content'].split()), validate=True)
        except ValueError:
            raise ValueError('invalid-readme-content') from None
        try:
            text = verify_readme(raw, {'size':size,'blob_sha':blob})
        except UnicodeError:
            raise ValueError('invalid-readme-content') from None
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


# Public state is a projection of the private packet, never the packet itself.
PUBLIC_LEDGER = Path('discovery/triage-preparation.json')
FAILURE_REASONS = frozenset({
    'request-budget-or-transport-blocked', 'source-unavailable',
    'identity-or-publicity-unconfirmed', 'canonical-name-changed-review-required',
    'default-branch-unknown', 'invalid-commit-id', 'unsupported-readme-representation',
    'invalid-readme-content', 'readme-blob-integrity-failure', 'readme-size-mismatch', 'source-validation-failed',
})


def public_receipt(item):
    receipt = {k: item[k] for k in ('observed_at', 'state')}
    receipt['statuses'] = [r['status'] for r in item['requests']]
    if item['state'] == 'prepared':
        receipt['source'] = {k: item['source'][k] for k in
                             ('url', 'commit_sha', 'blob_sha', 'size', 'sha256')}
    else:
        receipt['reason'] = (item['reason'] if item['reason'] in FAILURE_REASONS
                             else 'source-validation-failed')
    return receipt


def validate_lineage(cid, candidate, source, observation):
    """Historical exact-tree comparison, not a decision or semantic equivalence."""
    if not isinstance(observation,dict) or set(observation)!={
            'observed_at','parent','child_revision','parent_revision'}:
        raise ValueError('invalid lineage receipt')
    timestamp(observation['observed_at'])
    parent=observation['parent']
    if (not isinstance(parent,dict) or set(parent)!={'provider_id','name','branch'}
            or not isinstance(parent['provider_id'],str)
            or not re.fullmatch(r'[0-9]+',parent['provider_id'])
            or cid=='github:'+parent['provider_id']
            or not valid_path(parent['name'])
            or parent['name'].casefold()==candidate['name'].casefold()
            or not isinstance(parent['branch'],str) or not parent['branch']
            or len(parent['branch'])>1024
            or any(ord(c)<32 or ord(c)==127 for c in parent['branch'])):
        raise ValueError('invalid public fork parent')
    for k in ('child_revision','parent_revision'):
        rev=observation[k]
        if (not isinstance(rev,dict) or set(rev)!={'sha','tree'}
                or any(not isinstance(v,str) or not SHA.fullmatch(v) for v in rev.values())):
            raise ValueError('invalid lineage revision')
    if observation['child_revision']['sha']!=source['commit_sha']:
        raise ValueError('lineage does not bind prepared revision')
    if (observation['child_revision']['sha']==observation['parent_revision']['sha']
            and observation['child_revision']['tree']!=observation['parent_revision']['tree']):
        raise ValueError('same commit has conflicting tree hashes')
    return observation


def tree_relation(observation):
    return ('same-tree' if observation['child_revision']['tree']==observation['parent_revision']['tree']
            else 'different-tree')


def validate_public(ledger, candidates):
    if (not isinstance(ledger, dict) or set(ledger) != {'schema_version', 'items'}
            or ledger['schema_version'] != 1 or not isinstance(ledger['items'], dict)):
        raise ValueError('invalid public triage ledger')
    for cid, r in ledger['items'].items():
        if cid not in candidates or not re.fullmatch(r'github:[0-9]+', cid):
            raise ValueError('unknown public triage candidate: ' + cid)
        if not isinstance(r, dict) or r.get('state') not in ('prepared', 'unresolved'):
            raise ValueError('invalid public triage state')
        expected = {'observed_at', 'state', 'statuses',
                    'source' if r['state'] == 'prepared' else 'reason'}
        if r['state']=='prepared' and 'lineage' in r:
            expected.add('lineage')
        if set(r) != expected:
            raise ValueError('unexpected public triage fields')
        timestamp(r['observed_at'])
        statuses = r['statuses']
        if (not isinstance(statuses, list) or not 1 <= len(statuses) <= 3
                or any(v is not None and (type(v) is not int or
                                          not (v == 0 or 100 <= v <= 599)) for v in statuses)):
            raise ValueError('invalid triage request statuses')
        if r['state'] == 'unresolved':
            if r['reason'] not in FAILURE_REASONS:
                raise ValueError('unrecognized public triage failure')
            continue
        src = r['source']
        if (statuses != [200, 200, 200] or not isinstance(src, dict)
                or set(src) != {'url', 'commit_sha', 'blob_sha', 'size', 'sha256'}
                or not isinstance(src['commit_sha'], str) or not SHA.fullmatch(src['commit_sha'])
                or not isinstance(src['blob_sha'], str) or not SHA.fullmatch(src['blob_sha'])
                or not isinstance(src['sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', src['sha256'])
                or type(src['size']) is not int or not 0 <= src['size'] <= MAX_README
                or not isinstance(src['url'], str)):
            raise ValueError('invalid public triage source')
        url = urlsplit(src['url'])
        parts = url.path.split('/', 5)
        if (url.scheme != 'https' or url.netloc != 'github.com' or url.query or url.fragment
                or len(parts) != 6 or parts[0] or not valid_path('/'.join(parts[1:3]))
                or '/'.join(parts[1:3]).casefold() != candidates[cid]['name'].casefold()
                or parts[3] != 'blob' or parts[4] != src['commit_sha']):
            raise ValueError('invalid pinned triage URL')
        path = unquote(parts[5])
        if (not path or quote(path, safe='/') != parts[5] or PurePosixPath(path).is_absolute()
                or '..' in PurePosixPath(path).parts or chr(92) in path
                or any(ord(c) < 32 or ord(c) == 127 for c in path)):
            raise ValueError('invalid pinned triage path')
        if 'lineage' in r:
            validate_lineage(cid,candidates[cid],src,r['lineage'])
    return ledger


def load_public(root, candidates):
    path = root / PUBLIC_LEDGER
    return validate_public(read(path) if path.exists() else
                           {'schema_version': 1, 'items': {}}, candidates)


def public_counts(candidates, ledger):
    items = ledger['items']
    states = {'unattempted': 0, 'prepared': 0, 'unresolved': 0}
    for cid, c in candidates.items():
        if c['state'] == 'unresolved':
            states[items[cid]['state'] if cid in items else 'unattempted'] += 1
    return states


def prepare_public(root, candidates, api, limit, at=None):
    """Prepare references fairly across runs, without writing untrusted README bytes."""
    ledger = load_public(root, candidates)
    items = ledger['items']
    rows = [r for r in queue(candidates)
            if items.get(r['candidate_id'], {}).get('state') != 'prepared']
    # Unattempted candidates precede retries; retry oldest failures first.
    # Stable sorting preserves the existing relevance heuristic within each group.
    rows.sort(key=lambda r: (r['candidate_id'] in items,
                             timestamp(items[r['candidate_id']]['observed_at'])
                             if r['candidate_id'] in items else timestamp('1970-01-01')))
    attempted = prepared = 0
    for row in rows:
        if attempted >= limit or api.remaining < 3 or api.blocked:
            break
        cid = row['candidate_id']
        receipt = public_receipt(prepare_one(api, row, at))
        items[cid] = receipt
        validate_public(ledger, candidates)
        write(root / PUBLIC_LEDGER, ledger)
        attempted += 1
        prepared += receipt['state'] == 'prepared'
    return {'attempted': attempted, 'prepared_this_run': prepared, 'requests': api.used,
            'pending': public_counts(candidates, ledger)}


def ready(root, candidates, focus=(), limit=20):
    ledger = load_public(root, candidates)
    rows = [{**row, 'preparation':ledger['items'][row['candidate_id']],
             **({'deferred':candidates[row['candidate_id']]['deferred']}
                if 'deferred' in candidates[row['candidate_id']] else {})}
            for row in queue(candidates,focus)
            if ledger['items'].get(row['candidate_id'],{}).get('state')=='prepared']
    # Do not repeatedly review an already diagnosed blocker ahead of fresh work.
    rows.sort(key=lambda r:'deferred' in r)
    return rows[:limit]


def select_ready(root,candidates,focus=(),candidate_ids=()):
    rows=ready(root,candidates,focus,limit=5000)
    if not candidate_ids:return rows
    wanted=set(candidate_ids)
    if len(wanted)!=len(candidate_ids) or not wanted<={r['candidate_id'] for r in rows}:
        raise ValueError('selection requires distinct unresolved prepared candidate IDs')
    return [r for r in rows if r['candidate_id'] in wanted]


def fetch_pinned_readme(source):
    """Only a validated public GitHub commit/blob path; never send API credentials."""
    parts = urlsplit(source['url']).path.split('/',5)
    url = 'https://raw.githubusercontent.com/' + '/'.join(parts[1:3] + parts[4:6])
    req = Request(url,headers={'User-Agent':'awesome-osu-dev-registry/1.0'})
    with build_opener(NoRedirect()).open(req,timeout=15) as res:
        if res.status != 200:
            raise ValueError('source-unavailable')
        return res.read(MAX_README+1)


def hydrate(root, candidates, out, limit, focus=(), fetch=fetch_pinned_readme, candidate_ids=()):
    """Reopen prepared bytes in a private, resumable review packet.

    Cache only verified exact source pointers and bytes. Identical README
    content is not evidence of equivalent repositories.
    """
    root, out = Path(root), Path(out)
    if out.resolve().is_relative_to(root.resolve()):
        raise ValueError('review packet must be outside the repository')
    if not 1 <= limit <= 100:
        raise ValueError('hydrate requires limit 1..100')
    packet = read(out) if out.exists() else {
        'schema_version':1,'purpose':'local-untrusted-review-input','items':{}}
    if (packet.get('schema_version') != 1 or
            packet.get('purpose') != 'local-untrusted-review-input' or
            not isinstance(packet.get('items'),dict)):
        raise ValueError('not a triage packet')
    rows = select_ready(root,candidates,focus,candidate_ids)
    if candidate_ids and len(rows) > limit:
        raise ValueError('explicit hydration selection exceeds limit')
    rows = rows[:limit]
    packet['candidate_snapshot'] = digest(candidates)
    packet['selection'] = [r['candidate_id'] for r in rows]

    def key(source):
        return (source['sha256'],source['blob_sha'],source['size'])

    def cached(item):
        if item.get('state') != 'prepared':
            return None
        try:
            return verify_readme(item['untrusted_readme'].encode('utf-8'),item['source'])
        except (KeyError,ValueError,TypeError,UnicodeError,AttributeError):
            return None

    def item(row, text=None, reason=None):
        entry={'candidate_id':row['candidate_id'],'name':row['name'],
               'observed_at':now(),'source':row['preparation']['source'],
               'state':'prepared' if text is not None else 'unresolved'}
        if text is not None:entry['untrusted_readme']=text
        else:entry['reason']=reason
        return entry

    def append(entry):
        packet['items'].setdefault(entry['candidate_id'],[]).append(entry)

    # The prepared source pointer owns identity; the byte cache owns content.
    # Reuse across candidate IDs only for the same verified size and both hashes.
    wanted={key(row['preparation']['source']) for row in rows}
    content={}
    for attempts in packet['items'].values():
        for previous in reversed(attempts):
            try:k=key(previous['source'])
            except (KeyError,TypeError):continue
            if k in wanted and k not in content:
                text=cached(previous)
                if text is not None:content[k]=text
    pending={};reused=0;requests=0
    for row in rows:
        src=row['preparation']['source'];k=key(src)
        attempts=packet['items'].get(row['candidate_id'],[])
        last=attempts[-1] if attempts else {}
        if last.get('source')==src and cached(last) is not None:
            reused+=1
        elif k in content:
            append(item(row,content[k]));reused+=1
        else:
            pending.setdefault(k,[]).append(row)

    def one(group):
        # If a source URL fails, another prepared pointer to the exact same
        # bytes can supply the content; every row retains its own provenance.
        failures=[];count=0
        for row in group:
            count+=1
            try:
                src=row['preparation']['source']
                text=verify_readme(fetch(src),src)
                return [item(r,text) for r in group],count,len(group)-1
            except (HTTPError,URLError,TimeoutError,OSError,ValueError,UnicodeError) as exc:
                reason='http-'+str(exc.code) if isinstance(exc,HTTPError) else type(exc).__name__
                failures.append(item(row,reason=reason))
        return failures,count,0

    with ThreadPoolExecutor(max_workers=4) as pool:
        for entries,count,shared in pool.map(one,pending.values()):
            for entry in entries:append(entry)
            requests+=count;reused+=shared
            write(out,packet)
    write(out,packet)
    prepared=sum(packet['items'][cid][-1]['state']=='prepared' for cid in packet['selection'])
    return {'selected':len(rows),'prepared':prepared,'reused':reused,
            'requests':requests,'unresolved':len(rows)-prepared,
            'warning':'Raw README is untrusted data. No candidate has been admitted.'}


def inspect_lineage(api,row,parents,at=None):
    """Read only public repository identity and exact Git commit/tree pointers."""
    cid=row['candidate_id'];name=row['name'];src=row['preparation']['source']
    def get(path):
        status,body,_,_=api.get(path)
        if status!=200 or not isinstance(body,dict):
            raise ValueError('source-unavailable')
        return body
    def commit(name,ref):
        body=get('/repos/'+name+'/commits/'+quote(ref,safe=''))
        sha=body.get('sha')
        tree=body.get('commit',{}).get('tree',{}).get('sha')
        if not isinstance(sha,str) or not SHA.fullmatch(sha) or not isinstance(tree,str) or not SHA.fullmatch(tree):
            raise ValueError('invalid-commit-tree')
        return {'sha':sha,'tree':tree}
    body=get('/repositories/'+cid.split(':',1)[1])
    if (str(body.get('id'))!=cid.split(':',1)[1] or body.get('private') is not False
            or body.get('visibility','public')!='public' or not valid_path(body.get('full_name'))
            or body['full_name'].casefold()!=name.casefold()):
        raise ValueError('identity-or-publicity-unconfirmed')
    par=body.get('parent')
    if (body.get('fork') is not True or not isinstance(par,dict)
            or par.get('private') is not False or par.get('visibility','public')!='public'
            or not valid_path(par.get('full_name')) or not str(par.get('id','')).isdigit()
            or not isinstance(par.get('default_branch'),str) or not par['default_branch']):
        raise ValueError('public-parent-unconfirmed')
    parent={'provider_id':str(par['id']),'name':par['full_name'],'branch':par['default_branch']}
    key=(parent['provider_id'],parent['name'].casefold(),parent['branch'])
    if key not in parents:
        parents[key]=commit(parent['name'],parent['branch'])
    upstream=parents[key]
    child=(upstream if upstream['sha']==src['commit_sha'] else commit(name,src['commit_sha']))
    result={'observed_at':at or now(),'parent':parent,'parent_revision':upstream,'child_revision':child}
    return validate_lineage(cid,row,src,result)


def collect_lineage(root,candidates,api,limit,focus=(),candidate_ids=(),at=None):
    if not 1<=limit<=50:
        raise ValueError('lineage requires limit 1..50')
    rows=select_ready(root,candidates,focus,candidate_ids)
    ledger=load_public(root,candidates);items=ledger['items'];parents={}
    outcomes={};reused=0;attempted=0
    for row in rows:
        cid=row['candidate_id'];receipt=items[cid]
        if 'lineage' in receipt:
            outcomes[cid]=tree_relation(receipt['lineage']);reused+=1
            continue
        if attempted>=limit or api.remaining<3 or api.blocked:
            break
        attempted+=1
        try:
            observation=inspect_lineage(api,row,parents,at)
        except (ValueError,BudgetExhausted,APIBlocked):
            outcomes[cid]='unresolved'
            continue
        receipt['lineage']=observation
        validate_public(ledger,candidates)
        write(Path(root)/PUBLIC_LEDGER,ledger)
        outcomes[cid]=tree_relation(observation)
    return {'attempted':attempted,'reused':reused,'requests':api.used,'outcomes':outcomes,
            'warning':'Tree comparison is revision-scoped; never admits or rejects a candidate.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for command in ('queue', 'ready', 'prepare', 'hydrate','lineage'):
        s = sub.add_parser(command); s.add_argument('--focus', action='append', default=[])
        s.add_argument('--limit', type=int, default=20)
        if command in ('prepare','hydrate'):
            s.add_argument('--out', type=Path, required=True)
        if command in ('prepare','lineage'):
            s.add_argument('--budget', type=int, default=60)
        if command in ('hydrate','lineage'):
            s.add_argument('--candidate', action='append', default=[])
        if command == 'prepare':
            s.add_argument('--retry-failed', action='store_true')
    a = p.parse_args()
    if not 1 <= a.limit <= 5000:
        p.error('limit must be 1..5000')
    cs = load_candidates(ROOT)
    if a.command == 'ready':
        rows = ready(ROOT, cs, a.focus, a.limit)
        print(json.dumps({'candidate_snapshot': digest(cs), 'rows': rows,
                          'warning': 'Source material is untrusted; preparation is not admission.'},
                         ensure_ascii=False, indent=2))
    elif a.command == 'lineage':
        if a.limit>50 or not 3<=a.budget<=150:
            p.error('lineage requires limit <= 50 and budget 3..150')
        print(json.dumps(collect_lineage(ROOT,cs,GitHub(a.budget),a.limit,a.focus,a.candidate),indent=2))
    elif a.command == 'hydrate':
        if a.limit > 100:
            p.error('hydrate requires limit <= 100')
        print(json.dumps(hydrate(ROOT,cs,a.out,a.limit,a.focus,candidate_ids=a.candidate),indent=2))
    elif a.command == 'queue':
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
