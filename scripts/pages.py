#!/usr/bin/env python3
"""Stage the public site only, with provenance links pinned to the deployed commit."""
import argparse
import hashlib
import re
import shutil
from pathlib import Path
from registry import ROOT, read, write, valid_path

ASSETS = ('index.html','catalog.html','app.mjs','search.mjs','style.css','data.json','manifest.json')
NAV = ('README.md','docs/coverage.md','docs/usage.md')


def stage(root, output, repository, revision):
    if not valid_path(repository) or not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('expected a GitHub owner/repo and 40-hex commit SHA')
    if output.exists() and any(output.iterdir()):
        raise ValueError('output must be empty; never overwrite an existing tree')
    output.mkdir(parents=True, exist_ok=True)
    source_manifest=read(root/'site/manifest.json')
    for name in ASSETS:
        src=root/'site'/name
        if src.is_symlink() or not src.is_file():
            raise ValueError('invalid static asset: '+name)
        if name!='manifest.json' and hashlib.sha256(src.read_bytes()).hexdigest()!=source_manifest['files'].get('site/'+name):
            raise ValueError('stale source asset: '+name)
        if name.endswith('.html'):
            text=src.read_text(encoding='utf-8')
            for path in NAV:
                anchor='href="../'+path+'"'
                if text.count(anchor)!=1:raise ValueError('missing or ambiguous nav link '+path)
                text=text.replace(anchor,f'href="https://github.com/{repository}/blob/{revision}/{path}"')
            (output/name).write_text(text,encoding='utf-8')
        else:
            shutil.copyfile(src,output/name)
    # The runtime uses the snapshot ID and query-engine digest. Keep these exact;
    # the deployment manifest hashes the actually deployed bytes, not the source HTML.
    shutil.copyfile(root/'site/manifest.json',output/'source-manifest.json')
    base=f'https://github.com/{repository}/blob/{revision}/'
    (output/'llms.txt').write_text('# osu! Ecosystem Registry\n\nBounded, evidence-backed software index. Missing entries do not prove nonexistence.\n\n- data.json: machine-readable snapshot\n- manifest.json: source commit and asset digests\n- '+base+'AGENTS.md: agent search protocol\n- '+base+'docs/usage.md: CLI and query contract\n- '+base+'schemas/query.json: structured query schema\n- '+base+'docs/coverage.md: measured coverage and limitations\n',encoding='utf-8')
    manifest={**source_manifest,'source_repository':repository,'source_commit':revision,
              'files':{n:hashlib.sha256((output/n).read_bytes()).hexdigest() for n in (*ASSETS,'llms.txt','source-manifest.json') if n!='manifest.json'}}
    write(output/'manifest.json',manifest)
    (output/'.nojekyll').touch()
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--repository',required=True);p.add_argument('--revision',required=True)
    a=p.parse_args();print(stage(ROOT,a.output,a.repository,a.revision)['snapshot_id'])


if __name__=='__main__':main()
