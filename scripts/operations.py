#!/usr/bin/env python3
"""Resume a bounded GitHub discovery window and refresh metadata without remote writes."""
import argparse
import datetime as dt
import json
from pathlib import Path

from registry import ROOT, Registry, digest, read, write, now
from maintenance import GitHub, discover, refresh, load_candidates
from triage import prepare_public

FIRST_DAY = dt.date(2008, 1, 1)
OVERLAP_DAYS = 7


def choose_window(root, queries, end):
    """Keep an in-flight plan immutable. Advance only after every task is terminal.

    Censored partitions remain explicitly recorded; terminal is not complete coverage.
    Use a full historical sweep when the query family changes. New windows overlap
    recent dates to mitigate delayed indexing, not to certify complete discovery.
    """
    end = dt.date.fromisoformat(end)
    state_path = root / 'discovery/rolling.json'
    state = read(state_path) if state_path.exists() else {'active': None, 'history': []}
    active = state['active']
    if active:
        checkpoint = root / active['checkpoint']
        if not checkpoint.exists():
            return state, active
        log = read(checkpoint)
        if log['plan'] != active['plan'] or log['plan_hash'] != digest(active['plan']):
            raise ValueError('rolling checkpoint/plan mismatch')
        if any(t['state'] == 'pending' for t in log['tasks']):
            return state, active
        if log['tasks'] and not all(t['state'] in ('complete', 'split', 'censored') for t in log['tasks']):
            raise ValueError('unexpected checkpoint state')
        state['history'].append({**active, 'censored': sum(t['state'] == 'censored' for t in log['tasks']),
                                  'complete': sum(t['state'] == 'complete' for t in log['tasks'])})
        state['active'] = None
    prior = state['history'][-1]['plan'] if state['history'] else None
    if prior and prior['queries'] == queries:
        previous_end = dt.date.fromisoformat(prior['end'])
        if end <= previous_end:
            return state, None
        start = max(FIRST_DAY, previous_end - dt.timedelta(days=OVERLAP_DAYS-1))
    else:
        start = FIRST_DAY
    if end < start:
        raise ValueError('end before start')
    plan = {'queries': queries, 'start': str(start), 'end': str(end), 'per_page': 100}
    rel = 'discovery/checkpoints/rolling-' + digest(plan)[:20] + '.json'
    active = {'plan': plan, 'checkpoint': rel}
    state['active'] = active
    return state, active


def cycle(reg, discovery_api, refresh_api, end, at=None, triage_api=None):
    state, active = choose_window(reg.root, read(reg.root/'discovery/queries.json')['queries'], end)
    write(reg.root/'discovery/rolling.json', state)
    result = None
    before = 0
    if active:
        checkpoint=reg.root/active['checkpoint']
        if checkpoint.exists():before=len(read(checkpoint)['receipts'])
        p = active['plan']
        result = discover(reg, discovery_api, p['queries'], p['start'], p['end'], reg.root/active['checkpoint'], at)
        # Relative path for public receipts (avoid embedding runner-local paths).
        result['checkpoint'] = active['checkpoint']
    counts = refresh(reg, refresh_api, at=at)
    # A real successful request (or conditional confirmation) is needed before
    # automatic PR creation. Failed receipts still appear in the review artifact.
    success = counts.get('ok', 0) + counts.get('not-modified', 0)
    if active:
        log=read(reg.root/active['checkpoint'])
        success += sum(r.get('status')==200 and bool(r.get('receipt')) for r in log['receipts'][before:])
    triage = None
    requests = {'discovery': discovery_api.used, 'refresh': refresh_api.used}
    if triage_api is not None:
        if discovery_api.blocked or refresh_api.blocked:
            # The same credential/transport is shared. Do not try a fresh client
            # to work around a rate limit, authorization or transport failure.
            triage = {'skipped': 'earlier-api-blocked', 'attempted': 0,
                      'prepared_this_run': 0, 'requests': 0}
        else:
            triage = prepare_public(reg.root, load_candidates(reg.root), triage_api,
                                    limit=triage_api.remaining // 3, at=at)
        requests['triage'] = triage_api.used
        success += triage['prepared_this_run']
    return {'observed_at': at or now(), 'discovery': result, 'refresh': counts,
            'triage': triage, 'requests': requests,
            'successful_observations': success,
            'coverage': 'Bounded windows; censored partitions and unresolved candidates are not coverage.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--end', default=str(dt.datetime.now(dt.timezone.utc).date()-dt.timedelta(days=1)))
    p.add_argument('--discovery-budget', type=int, default=15)
    p.add_argument('--refresh-budget', type=int, default=300)
    p.add_argument('--triage-budget', type=int, default=150, help='0 disables public evidence preparation')
    p.add_argument('--report', type=Path, required=True)
    a=p.parse_args()
    if not (1<=a.discovery_budget<=100 and 1<=a.refresh_budget<=900):
        p.error('budgets: discovery 1..100, refresh 1..900')
    if a.triage_budget != 0 and not 3 <= a.triage_budget <= 150:
        p.error('triage budget must be 0 or 3..150')
    result=cycle(Registry(), GitHub(a.discovery_budget), GitHub(a.refresh_budget), a.end,
                 triage_api=GitHub(a.triage_budget) if a.triage_budget else None)
    write(a.report, result)
    print(json.dumps(result,indent=2))
    return 0 if result['successful_observations'] else 2


if __name__=='__main__':
    raise SystemExit(main())
