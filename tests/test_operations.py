import base64, copy, hashlib, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import operations as O
import registry as R
import maintenance as M
import pages
import publication as P

class RollingTest(unittest.TestCase):
    def test_partial_resume_then_advance_and_censored_history(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);q=['osu stars:0 fork:true'];state,a=O.choose_window(root,q,'2026-12-12')
            self.assertEqual(a['plan']['start'],'2008-01-01');R.write(root/'discovery/rolling.json',state)
            R.write(root/a['checkpoint'],{'plan':a['plan'],'plan_hash':R.digest(a['plan']),'tasks':[{'state':'pending'}]})
            self.assertEqual(O.choose_window(root,q,'2026-12-15')[1],a)
            R.write(root/a['checkpoint'],{'plan':a['plan'],'plan_hash':R.digest(a['plan']),'tasks':[{'state':'complete'},{'state':'censored'}]})
            state,b=O.choose_window(root,q,'2026-12-15');self.assertEqual(b['plan']['start'],'2026-12-06');self.assertEqual(b['plan']['end'],'2026-12-15');self.assertEqual(state['history'][0]['censored'],1)
            self.assertNotEqual(b['checkpoint'],a['checkpoint'])
    def test_no_new_window_same_date_and_new_query_restarts(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);state,a=O.choose_window(root,['osu'],'2026-12-12');R.write(root/'discovery/rolling.json',state);R.write(root/a['checkpoint'],{'plan':a['plan'],'plan_hash':R.digest(a['plan']),'tasks':[{'state':'complete'}]})
            self.assertIsNone(O.choose_window(root,['osu'],'2026-12-12')[1]);self.assertEqual(O.choose_window(root,['osu fork:true'],'2026-12-12')[1]['plan']['start'],'2008-01-01')
    def test_bad_checkpoint_cannot_be_resumed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);state,a=O.choose_window(root,['osu'],'2026-12-12');R.write(root/'discovery/rolling.json',state);R.write(root/a['checkpoint'],{'plan':a['plan'],'plan_hash':'wrong','tasks':[{'state':'pending'}]})
            with self.assertRaises(ValueError):O.choose_window(root,['osu'],'2026-12-13')

    def test_cycle_counts_only_valid_new_page_and_persists_checkpoint(self):
        class API:
            def __init__(self,replies):self.replies=list(replies);self.used=0;self.remaining=len(replies);self.blocked=False
            def get(self,path,etag=None):
                if not self.remaining:raise M.BudgetExhausted()
                self.used+=1;self.remaining-=1;return self.replies.pop(0)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            # The rolling-plan test must start with its own discovery state,
            # not the real checkpoint advanced by the maintenance job.
            for f in ('registry','schemas'):shutil.copytree(ROOT/f,root/f)
            R.write(root/'discovery/queries.json',{'queries':['osu stars:0 fork:true']})
            reg=R.Registry(root)
            # Malformed 200 must not count as a successful observation or permit a PR.
            a=O.cycle(reg,API([(200,{}, {},None)]),API([]),'2026-12-12','2026-12-13')
            self.assertEqual(a['successful_observations'],0)
            b=O.cycle(reg,API([(200,{'total_count':1,'incomplete_results':False,'items':[{'id':99990019,'full_name':'fixture/long-tail','private':False,'visibility':'public','stargazers_count':0}]},{},None)]),API([]),'2026-12-15','2026-12-13')
            self.assertEqual(a['discovery']['checkpoint'],b['discovery']['checkpoint'])
            self.assertEqual(b['successful_observations'],1);self.assertEqual(b['discovery']['tasks'],{'complete':1})
            self.assertIn('github:99990019',M.load_candidates(root))
            # No new discovery or metadata requests; preparation alone can make
            # a real reviewable observation, but cannot admit the candidate.
            raw=b'Fixture README'
            blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
            payload={'id':99990019,'full_name':'fixture/long-tail','private':False,
                     'visibility':'public','default_branch':'main'}
            doc={'path':'README.md','sha':blob,'size':len(raw),'encoding':'base64',
                 'content':base64.b64encode(raw).decode()}
            api=API([(200,payload,{},None),(200,{'sha':'a'*40},{},None),(200,doc,{},None)])
            c=O.cycle(reg,API([]),API([]),'2026-12-15','2026-12-15',triage_api=api)
            self.assertEqual(c['successful_observations'],1)
            self.assertEqual(c['triage']['prepared_this_run'],1)
            self.assertEqual(M.load_candidates(root)['github:99990019']['state'],'unresolved')
            self.assertEqual(c['requests']['triage'],3)
            # A blocked earlier endpoint must not trigger another client.
            blocked=API([]);blocked.blocked=True
            untouched=API([(200,payload,{},None)]*3)
            d=O.cycle(reg,API([]),blocked,'2026-12-15','2026-12-15',triage_api=untouched)
            self.assertEqual(d['triage']['skipped'],'earlier-api-blocked')
            self.assertEqual(untouched.used,0)
            self.assertEqual(d['successful_observations'],0)

    def test_metadata_quality_distinguishes_aged_and_unknown(self):
        # No assertions about current stars or wall clock.
        a=R.new_repo('fixture/a');b=R.new_repo('fixture/b');c=R.new_repo('fixture/c')
        a['observations']['stars']={'value':0,'observed_at':'2026-01-01','receipt':'unused'}
        b['observations']['stars']={'value':1,'observed_at':'2026-01-09','receipt':'unused'}
        q=R.Registry(ROOT).metadata_quality([a,b,c]);self.assertEqual(q['fields']['stars'],{'fresh':1,'stale':1,'unknown':1})

