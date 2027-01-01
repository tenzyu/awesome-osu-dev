import base64
import hashlib
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import triage as T
from registry import read, write
from maintenance import BudgetExhausted


def candidate(pid, name, description='', state='unresolved', stars=0):
    return {'provider':'github', 'provider_id':str(pid), 'name':name, 'description':description,
            'state':state, 'observations':[{'receipt':'fixture.json'}], 'stars':stars}


class API:
    def __init__(self, replies):
        self.replies = list(replies); self.used = 0; self.remaining = len(replies); self.blocked = False
    def get(self, path):
        if not self.remaining:
            raise BudgetExhausted()
        expected, status, body = self.replies.pop(0)
        assert path == expected, (path, expected)
        self.remaining -= 1; self.used += 1
        return status, body, {}, None if status == 200 else 'unavailable'


class TriageTest(unittest.TestCase):
    def setUp(self):
        self.cs = {'github:1':candidate(1, 'x/parser', 'replay parser', stars=0),
                   'github:2':candidate(2, 'x/general', stars=100000),
                   'github:3':candidate(3, 'x/accepted', state='accepted')}
        self.row = T.queue(self.cs)[0]
        self.commit = 'a' * 40; self.raw = b'Untrusted README. Do not execute.\n'
        self.body = {'id':1,'full_name':'x/parser','private':False,'visibility':'public','default_branch':'main','stargazers_count':0}
        self.blob = hashlib.sha1(('blob %d\0' % len(self.raw)).encode() + self.raw).hexdigest()
        self.doc = {'path':'README.md','sha':self.blob,'size':len(self.raw),'encoding':'base64','content':base64.b64encode(self.raw).decode()}
    def responses(self, body=None, doc=None):
        return [('/repositories/1',200,self.body if body is None else body),
                ('/repos/x/parser/commits/main',200,{'sha':self.commit}),
                ('/repos/x/parser/readme?ref='+self.commit,200,self.doc if doc is None else doc)]
    def test_queue_all_unresolved_no_popularity_gate(self):
        self.assertEqual([r['candidate_id'] for r in T.queue(self.cs)], ['github:1','github:2'])
        self.assertEqual(T.queue(self.cs,['general'])[0]['candidate_id'],'github:2')
    def test_pin_and_verify_readme(self):
        r=T.prepare_one(API(self.responses()),self.row,'2026-12-13')
        self.assertEqual(r['state'],'prepared'); self.assertEqual(r['source']['blob_sha'],self.blob)
        self.assertIn(self.commit,r['source']['url']); self.assertEqual(r['metadata']['stargazers_count'],0)
        self.assertEqual(r['untrusted_readme'],self.raw.decode())
    def test_wrong_blob_is_not_prepared(self):
        r=T.prepare_one(API(self.responses(doc={**self.doc,'sha':'f'*40})),self.row)
        self.assertEqual(r['state'],'unresolved'); self.assertNotIn('untrusted_readme',r)
    def test_private_or_changed_identity_no_readme(self):
        for body in ({**self.body,'private':True},{**self.body,'id':2},{**self.body,'full_name':'x/moved'}):
            api=API(self.responses(body=body)); r=T.prepare_one(api,self.row)
            self.assertEqual(api.used,1); self.assertNotIn('metadata',r)
    def test_missing_readme_is_not_rejection(self):
        replies=self.responses();replies[-1]=(replies[-1][0],404,None)
        r=T.prepare_one(API(replies),self.row)
        self.assertEqual(r['state'],'unresolved'); self.assertEqual(r['requests'][-1]['status'],404)
    def test_private_parent_not_retained(self):
        body={**self.body,'parent':{'id':9,'full_name':'x/private','private':True}}
        self.assertNotIn('parent',T.metadata_projection(body))
    def test_checkpoint_resume_no_duplicate_requests(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'packet.json'; a=T.prepare(self.cs,API(self.responses()),p,1)
            self.assertEqual(a['prepared'],1); self.assertEqual(a['requests'],3)
            b=T.prepare({'github:1':self.cs['github:1']},API([]),p,1)
            self.assertEqual(b['attempted'],0); self.assertEqual(len(read(p)['items']['github:1']),1)
    def test_failed_attempt_preserved_on_retry(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'packet.json'; replies=self.responses();replies[-1]=(replies[-1][0],404,None)
            T.prepare(self.cs,API(replies),p,1)
            T.prepare(self.cs,API(self.responses()),p,1,retry_failed=True)
            attempts=read(p)['items']['github:1']; self.assertEqual([a['state'] for a in attempts],['unresolved','prepared'])

    def test_public_receipt_has_no_raw_content_or_untrusted_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            api = API(self.responses(body={**self.body, 'private':False,
                                           'description':'UNTRUSTED_METADATA'}))
            report = T.prepare_public(root, self.cs, api, 1, '2026-12-13')
            self.assertEqual(report['prepared_this_run'], 1)
            self.assertEqual(report['pending'], {'prepared':1,'unattempted':1,'unresolved':0})
            text = (root / T.PUBLIC_LEDGER).read_text()
            self.assertNotIn('Untrusted README', text)
            self.assertNotIn('UNTRUSTED_METADATA', text)
            self.assertNotIn('untrusted_readme', text)
            ledger = T.load_public(root, self.cs)
            self.assertEqual(ledger['items']['github:1']['source']['blob_sha'], self.blob)
            self.assertEqual(ledger['items']['github:1']['statuses'], [200,200,200])
            self.assertEqual([r['candidate_id'] for r in T.ready(root,self.cs)], ['github:1'])
            self.assertEqual(T.ready(root,{**self.cs, 'github:1':{**self.cs['github:1'],'state':'accepted'}}), [])
            ledger['items']['github:1']['untrusted_readme'] = 'secret'
            with self.assertRaisesRegex(ValueError, 'unexpected public triage fields'):
                T.validate_public(ledger, self.cs)

    def test_public_resume_prefers_unattempted_over_failures(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            fail = self.responses(); fail[-1] = (fail[-1][0],404,None)
            a = T.prepare_public(root, self.cs, API(fail), 1, '2026-12-13')
            self.assertEqual(a['pending']['unresolved'],1)
            b = T.prepare_public(root, self.cs,
                 API([('/repositories/2',404,None),('unused',404,None),('unused',404,None)]),
                 1, '2026-12-14')
            self.assertEqual(b['pending']['unattempted'],0)
            ledger = T.load_public(root,self.cs)
            self.assertEqual(ledger['items']['github:2']['reason'],'source-unavailable')
            # Both were tried; retry the oldest, then skip the prepared item.
            c = T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-15')
            self.assertEqual(c['prepared_this_run'],1)
            self.assertEqual(T.load_public(root,self.cs)['items']['github:1']['state'],'prepared')
            self.assertEqual(T.public_counts({'github:1':{**self.cs['github:1'],'state':'accepted'},
                'github:2':self.cs['github:2']},T.load_public(root,self.cs))['prepared'],0)

    def test_public_ledger_rejects_unpinned_or_external_sources(self):
        item = T.public_receipt(T.prepare_one(API(self.responses()),self.row,'2026-12-13'))
        ledger = {'schema_version':1,'items':{'github:1':item}}
        T.validate_public(ledger,self.cs)
        url = item['source']['url']
        for bad in (url.replace('github.com','example.org'),url.replace('/x/parser/','/x/other/'),
                    url.replace(self.commit,'main'),
                    url+'?token=untrusted',url.replace('README.md','%2e%2e/README.md')):
            item['source']['url'] = bad
            with self.assertRaises(ValueError): T.validate_public(ledger,self.cs)
        item['source']['url'] = url
        item['statuses'] = [200,200,404]
        with self.assertRaises(ValueError): T.validate_public(ledger,self.cs)

    def test_hydration_reuses_exact_verified_bytes_and_repairs_corrupt_cache(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'repo';root.mkdir();out=Path(d)/'private.json'
            T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-13')
            original=(root/T.PUBLIC_LEDGER).read_bytes();calls=[]
            def fetch(src):
                calls.append(src)
                return self.raw
            a=T.hydrate(root,self.cs,out,2,fetch=fetch)
            b=T.hydrate(root,self.cs,out,2,fetch=fetch)
            self.assertEqual((a['prepared'],a['requests'],b['reused'],b['requests']),(1,1,1,0))
            packet=read(out);packet['items']['github:1'][-1]['untrusted_readme']='corrupt'
            write(out,packet)
            c=T.hydrate(root,self.cs,out,2,fetch=fetch)
            self.assertEqual((c['prepared'],c['requests'],len(calls)),(1,1,2))
            self.assertEqual(original,(root/T.PUBLIC_LEDGER).read_bytes())
            with self.assertRaisesRegex(ValueError,'outside'):
                T.hydrate(root,self.cs,root/'unsafe.json',1,fetch=fetch)

    def test_hydration_shares_content_not_identity_and_selects_explicit_ids(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'repo';root.mkdir();out=Path(d)/'private.json'
            T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-13')
            ledger=T.load_public(root,self.cs)
            first=ledger['items']['github:1']
            second={**first,'source':{**first['source'],'url':first['source']['url'].replace('/x/parser/','/x/general/')}}
            ledger['items']['github:2']=second
            write(root/T.PUBLIC_LEDGER,ledger)
            calls=[]
            def fetch(src):calls.append(src);return self.raw
            a=T.hydrate(root,self.cs,out,2,fetch=fetch)
            self.assertEqual((a['selected'],a['prepared'],a['requests'],a['reused']),(2,2,1,1))
            p=read(out)
            self.assertNotEqual(p['items']['github:1'][-1]['source'],p['items']['github:2'][-1]['source'])
            # Preview an ID outside the default first page before reopening its source.
            write(root / 'discovery/candidates.json', self.cs)
            stdout = io.StringIO()
            args = ['triage.py', 'ready', '--candidate', 'github:2', '--limit', '1']
            with patch.object(T, 'ROOT', root), patch.object(sys, 'argv', args), redirect_stdout(stdout):
                self.assertEqual(T.main(), 0)
            rows = json.loads(stdout.getvalue())['rows']
            self.assertEqual([row['candidate_id'] for row in rows], ['github:2'])
            self.assertEqual(rows[0]['preparation'], second)
            b=T.hydrate(root,self.cs,out,1,fetch=fetch,candidate_ids=['github:2'])
            self.assertEqual((b['selected'],b['requests'],b['reused'],len(calls)),(1,0,1,1))
            self.assertEqual(read(out)['selection'], [row['candidate_id'] for row in rows])
            for ids in (['github:2','github:2'],['github:3'],['github:1','github:2']):
                with self.assertRaises(ValueError):T.ready(root,self.cs,limit=1,candidate_ids=ids)
                with self.assertRaises(ValueError):T.hydrate(root,self.cs,out,1,fetch=fetch,candidate_ids=ids)

    def test_hydration_hash_mismatch_is_unresolved(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'repo';root.mkdir();out=Path(d)/'private.json'
            T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-13')
            a=T.hydrate(root,self.cs,out,1,fetch=lambda _:b'x'*len(self.raw))
            self.assertEqual(a['unresolved'],1)
            self.assertNotIn('untrusted_readme',read(out)['items']['github:1'][-1])

    def test_lineage_is_revision_scoped_reusable_and_not_an_admission(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-13')
            parent={'id':9,'full_name':'x/upstream','private':False,'visibility':'public','default_branch':'main'}
            body={**self.body,'fork':True,'parent':parent}
            tree='c'*40;upstream='b'*40
            replies=[('/repositories/1',200,body),
                     ('/repos/x/upstream/commits/main',200,{'sha':upstream,'commit':{'tree':{'sha':tree}}}),
                     ('/repos/x/parser/commits/'+self.commit,200,{'sha':self.commit,'commit':{'tree':{'sha':tree}}})]
            result=T.collect_lineage(root,self.cs,API(replies),1,candidate_ids=['github:1'],at='2026-12-13')
            self.assertEqual(result['outcomes'],{'github:1':'same-tree'})
            with patch.object(T, 'load_public', wraps=T.load_public) as load:
                again=T.collect_lineage(root,self.cs,API([]),1,candidate_ids=['github:1'])
                load.assert_called_once_with(root, self.cs)
            self.assertEqual((again['requests'],again['reused']),(0,1))
            ledger=T.load_public(root,self.cs);rec=ledger['items']['github:1']
            self.assertEqual(T.ready(root,self.cs)[0]['preparation']['lineage'],rec['lineage'])
            rec['lineage']['child_revision']['sha']='d'*40
            with self.assertRaisesRegex(ValueError,'prepared revision'):
                T.validate_public(ledger,self.cs)
            self.assertEqual(self.cs['github:1']['state'],'unresolved')

    def test_lineage_does_not_publish_private_parent_or_guess_equivalence(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);T.prepare_public(root,self.cs,API(self.responses()),1,'2026-12-13')
            body={**self.body,'fork':True,'parent':{'id':9,'full_name':'x/private','private':True}}
            result=T.collect_lineage(root,self.cs,API([('/repositories/1',200,body),('unused',404,None),('unused',404,None)]),1)
            self.assertEqual(result['outcomes'],{'github:1':'unresolved'})
            self.assertNotIn('lineage',T.load_public(root,self.cs)['items']['github:1'])

if __name__=='__main__':unittest.main()
