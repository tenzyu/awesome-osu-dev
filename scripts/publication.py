#!/usr/bin/env python3
"""Pre-publication guardrails and allowlisted maintenance patch validation.
A heuristic audit is not a guarantee of privacy, licensing or secret absence.
"""
import argparse
import re
import subprocess
from pathlib import Path
from registry import ROOT

PREFIXES=('registry/','discovery/')
GENERATED={'README.md','docs/catalog.md','docs/catalog-index.json','docs/coverage.md','site/data.json','site/catalog.html','site/manifest.json'}
# Do not print matched secret values. Scan tracked text (including generated site),
# not ignored caches, external Git history, credentials or environment variables.
PATTERNS={
 'github-token': re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b'),
 'private-key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----'),
 'openai-token': re.compile(r'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b'),
 'aws-key': re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
 'local-execution-path': re.compile(r'/(?:mnt/data|home/oai)/[^\s"\']+'),
 'internal-attachment': re.compile(r'(?:sandbox:/|app://Plugin_|\bfile_[0-9a-f]{24,})'),
}


def allowed(path):
    if path in GENERATED:return True
    p=Path(path)
    return (not p.is_absolute() and '..' not in p.parts and path.startswith(PREFIXES)
            and p.suffix in ('.json','.md','.tsv','.txt') and not any(x.startswith('.') for x in p.parts))


def check_staged(root=ROOT):
    # --no-renames makes rename/delete paths explicit, and NUL delimiting handles
    # weird filenames. Automation may only add/modify registry state and projections.
    raw=subprocess.check_output(['git','diff','--cached','--name-status','--no-renames','-z'],cwd=root)
    entries=raw.decode('utf-8').split('\0')[:-1]
    if len(entries)%2:raise ValueError('unexpected git diff format')
    problems=[]
    for status,path in zip(entries[::2],entries[1::2]):
        if status not in ('A','M') or not allowed(path):problems.append((status,path))
    # Check staged file mode, not the working tree. Reject symlinks and executables.
    for entry in subprocess.check_output(['git','ls-files','--stage','-z'],cwd=root).decode('utf-8').split('\0'):
        if not entry:continue
        head,path=entry.split('\t',1)
        if path in entries[1::2] and head.split()[0]!='100644':problems.append(('unsafe-mode',path))
    if problems:raise ValueError('disallowed staged changes: '+repr(problems))
    return len(entries)//2


def check_patch(patch, root=ROOT):
    # Reject script/workflow paths before applying a patch, so the subsequent
    # guard itself cannot be replaced. No --unsafe-paths, no rename syntax.
    raw=subprocess.check_output(['git','apply','--numstat','-z',str(Path(patch).resolve())],cwd=root)
    paths=[]
    for entry in raw.decode('utf-8').split('\0')[:-1]:
        fields=entry.split('\t',2)
        if len(fields)!=3 or not fields[2] or not allowed(fields[2]):
            raise ValueError('disallowed patch path or rename syntax')
        paths.append(fields[2])
    if not paths:raise ValueError('empty patch')
    return len(paths)


def files(root):
    try:
        raw=subprocess.check_output(['git','ls-files','-z'],cwd=root,stderr=subprocess.DEVNULL)
        return [root/x for x in raw.decode().split('\0') if x]
    except subprocess.CalledProcessError:
        return [p for p in root.rglob('*') if p.is_file() and not any(x in ('.git','__pycache__','.venv','node_modules') for x in p.relative_to(root).parts) and not str(p.relative_to(root)).startswith('experiments/registry-v3/run/')]


def audit(root=ROOT):
    findings=[];count=0
    for p in files(root):
        rel=p.relative_to(root).as_posix()
        if p.is_symlink():findings.append((rel,'symlink'));continue
        if rel== 'scripts/publication.py' or rel=='tests/test_operations.py':continue  # pattern definitions and synthetic controls
        if p.name in ('.env','.env.local','credentials.json','id_rsa','id_ed25519') or p.suffix in ('.pem','.key','.p12'):
            findings.append((rel,'credential-like filename'));continue
        try:text=p.read_text(encoding='utf-8')
        except (UnicodeDecodeError,OSError):findings.append((rel,'non-text or unreadable'));continue
        count+=1
        for kind,pat in PATTERNS.items():
            if pat.search(text):findings.append((rel,kind))
    return count,findings


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['audit','check-staged','check-patch']);p.add_argument('patch',nargs='?',type=Path);a=p.parse_args()
    if a.command=='check-staged':print('Allowlisted changes:',check_staged());return 0
    if a.command=='check-patch':
        if a.patch is None:p.error('check-patch requires a patch path')
        print('Allowlisted patch paths:',check_patch(a.patch));return 0
    count,findings=audit();print('Scanned text files:',count)
    for path,kind in findings:print(kind+': '+path)
    if findings:return 1
    print('No heuristic matches. Human source/privacy/license review remains required.')
    return 0

if __name__=='__main__':raise SystemExit(main())
