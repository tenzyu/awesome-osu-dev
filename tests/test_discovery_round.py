import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import catalog
from discovery_round import audit_round, render_round

class DiscoveryRoundTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t,cls.s,cls.records=catalog.load()
        cls.log=catalog.read_json(ROOT/'docs/research/round-v2.json')
        cls.snapshot=cls.log['end_snapshot']
    def test_round_actual(self):
        s=audit_round(self.log,self.snapshot)
        self.assertEqual(s['new'],len(self.snapshot)-s['baseline'])
        self.assertGreater(s['distinct'],s['verified'])
    def test_duplicate_or_missing_hit(self):
        d=copy.deepcopy(self.log);d['query_results'][0]['raw_count']+=1
        with self.assertRaisesRegex(ValueError,'query count'):audit_round(d,self.snapshot)
    def test_wrong_identity(self):
        d=copy.deepcopy(self.log);d['query_results'][0]['record_ids'][0]='bobert'
        with self.assertRaisesRegex(ValueError,'identity'):audit_round(d,self.snapshot)
    def test_fabricated_promotion(self):
        d=copy.deepcopy(self.log);d['diff']['promoted_ids'].append('bobert')
        with self.assertRaisesRegex(ValueError,'promotion'):audit_round(d,self.snapshot)
    def test_wrong_novelty_count(self):
        d=copy.deepcopy(self.log);d['query_results'][0]['new_repo_tokens_vs_baseline_and_previous_queries']-=1
        with self.assertRaisesRegex(ValueError,'marginal discovery'):audit_round(d,self.snapshot)
    def test_no_evidence_for_retrieval(self):
        d=copy.deepcopy(self.log);d['primary_retrievals'][0]['source']='https://example.org/not-our-evidence'
        with self.assertRaisesRegex(ValueError,'unlinked primary'):audit_round(d,self.snapshot)
    def test_confirmed_fork_not_recommended(self):
        a={r['id']:r for r in self.records}
        f=a['lead-486c-osr-parser'];self.assertFalse(f['curated']);self.assertIn({'type':'fork-of','target':'sailor-osr-parser'},f['relations'])
        self.assertIn({'type':'superseded-by','target':'mapset-verifier'},a['lead-hiviexd-mvtaikochecks']['relations'])
        self.assertFalse(a['lead-p-720-mosu']['curated'])

    def test_future_record_additions_preserve_history(self):
        records=copy.deepcopy(self.records)
        extra=copy.deepcopy(records[0]);extra['id']='future-entry';records.append(extra)
        self.assertEqual(render_round(self.log,self.records,self.t),render_round(self.log,records,self.t))
