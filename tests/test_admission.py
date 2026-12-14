import copy
import hashlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import admission as A
import catalog
import registry as R
import triage as T


class AdmissionTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for part in ('registry','discovery','schemas'):
            shutil.copytree(ROOT/part,self.root/part)
        self.reg = R.Registry(self.root)
        self.cs = R.load_candidates(self.root)
        # Exercise the contract independently of the live triage backlog.
        provider_id = '999999999999999998'
        self.cid = 'github:'+provider_id
        name = 'fixture/admission-demo'
        stamp = '2026-12-13T00:00:00Z'
        receipt = 'discovery/receipts/search-fixture-admission.json'
        self.assertNotIn(self.cid,self.cs)
        R.write(self.root/receipt,{'query':'fixture','page':1,
                                   'items':[{'id':provider_id,'name':name}]})
        self.cs[self.cid] = {'provider':'github','provider_id':provider_id,
                            'name':name,'state':'unresolved','resource_ids':[],
                            'observations':[{'query':'fixture','page':1,
                                             'observed_at':stamp,'receipt':receipt}],
                            'decision':None}
        R.write(self.root/'discovery/candidates.json',self.cs)
        ledger = T.load_public(self.root,self.cs)
        raw = b'Synthetic admission fixture README'
        commit = '1'*40
        ledger['items'][self.cid] = {
            'observed_at':stamp,'state':'prepared','statuses':[200,200,200],
            'source':{'url':f'https://github.com/{name}/blob/{commit}/README.md',
                      'commit_sha':commit,'size':len(raw),
                      'blob_sha':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),
                      'sha256':hashlib.sha256(raw).hexdigest()}}
        R.write(self.root/'discovery/triage-preparation.json',ledger)
        self.ledger = T.load_public(self.root,self.cs)['items']

    def fingerprint(self):
        return R.digest({str(p.relative_to(self.root)):hashlib.sha256(p.read_bytes()).hexdigest()
                         for part in ('registry','discovery')
                         for p in (self.root/part).rglob('*.json')})

    def evidence(self,cid):
        prep = self.ledger[cid]
        src = prep['source']
        return {'url':src['url'],'claim':'Synthetic fixture only; not a real claim.',
                'level':'documented','blob_sha':src['blob_sha'],'locator':'fixture',
                'checked_at':prep['observed_at'][:10],
                'source_type':'primary-document','access':'retrieved'}

    def decision(self,cid=None):
        cid = cid or self.cid
        c = self.cs[cid]
        e = self.evidence(cid)
        r = copy.deepcopy(self.reg.resources['bobert'])
        for k in ('repository_id','evidence_ids','relevance'):
            del r[k]
        r.update(id='fixture-'+c['provider_id'],name='Synthetic test fixture',
                 url='https://github.com/'+c['name']+'/tree/main/fixture',
                 aliases=[],relations=[],parent=None,curated=False,
                 kind='library',last_checked=e['checked_at'],last_verified=e['checked_at'],
                 verification='documented',origins=['review:synthetic-fixture'],
                 assertions=[],legacy_clients=['unknown'],rulesets=['unknown'])
        return {'candidate_id':cid,'decision':'accept','reason':'synthetic fixture',
                'resource':r,'evidence':[e]}

    def changeset(self,*decisions):
        return {'base':A.base(self.reg),'decisions':list(decisions)}

    def test_invalid_accepted_candidate_rejected(self):
        c=self.cs[self.cid]; c['state']='accepted'
        R.write(self.root/'discovery/candidates.json',self.cs)
        with self.assertRaisesRegex(ValueError,'candidate'):
            catalog.load(self.root)

    def test_dangling_and_reverse_links_rejected(self):
        c=self.cs[self.cid];c['resource_ids']=['not-a-real-id']
        R.write(self.root/'discovery/candidates.json',self.cs)
        self.assertIn('candidate/resource identity links disagree',' '.join(self.reg.validate()))

    def test_observation_receipt_membership(self):
        self.cs[self.cid]['observations'][0]['query']='synthetic wrong query'
        R.write(self.root/'discovery/candidates.json',self.cs)
        self.assertIn('candidate observation not in receipt',' '.join(self.reg.validate()))

    def test_bad_second_decision_never_mutates_live_files(self):
        b=self.changeset(self.decision(),{'candidate_id':'github:999999999999999999',
                                          'decision':'reject','reason':'fixture','evidence':[]})
        before=self.fingerprint()
        with self.assertRaises(KeyError):A.apply(self.reg,b)
        self.assertEqual(before,self.fingerprint())
        self.assertNotIn(self.decision()['resource']['id'],self.reg.resources)

    def test_canonical_assertion_and_replay(self):
        d=self.decision()
        ev='ev-'+R.digest(d['evidence'][0])[:24]
        stamp=d['evidence'][0]['checked_at']
        d['resource']['assertions']=[{'id':'fixture-assertion','capability':'replay.decode',
            'scope':{'target':'format','facet':'file-read',
                     'subject_version':{'kind':'exact','value':self.ledger[self.cid]['source']['commit_sha'],'scheme':'git-commit'},
                     'target_version':{'kind':'unspecified','value':None,'scheme':None},
                     'rulesets':['unknown'],'platforms':['unknown'],'constraints':[]},
            'outcome':'supported','verification':'documented','evidence_ids':[ev],
            'last_verified':stamp,'disposition':'current','limitations':['synthetic fixture']}]
        b=self.changeset(d);self.assertEqual(A.apply(self.reg,b),{'applied':1,'replayed':0})
        c=R.load_candidates(self.root)[self.cid]
        self.assertEqual(c['state'],'accepted')
        self.assertEqual(c['resource_ids'],[d['resource']['id']])
        self.assertEqual(self.reg.resources[d['resource']['id']]['assertions'][0]['evidence_ids'],[ev])
        self.assertEqual(c['reviews'][0]['evidence_ids'],[ev])
        self.assertEqual(self.reg.validate(),[])
        before=self.fingerprint()
        self.assertEqual(A.apply(self.reg,b),{'applied':0,'replayed':1})
        self.assertEqual(before,self.fingerprint())

    def test_rejection_binds_evidence_and_retains_observations(self):
        d={'candidate_id':self.cid,'decision':'reject','reason':'synthetic negative fixture',
           'evidence':[self.evidence(self.cid)]}
        before=copy.deepcopy(self.cs[self.cid]['observations'])
        A.apply(self.reg,self.changeset(d))
        c=R.load_candidates(self.root)[self.cid]
        self.assertEqual(c['state'],'rejected')
        self.assertEqual(c['observations'],before)
        self.assertTrue(c['reviews'][0]['evidence_ids'])
        self.assertFalse(self.reg.validate())

    def test_stale_and_duplicate_changeset_refused(self):
        d=self.decision();before=self.fingerprint()
        with self.assertRaisesRegex(ValueError,'duplicate candidate'):
            A.apply(self.reg,self.changeset(d,d))
        b=self.changeset(d);b['base']='0'*64
        with self.assertRaisesRegex(ValueError,'stale admission base'):
            A.apply(self.reg,b)
        self.assertEqual(before,self.fingerprint())

    def test_identity_conflict_refused(self):
        d=self.decision();d['resource']['id']='bobert';before=self.fingerprint()
        with self.assertRaisesRegex(ValueError,'resource identity conflict'):
            A.apply(self.reg,self.changeset(d))
        self.assertEqual(before,self.fingerprint())

    def test_preparation_mismatch_refused(self):
        d=self.decision();d['evidence'][0]['blob_sha']='0'*40;before=self.fingerprint()
        with self.assertRaisesRegex(ValueError,'does not bind'):
            A.apply(self.reg,self.changeset(d))
        self.assertEqual(before,self.fingerprint())

    def test_deferred_review_remains_unresolved_and_can_be_revisited(self):
        d={'candidate_id':self.cid,'decision':'defer','reason':'fixture source requires lineage check'}
        b=self.changeset(d)
        A.apply(self.reg,b)
        c=R.load_candidates(self.root)[self.cid]
        self.assertEqual(c['state'],'unresolved')
        self.assertEqual(c['deferred']['reason'],d['reason'])
        self.assertEqual(A.apply(self.reg,b),{'applied':0,'replayed':1})
        self.assertFalse(self.reg.validate())
        A.apply(self.reg,self.changeset(self.decision()))
        self.assertNotIn('deferred',R.load_candidates(self.root)[self.cid])

    def test_io_failure_after_replace_restores_exact_live_bytes(self):
        d=self.decision();before=self.fingerprint();calls=0
        def fault(dst,value):
            nonlocal calls
            R.write(dst,value)
            if Path(dst).is_relative_to(self.root):
                calls+=1
                if calls==2:raise OSError('injected after replace')
        with patch.object(A,'write',side_effect=fault):
            with self.assertRaisesRegex(OSError,'injected'):
                A.apply(self.reg,self.changeset(d))
        self.assertEqual(calls,2)
        self.assertEqual(before,self.fingerprint())


    def association_fixture(self):
        d = self.decision()
        c = self.cs[self.cid]
        src = self.ledger[self.cid]['source']
        name = 'fixture-admission-package'
        declared = 'fixture/old-admission-demo'
        old = copy.deepcopy(d['resource'])
        old.update(id='fixture-package-resource', url='https://docs.rs/'+name+'/latest/',
                   repository_id=None, relevance='accepted', last_checked='2026-12-12',
                   last_verified='2026-12-12', evidence_ids=[self.reg.add_evidence(dict(self.evidence(self.cid),
                       url='https://docs.rs/'+name+'/latest/',blob_sha=None,
                       source_type='package-registry',locator='synthetic package record',
                       checked_at='2026-12-12'))])
        self.reg.save('resources',old)
        ev = self.evidence(self.cid)
        identity = [
            dict(ev,url='https://crates.io/api/v1/crates/'+name,blob_sha=None,
                 source_type='package-registry',locator='crate.repository',
                 identity={'kind':'cargo-registry','name':name,'repository':declared}),
            dict(ev,url=src['url'].rsplit('/',1)[0]+'/Cargo.toml',blob_sha='b'*40,
                 locator='package',identity={'kind':'cargo-manifest','name':name,
                 'version':'1.0.0','repository':declared}),
            dict(ev,url='https://api.github.com/repos/'+declared,blob_sha=None,
                 source_type='repository-metadata',locator='id, full_name',
                 identity={'kind':'github-repository','requested':declared,
                 'path':c['name'],'provider_id':c['provider_id']})]
        return old, {'candidate_id':self.cid,'decision':'associate','resource_id':old['id'],
                     'reason':'synthetic package and repository observations',
                     'evidence':[ev,*identity]}

    def test_association_preserves_resource_and_replays(self):
        old,d = self.association_fixture()
        before = self.fingerprint()
        rejected = copy.deepcopy(self.decision())
        rejected['resource'].update(id=old['id'],url=old['url'])
        with self.assertRaisesRegex(ValueError,'resource identity conflict'):
            A.apply(self.reg,self.changeset(rejected))
        self.assertEqual(before,self.fingerprint())
        batch = self.changeset(d)
        self.assertEqual(A.apply(self.reg,batch),{'applied':1,'replayed':0})
        new = self.reg.resources[old['id']]
        self.assertEqual({k:v for k,v in old.items() if k not in ('repository_id','evidence_ids','last_checked')},
                         {k:v for k,v in new.items() if k not in ('repository_id','evidence_ids','last_checked')})
        self.assertTrue(set(old['evidence_ids']) < set(new['evidence_ids']))
        self.assertEqual(new['last_checked'],max(e['checked_at'] for e in d['evidence']))
        self.assertGreater(new['last_checked'],old['last_checked'])
        c = R.load_candidates(self.root)[self.cid]
        self.assertEqual(c['resource_ids'],[old['id']])
        self.assertEqual(c['state'],'accepted')
        self.assertEqual(self.reg.validate(),[])
        before = self.fingerprint()
        self.assertEqual(A.apply(self.reg,batch),{'applied':0,'replayed':1})
        self.assertEqual(before,self.fingerprint())

    def test_association_refuses_duplicate_published_package_and_wrong_target(self):
        old,d = self.association_fixture()
        before = self.fingerprint()
        create = self.decision()
        create['evidence'] = d['evidence']
        with self.assertRaisesRegex(ValueError,'duplicate published package identity'):
            A.apply(self.reg,self.changeset(create))
        self.assertEqual(before,self.fingerprint())
        for target,pattern in [('missing-fixture','unknown association resource'),
                               ('bobert','different package identity')]:
            wrong = dict(d,resource_id=target)
            with self.assertRaisesRegex(ValueError,pattern):
                A.apply(self.reg,self.changeset(wrong))
            self.assertEqual(before,self.fingerprint())
        stale = self.changeset(d)
        stale['base']='0'*64
        with self.assertRaisesRegex(ValueError,'stale admission base'):
            A.apply(self.reg,stale)
        self.assertEqual(before,self.fingerprint())

    def test_accepted_repository_can_admit_distinct_published_package_and_replay_history(self):
        old, first = self.association_fixture()
        batch1 = self.changeset(first)
        A.apply(self.reg,batch1)
        before = self.fingerprint()
        unbound = self.decision()
        with self.assertRaisesRegex(ValueError,'additional resource requires'):
            A.apply(self.reg,self.changeset(unbound))
        self.assertEqual(self.fingerprint(),before)
        second = self.decision()
        second['resource']['url'] = 'https://docs.rs/fixture-second-package/latest/'
        second['evidence'] = copy.deepcopy(first['evidence'])
        for e in second['evidence']:
            f=e.get('identity',{})
            if f.get('kind') in ('cargo-registry','cargo-manifest'):
                f['name']='fixture-second-package'
                if f['kind']=='cargo-registry':
                    e['url']='https://crates.io/api/v1/crates/fixture-second-package'
                else:
                    e['url']=e['url'].replace('/Cargo.toml','/other/Cargo.toml')
                    e['blob_sha']='c'*40
        batch2 = self.changeset(second)
        self.assertEqual(A.apply(self.reg,batch2),{'applied':1,'replayed':0})
        c=R.load_candidates(self.root)[self.cid]
        self.assertEqual(set(c['resource_ids']),{old['id'],second['resource']['id']})
        self.assertEqual([r['resource_id'] for r in c['reviews']],
                         [old['id'],second['resource']['id']])
        self.assertEqual(self.reg.validate(),[])
        before=self.fingerprint()
        for batch in (batch1,batch2):
            self.assertEqual(A.apply(self.reg,batch),{'applied':0,'replayed':1})
        self.assertEqual(self.fingerprint(),before)
        # Review provenance may not be attributed to another linked resource.
        cs=R.load_candidates(self.root)
        cs[self.cid]['reviews'][1]['resource_id']=old['id']
        R.write(self.root/'discovery/candidates.json',cs)
        self.assertIn('outside target resource',' '.join(self.reg.validate()))

    def test_accepted_repository_allows_explicit_component_not_repository_reject(self):
        first=self.decision()
        A.apply(self.reg,self.changeset(first))
        second=self.decision()
        second['resource'].update(id='fixture-child-component',kind='component',
             parent=first['resource']['id'],url=first['resource']['url']+'/child',
             relations=[{'type':'component-of','target':first['resource']['id']}])
        A.apply(self.reg,self.changeset(second))
        self.assertEqual(len(R.load_candidates(self.root)[self.cid]['reviews']),2)
        rejected={'candidate_id':self.cid,'decision':'reject','reason':'fixture',
                  'evidence':[self.evidence(self.cid)]}
        before=self.fingerprint()
        with self.assertRaisesRegex(ValueError,'terminal or conflicting'):
            A.apply(self.reg,self.changeset(rejected))
        self.assertEqual(self.fingerprint(),before)

    def test_association_io_failure_restores_exact_live_bytes(self):
        old,d = self.association_fixture()
        before = self.fingerprint()
        calls=0
        def fault(dst,value):
            nonlocal calls
            R.write(dst,value)
            if Path(dst).is_relative_to(self.root):
                calls+=1
                if calls==2:
                    raise OSError('injected association failure')
        with patch.object(A,'write',side_effect=fault):
            with self.assertRaisesRegex(OSError,'injected association failure'):
                A.apply(self.reg,self.changeset(d))
        self.assertEqual(before,self.fingerprint())
        self.assertEqual(self.reg.resources[old['id']],old)


if __name__ == '__main__':
    unittest.main()
