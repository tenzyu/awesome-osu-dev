import copy
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import catalog
import check_links

class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.tax,cls.schema,cls.entries=catalog.load()
    def copy(self):return copy.deepcopy(self.entries)
    def errors(self,entries):return '\n'.join(catalog.validate(self.tax,self.schema,entries))
    def record(self,entries,id):return next(x for x in entries if x['id']==id)
    def test_actual_catalog(self):self.assertEqual(self.errors(self.entries),'')
    def test_duplicate_url(self):
        e=self.copy(); a=copy.deepcopy(self.record(e,'bobert'));a['id']='bobert-duplicate';a['url']='https://GITHUB.com/TOKEN03/BOBERT.git/';e.append(a)
        self.assertIn('duplicate resource URL',self.errors(e))
    def test_duplicate_id(self):
        e=self.copy();e.append(copy.deepcopy(e[0]));self.assertIn('duplicate ID',self.errors(e))
    def test_duplicate_alias(self):
        e=self.copy();e[0]['aliases'].append('same-alias');e[1]['aliases'].append('Same-Alias');self.assertIn('duplicate explicit alias',self.errors(e))
    def test_unknown_category(self):
        e=self.copy();e[0]['category']='not-a-category';self.assertTrue(self.errors(e))
    def test_unverified_recommendation(self):
        e=self.copy();r=e[0];r['verification']='discovered';r['curated']=True;self.assertIn('ineligible curated record',self.errors(e))
    def test_documentation_not_source(self):
        e=self.copy();a=self.record(e,'bobert');a['verification']='source-verified';self.assertIn('source verification requires',self.errors(e))
    def test_missing_parent(self):
        e=self.copy();a=self.record(e,'bobert-tokens');a['parent']='absent';self.assertIn('missing parent',self.errors(e))
    def test_parent_cycle(self):
        e=self.copy();a=self.record(e,'bobert');a['parent']='bobert-tokens';a['relations'].append({'type':'component-of','target':'bobert-tokens'});self.assertIn('component parent cycle',self.errors(e))
    def test_dangling_relation(self):
        e=self.copy();e[0]['relations'].append({'type':'depends-on','target':'absent'});self.assertIn('invalid relation',self.errors(e))
    def test_fake_exec(self):
        e=self.copy();self.record(e,'bobert')['verification']='execution-verified';self.assertIn('execution verification requires',self.errors(e))
    def test_schema_unknown_field(self):
        e=self.copy();e[0]['unrecognized_field']=True;self.assertIn('Additional properties',self.errors(e))
    def test_determinism_and_current_projections(self):
        a=catalog.projections(self.tax,self.entries);b=catalog.projections(self.tax,list(reversed(self.entries)))
        self.assertEqual(a,b)
        for k,v in a.items():self.assertEqual((ROOT/k).read_text(encoding='utf-8'),v)
    def test_stale_generated_output_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'README.md').write_text('stale')
            with patch.object(catalog,'ROOT',root), patch.object(catalog,'load',return_value=(self.tax,self.schema,self.entries)), patch.object(catalog,'projections',return_value={'README.md':'expected'}):
                self.assertEqual(catalog.main(['check']),1)
                self.assertEqual(catalog.main(['build']),0)
                self.assertEqual(catalog.main(['check']),0)
    def test_curated_markdown_count(self):
        lines=catalog.markdown_readme(self.tax,self.entries).splitlines();resource_lines=[x for x in lines if x.startswith('- [') and '](' in x and ' - ' in x]
        self.assertEqual(len(resource_lines),sum(x['curated'] for x in self.entries)+len(catalog.RELATED))
        for e in self.entries:
            if e['verification']=='discovered':self.assertNotIn(catalog.link(e['name'],e['url'])+' - ', '\n'.join(resource_lines))
    def test_capability_regressions(self):
        # Representative discovery tasks, not a separate search service.
        for tag,ids in [('token-level',{'bobert-tokens'}),('reference-engine',{'nuget-game'}),('local-embedding',{'cm3p-local','cm3p-dataset'}),('clock',{'framed-clock','perfetto'})]:
            found={e['id'] for e in self.entries if tag in e['tags']};self.assertTrue(ids<=found,(tag,ids-found))
        self.assertEqual(self.record(self.entries,'parsecore')['status'],'archived')
        self.assertFalse(self.record(self.entries,'o2lazer')['curated'])
    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json';p.write_text('{"id":1,"id":2}');
            with self.assertRaisesRegex(ValueError,'duplicate JSON key'):catalog.read_json(p)

class LinkTest(unittest.TestCase):
    def test_fallback_head_false_404(self):
        def f(url,m):return 404 if m=='HEAD' else 200
        self.assertEqual(check_links.check_one('https://example.com',f)['state'],'ok')
    def test_404(self):self.assertEqual(check_links.check_one('https://example.com',lambda u,m:404)['state'],'broken')
    def test_rate_limit(self):self.assertEqual(check_links.check_one('https://example.com',lambda u,m:429)['state'],'inconclusive')
    def test_offline(self):
        def f(u,m):raise OSError('DNS')
        self.assertEqual(check_links.check_one('https://example.com',f)['state'],'inconclusive')
    def test_nonpublic(self):
        with patch('socket.getaddrinfo',return_value=[(None,None,None,None,('127.0.0.1',443))]):
            with self.assertRaisesRegex(ValueError,'non-public'):check_links.safe_addresses('test.invalid')
    def test_unsupported_scheme(self):
        with self.assertRaisesRegex(ValueError,'unsafe'):check_links.probe('http://example.com')

if __name__=='__main__':unittest.main()
