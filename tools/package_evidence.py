"""Archive downloaded CI evidence, excluding disk images and product binaries.

Run after all release jobs pass: python3 tools/package_evidence.py CI_DIR OUT.zip
An optional --rejected DIR preserves an explicitly marked unpublished attempt.
No hardware access, network calls, or modification of the evidence inputs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile


def package(source, output, rejected=None, legacy=None):
    version=(Path(__file__).resolve().parents[1]/'VERSION').read_text().strip()
    if not source.is_dir() or source.is_symlink():
        raise ValueError('Expected a CI evidence directory')
    required=('BUILD-INFO.txt','RESULT.txt','boot-log.txt','Windows-YES-test.txt','Windows-UI.png','build.log')
    for name in required:
        if not (source/name).is_file():raise ValueError('Missing evidence: '+name)
    build=(source/'BUILD-INFO.txt').read_text()
    identity=re.search(r'^Source: ([0-9a-f]{40})$',build,re.M)
    if not identity or 'booPhan '+version not in build:
        raise ValueError('Evidence build identity differs from VERSION')
    if 'boophan_version='+version+' ' not in (source/'boot-log.txt').read_text():
        raise ValueError('Runtime EFI log version differs from VERSION')
    if not (source/'RESULT.txt').read_text().startswith('PASS:'):
        raise ValueError('Normal smoke result did not pass')
    if tuple(map(int,version.split('.'))) >= (1,0,2):
        for name in ('menu-MENU-RESULT.txt','auto-RESULT.txt','auto-secure-route.txt'):
            if not (source/name).is_file():raise ValueError('Missing menu/auto evidence: '+name)
        if not (source/'menu-MENU-RESULT.txt').read_text().startswith('PASS'):
            raise ValueError('Menu checks did not pass')
        if not (source/'auto-RESULT.txt').read_text().startswith('PASS'):
            raise ValueError('ON auto-route smoke did not pass')
        route=(source/'auto-secure-route.txt').read_text()
        if 'route=direct' not in route or 'route=secure' in route:
            raise ValueError('The non-Secure-Boot fixture did not choose direct GRUB')
    allowed={'.txt','.log','.json','.png','.bmp','.md'}
    files={}
    def gather(folder,prefix):
        for path in sorted(folder.iterdir()):
            if path.is_symlink() or not path.is_file() or path.suffix.lower() not in allowed:continue
            if path.stat().st_size>64*1024**2:raise ValueError('Oversized evidence file: '+path.name)
            files[prefix+path.name]=path.read_bytes()
    gather(source,'Validated/')
    if rejected:
        if not (rejected/'PREPUBLICATION-CHECK.json').is_file():
            raise ValueError('Rejected attempt must have a PREPUBLICATION-CHECK.json explanation')
        gather(rejected,'Rejected-Preflight/')
    if legacy:
        if not legacy.is_file() or legacy.is_symlink():raise ValueError('Expected an existing evidence ZIP')
        with zipfile.ZipFile(legacy) as old:
            if sum(i.file_size for i in old.infolist())>256*1024**2 or old.testzip():
                raise ValueError('Legacy evidence limit/CRC failed')
            previous=json.loads(old.read('MANIFEST.json'))
            for name,entry in previous['files'].items():
                data=old.read(name)
                if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']:
                    raise ValueError('Legacy evidence hash mismatch: '+name)
        data=legacy.read_bytes()
        files['Legacy-Initial/Test-Evidence.zip']=data
        files['Legacy-Initial/IDENTITY.json']=(json.dumps({'version':previous['version'],'source':previous['source'],
            'sha256':hashlib.sha256(data).hexdigest(),'status':'Earlier published evidence retained intact before replacing the same version'},indent=2)+'\n').encode()
    if sum(map(len,files.values()))>256*1024**2:raise ValueError('Evidence exceeds archive limit')
    manifest={'version':version,'source':identity.group(1),
              'limits':'Synthetic OVMF probe, native dialog and NTFS VHD checks; not a physical iMac/WinPE performance test.',
              'files':{name:{'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()} for name,data in files.items()}}
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for name,data in files.items():archive.writestr(name,data)
        archive.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(output) as archive:
        if archive.testzip():raise ValueError('Evidence CRC verification failed')
    print(hashlib.sha256(output.read_bytes()).hexdigest()+'  '+output.name)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--rejected',type=Path)
    parser.add_argument('--legacy-evidence',type=Path)
    args=parser.parse_args();package(args.source,args.output,args.rejected,args.legacy_evidence)
