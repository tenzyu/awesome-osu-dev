import base64
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import triage as T
from registry import read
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

if __name__=='__main__':unittest.main()
