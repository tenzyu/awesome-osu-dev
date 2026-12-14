import json
import subprocess
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT=Path(__file__).resolve().parents[1]


class QueryContractTest(unittest.TestCase):
    def test_schema_runtime_differential(self):
        schema=json.loads((ROOT/'schemas/query.json').read_text())
        validator=Draft202012Validator(schema,format_checker=FormatChecker())
        plans=[{}, {'text':None}, {'filters':{'compatibility':{'rulesets':[]}}},
               {'filters':{'pushed_after':'2026-02-31'}},
               {'capabilities':['replay.decode','replay.decode']},
               {'filters':{'pushed_after':'2024-02-29'}},
               {'filters':{'pushed_after':'2025-02-29'}},
               {'text':'\U0001f600'*8192}, {'text':'\U0001f600'*8193}]
        def visit(node,path=()):
            if '$ref' in node:
                node=schema['$defs'][node['$ref'].split('/')[-1]]
            def at(value):
                for key in reversed(path):
                    value={key:value}
                return value
            if path:
                values=[None,False,0,-1,501,'',[],{},['std'],['replay.decode'],
                        'relevance','documented','separate','resource']
                values+=node.get('enum',[])
                if path[-1]=='pushed_after':values+=['2026-01-01','0000-01-01']
                plans.extend(at(v) for v in values)
            for key,child in node.get('properties',{}).items():
                visit(child,(*path,key))
        visit(schema)
        # Domain-specific capability membership and inverted bounds are separate
        # from structural conformance; choose valid capability IDs in this corpus.
        expected=[]
        for p in plans:
            expected.append(validator.is_valid(p) and
                all(c=='replay.decode' for c in p.get('capabilities',[]) if isinstance(c,str))
                if isinstance(p.get('capabilities',[]),list) else False)
        script="""import fs from 'node:fs';
import {validateQuery} from './site/search.mjs';
const s=JSON.parse(fs.readFileSync('site/data.json','utf8'));
const plans=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(plans.map(p=>{try{validateQuery(p,s);return true}catch{return false}})));
"""
        result=subprocess.run(['node','--input-type=module','-e',script],cwd=ROOT,
                              input=json.dumps(plans),text=True,capture_output=True,check=True)
        actual=json.loads(result.stdout)
        self.assertEqual(len(actual),len(plans))
        self.assertEqual([(p,a,b) for p,a,b in zip(plans,expected,actual) if a!=b],[])
        self.assertEqual(json.loads((ROOT/'site/data.json').read_text())['query_schema'],schema)


if __name__=='__main__':
    unittest.main()
