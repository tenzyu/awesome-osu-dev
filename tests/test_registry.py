import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'evals'))
import registry as R
import maintenance as M
import run_llm
AT='2099-01-02T00:00:00Z'
BEFORE='2099-01-01T00:00:00Z'
class FakeAPI:
    def __init__(self,responses,budget=100):self.responses=list(responses);self.remaining=budget;self.used=0;self.calls=[];self.blocked=False
    def get(self,path,etag=None):
        if not self.remaining:raise M.BudgetExhausted()
        self.remaining-=1;self.used+=1;self.calls.append((path,etag));return self.responses.pop(0)
def ok(x,headers=None):return (200,x,headers or {},None)
def item(i,name=None):return {'id':i,'full_name':name or f'fixture/repo-{i}','private':False,'stargazers_count':0,'description':'fixture'}
def page(total,items,incomplete=False):return ok({'total_count':total,'incomplete_results':incomplete,'items':items})
class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        for d in ('registry','schemas','discovery'):shutil.copytree(ROOT/d,self.root/d)
        self.reg=R.Registry(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_original_resource_fields_and_evidence_retained(self):
        old=R.read(ROOT/'experiments/registry-v3/fixtures/catalog-index.json')['records'];self.assertEqual(len(old),264)
        for e in old:
            x=self.reg.resources[e['id']];rid=x['repository_id']
            if e['repository']:
                repo=self.reg.repos[rid];self.assertIn(e['repository'].casefold(),{repo['path'].casefold(),*(p.casefold() for p in repo['aliases'])})
            for ev in e['evidence']:
                self.assertIn('ev-'+R.digest(ev)[:24],self.reg.evidence, e['id'])
            # Historical fields remain in the frozen v2 fixture. Live resource
            # descriptions, support claims and evidence membership may be reviewed.
    def test_provider_rename_preserves_resource_id(self):
        repo=self.reg.by_path('MaxOhn/rosu-map')[0];rid=repo['id'];r=self.reg.resolve_repo('fixture/renamed-map',repo['provider_id'],'MaxOhn/rosu-map');self.assertEqual(rid,r['id']);self.assertIn('MaxOhn/rosu-map',r['aliases']);self.assertEqual(self.reg.resources['rosu-map']['repository_id'],rid)
    def test_path_reuse_conflict_no_merge(self):
        repo=self.reg.by_path('MaxOhn/rosu-map')[0]
        with self.assertRaisesRegex(ValueError,'identity conflict'):self.reg.resolve_repo(repo['path'],'987654321123')
        self.assertEqual(self.reg.by_path(repo['path'])[0],repo)
    def test_fork_distinct(self):
        fork=self.reg.by_path('xuan-yuan159/osulazer-collection-view')[0];parent=self.reg.repos[fork['fork_of']];self.assertNotEqual(fork['provider_id'],parent['provider_id']);self.assertNotEqual(fork['id'],parent['id'])
    def test_known_zero_distinct_unknown(self):
        repo=R.new_repo('fixture/zero');self.assertIsNone(R.obs(repo,'stars'));repo['observations']['stars']={'value':0};self.assertEqual(R.obs(repo,'stars'),0)
    def test_metadata_observation_receipt_required(self):
        repo=self.reg.by_path('token03/bobert')[0];repo['observations']['stars']['receipt']='ev-absent';self.assertIn('missing observation receipt','\n'.join(self.reg.validate()))
    def test_assertion_scope_evidence_gate(self):
        r=self.reg.resources['osr-rs'];r['assertions'][0]['evidence_ids']=[];self.assertIn('unsupported assertion','\n'.join(self.reg.validate()))
    def test_refresh_failure_preserves_success(self):
        old=copy.deepcopy(self.reg.by_path('remeliah/osr-rs')[0]);api=FakeAPI([(404,None,{},'HTTP 404')]);counts=M.refresh(self.reg,api,only=[old['path']],force=True,at=AT);new=self.reg.by_path(old['path'])[0];self.assertEqual(counts,{'not-found-or-hidden':1});self.assertEqual(new['observations'],old['observations']);self.assertEqual(new['attempts']['repository']['state'],'not-found-or-hidden')
    def test_refresh_confirmed_304_only_revalidates_fields(self):
        repo=self.reg.by_path('remeliah/osr-rs')[0];repo['observations']['stars']['value']=0;old=copy.deepcopy(repo['observations']);M.attempt(repo,'repository','ok',BEFORE,'https://api.github.com/repos/remeliah/osr-rs','W/"x"',fields=['stars']);self.reg.save('repositories',repo)
        api=FakeAPI([(304,None,{},None)],budget=1);M.refresh(self.reg,api,only=[repo['path']],force=True,at=AT);new=self.reg.by_path(repo['path'])[0];self.assertEqual(new['observations']['stars']['value'],0);self.assertEqual(new['observations']['stars']['observed_at'],AT);self.assertEqual(new['observations']['pushed_at'],old['pushed_at']);self.assertEqual(api.calls[0][1],'W/"x"')
    def test_release_failure_does_not_clear_previous_release(self):
        old=copy.deepcopy(self.reg.by_path('ppy/osu')[0]);api=FakeAPI([ok({'id':22456440,'full_name':'ppy/osu','stargazers_count':19682,'default_branch':'master','archived':False}),(404,None,{},'HTTP 404')],budget=2);M.refresh(self.reg,api,only=[old['path']],force=True,at=AT);new=self.reg.by_path(old['path'])[0];self.assertEqual(new['observations']['latest_release'],old['observations']['latest_release']);self.assertEqual(new['attempts']['release']['state'],'not-found-or-hidden')
    def test_refresh_200_zero_and_release_and_head(self):
        path='remeliah/osr-rs';api=FakeAPI([ok({'id':1301533412,'full_name':path,'stargazers_count':0,'forks_count':0,'archived':False,'default_branch':'main','license':{'spdx_id':'MIT'}},{'etag':'abc'}),ok({'tag_name':'v0.1','published_at':AT,'draft':False,'prerelease':False}),ok({'sha':'a'*40,'commit':{'committer':{'date':AT}}})]);self.assertEqual(M.refresh(self.reg,api,only=[path],force=True,at=AT),{'ok':3});r=self.reg.by_path(path)[0];self.assertEqual(R.obs(r,'stars'),0);self.assertEqual(R.obs(r,'latest_release')['tag'],'v0.1');self.assertEqual(R.obs(r,'default_branch_head'),'a'*40);self.assertFalse(self.reg.validate())
    def test_discover_partition_over_limit(self):
        api=FakeAPI([page(1001,[item(99991)]),page(1,[item(99991)]),page(1,[item(99992)])]);p=self.root/'discovery/checkpoints/test.json';res=M.discover(self.reg,api,['osu fork:true'],'2026-01-01','2026-01-02',p,AT);self.assertEqual(res['tasks'],{'split':1,'complete':2});self.assertIn('created%3A2026-01-01..2026-01-01',api.calls[1][0]);cs=M.load_candidates(self.root);self.assertEqual(len(cs['github:99991']['observations']),2);self.assertEqual(cs['github:99992']['state'],'unresolved')
    def test_discovery_resume_pagination(self):
        p=self.root/'discovery/checkpoints/test.json';q=['osu fork:true'];api=FakeAPI([page(101,[item(500000+i) for i in range(100)])],budget=1);a=M.discover(self.reg,api,q,'2026-01-01','2026-01-01',p,AT);self.assertEqual(a['tasks'],{'pending':1});api2=FakeAPI([page(101,[item(500100)])]);b=M.discover(self.reg,api2,q,'2026-01-01','2026-01-01',p,AT);self.assertEqual(b['tasks'],{'complete':1});self.assertIn('page=2',api2.calls[0][0]);self.assertIn('github:500100',M.load_candidates(self.root))
    def test_incomplete_single_day_censored(self):
        p=self.root/'discovery/checkpoints/test.json';a=M.discover(self.reg,FakeAPI([page(1,[item(99999)],True)]),['osu'],'2026-01-01','2026-01-01',p,AT);self.assertEqual(a['tasks'],{'censored':1})
    def test_candidate_rejection_has_reason_and_keeps_receipt(self):
        cs=M.load_candidates(self.root);cid=next(k for k,v in cs.items() if v['state']=='unresolved' and not v['resource_ids']);M.admit(self.reg,[{'candidate_id':cid,'decision':'reject','reason':'fixture policy test'}]);c=M.load_candidates(self.root)[cid];self.assertEqual(c['state'],'rejected');self.assertTrue(c['observations'])
    def test_no_api_arbitrary_destination(self):
        with self.assertRaisesRegex(ValueError,'non-allowlisted'):M.GitHub(budget=1,token='').get('https://example.com/')

class LLMContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.snap=R.read(ROOT/'site/data.json');cls.case=next(c for c in R.read(ROOT/'evals/cases.json')['cases'] if c['id']=='q01');cls.r=next(x for x in cls.snap['records'] if x['id']=='osr-rs')
    def good(self):
        a=next(x for x in self.r['assertions'] if x['scope']['target']=='lazer' and x['capability']=='replay.decode');s=a['scope'];claim={'assertion_id':a['id'],'outcome':a['outcome'],'target':s['target'],'facet':s['facet'],'target_version':s['target_version']['value'],'subject_version':s['subject_version']['value'],'rulesets':s['rulesets'],'platforms':s['platforms'],'constraints':s['constraints']};return {'selected':[{'ref':self.r['id'],'citations':a['evidence_ids'],'claims':[claim]}],'global_absence_claim':False}
    def test_good(self):
        r=run_llm.score_answer(self.case,self.good(),self.snap,['osr-rs']);self.assertEqual(r['required_recall'],1);self.assertEqual(r['unsupported_claims'],0);self.assertEqual(r['bad_citations'],0)
    def test_false_version_detected(self):
        x=self.good();x['selected'][0]['claims'][0]['target_version']='2099.1';r=run_llm.score_answer(self.case,x,self.snap,['osr-rs']);self.assertEqual(r['unsupported_claims'],1)
    def test_wrong_source_and_absence(self):
        x=self.good();x['selected'][0]['citations']=['https://example.org/'];x['global_absence_claim']=True;r=run_llm.score_answer(self.case,x,self.snap,[]);self.assertEqual(r['bad_citations'],1);self.assertEqual(r['outside_context'],1);self.assertTrue(r['global_absence_claim'])
    def test_unresolved_not_fabrication(self):
        x=self.good();x['selected'][0]['ref']='not-a-known-resource';r=run_llm.score_answer(self.case,x,self.snap,[]);self.assertEqual(r['unresolved_references'],['not-a-known-resource']);self.assertEqual(r['required_recall'],0)
if __name__=='__main__':unittest.main()