class PagesTest(unittest.TestCase):
    def test_staged_assets_exact_manifest_and_source_links(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);m=pages.stage(ROOT,out,'fixture/registry','a'*40)
            self.assertEqual(set(p.name for p in out.iterdir()),set(pages.ASSETS)|{'.nojekyll','source-manifest.json','llms.txt'})
            for f,h in m['files'].items():self.assertEqual(hashlib.sha256((out/f).read_bytes()).hexdigest(),h)
            self.assertEqual(R.read(out/'data.json')['snapshot_id'],m['snapshot_id'])
            for html in ('index.html','catalog.html'):
                self.assertIn('https://github.com/fixture/registry/blob/'+'a'*40+'/README.md',(out/html).read_text())
            with self.assertRaises(ValueError):pages.stage(ROOT,out,'fixture/registry','a'*40)
    def test_rejects_injected_repository_or_non_commit(self):
        with tempfile.TemporaryDirectory() as d:
            for repo,sha in [('x/y?z','a'*40),('x/y','main')]:
                with self.assertRaises(ValueError):pages.stage(ROOT,Path(d),repo,sha)

class PublicationTest(unittest.TestCase):
    def test_only_review_paths(self):
        for p in ['registry/resources/a.json','discovery/checkpoints/x.json','site/catalog.html','README.md']:self.assertTrue(P.allowed(p))
        for p in ['scripts/maintenance.py','.github/workflows/maintenance.yml','site/app.mjs','registry/../evil.json','registry/.env','registry/x.sh','registry/x.pem','docs/usage.md']:self.assertFalse(P.allowed(p),p)
    def test_staged_patch_and_disallowed_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def git(*args):subprocess.check_call(['git',*args],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            git('init');(root/'registry').mkdir();(root/'registry/a.json').write_text('{}');git('add','registry/a.json');self.assertEqual(P.check_staged(root),1)
            (root/'script.sh').write_text('echo test');git('add','script.sh')
            with self.assertRaises(ValueError):P.check_staged(root)
    def test_patch_guard_rejects_code_before_apply(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);subprocess.check_call(['git','init','-q'],cwd=root)
            (root/'registry').mkdir();(root/'registry/a.json').write_text('{}\n')
            subprocess.check_call(['git','add','registry/a.json'],cwd=root)
            patch=root/'review.patch';patch.write_bytes(subprocess.check_output(['git','diff','--cached','--binary'],cwd=root))
            self.assertEqual(P.check_patch(patch,root),1)
            (root/'scripts').mkdir();(root/'scripts/publication.py').write_text('raise SystemExit(0)\n')
            subprocess.check_call(['git','add','scripts/publication.py'],cwd=root)
            patch.write_bytes(subprocess.check_output(['git','diff','--cached','--binary'],cwd=root))
            with self.assertRaises(ValueError):P.check_patch(patch,root)
    def test_heuristic_negative_control(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'readme.txt').write_text('ghp_'+'x'*36)
            self.assertEqual(P.audit(root)[1],[('readme.txt','github-token')])
    def test_nonpublic_parent_not_written(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for f in ('registry','schemas','discovery'):shutil.copytree(ROOT/f,root/f)
            reg=R.Registry(root);body={'full_name':'fixture/public','id':99990001,'private':False,'visibility':'public','parent':{'id':99990002,'full_name':'fixture/private-parent','private':True,'visibility':'private'}}
            repo=M.apply_repo_body(reg,'fixture/public',body,'2026-12-13');self.assertIsNone(repo['fork_of']);self.assertEqual(reg.by_path('fixture/private-parent'),[])
            self.assertFalse(any('fixture/private-parent' in e['claim'] for e in reg.evidence.values()))
