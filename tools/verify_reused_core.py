"""Reuse a previously validated core only if every compiled input is unchanged."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
proof=json.loads((root/'DOC/research/validated-core.json').read_text())
source=os.environ.get('REUSE_SOURCE','')
if not re.fullmatch('[0-9a-f]{40}',source) or source!=proof['source']:
    raise SystemExit('Reuse must name the fully validated core source')
subprocess.run(['git','fetch','--no-tags','origin',source],check=True)
changed=subprocess.check_output(['git','diff','--name-only',source,'HEAD'],text=True).splitlines()
allowed_prefix=('.github/','DOC/','tests/','tools/macos-diagnostics/')
allowed_files={'README.md','CHANGELOG.md','.gitignore','tools/windows-ui-preview.ps1',
               'tools/package_release.py','tools/package_evidence.py','tools/inspect_windows_icons.py','tools/verify_reused_core.py'}
bad=[p for p in changed if p not in allowed_files and not p.startswith(allowed_prefix)]
if bad:raise SystemExit('Compiled inputs changed; run a full build: '+', '.join(bad))
run=json.loads(subprocess.check_output(['gh','run','view',str(proof['run']),
    '--json','headSha,jobs'],text=True))
if run['headSha']!=source:raise SystemExit('Wrong original build source')
passed={j['name'] for j in run['jobs'] if j['conclusion']=='success'}
if not {'build','windows-boot-tools','boot-image-validation','boot-menu-and-auto'}<=passed:
    raise SystemExit('Original compile/FAT/OVMF/native gates did not all pass')
kind=sys.argv[1]
if kind not in ('native','payload'):raise SystemExit('Choose native or payload')
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
artifact_tag=proof['release']
if proof.get('release_id'):
    # Draft promotion may rename the tag; the release object and artifact hashes
    # stay fixed. This changes location only, never the four required CI gates.
    release_id=int(proof['release_id'])
    if release_id<=0:raise SystemExit('Invalid artifact release identity')
    repository=subprocess.check_output(['gh','repo','view','--json','nameWithOwner','--jq','.nameWithOwner'],text=True).strip()
    release=json.loads(subprocess.check_output(['gh','api','repos/'+repository+'/releases/'+str(release_id)],text=True))
    artifact_tag=release['tag_name']
subprocess.run(['gh','release','download',artifact_tag,'--pattern',proof[kind],
                '--dir',str(out),'--clobber'],check=True)
path=out/proof[kind]
if hashlib.sha256(path.read_bytes()).hexdigest()!=proof[kind+'_sha256']:
    raise SystemExit('Validated input checksum mismatch')
print('Reused',kind,'from',source,'with exact byte and compiled-input equivalence')
