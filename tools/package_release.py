"""Create a versioned installer+diagnostics kit from regular CI output files."""
import copy
import hashlib
from pathlib import Path
import sys
import zipfile

root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]); output=Path(sys.argv[2]); output.mkdir(parents=True,exist_ok=True)
version=(root/'VERSION').read_text().strip()
exe=source/f'booPhan-{version}-Windows.exe'
logs=source/f'booPhan-{version}-Diagnostics-macOS.zip'
target=output/f'booPhan-{version}.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as kit:
    kit.write(exe,'booPhan-'+version+'/'+exe.name)
    kit.writestr('booPhan-'+version+'/HUONG-DAN.md',(root/'DOC/DEPLOY.md').read_bytes())
    kit.writestr('booPhan-'+version+'/COPYING',(root/'COPYING').read_bytes())
    for license_file in sorted((root/'License').glob('*.txt')):
        kit.writestr('booPhan-'+version+'/Licenses/'+license_file.name,license_file.read_bytes())
    kit.writestr('booPhan-'+version+'/Licenses/ZSTD-1.6.0-LICENSE.txt',(root/'DOC/legal/ZSTD-1.6.0-LICENSE.txt').read_bytes())
    launcher=zipfile.ZipInfo('booPhan-'+version+'/booPhan-macOS.command')
    launcher.create_system=3
    launcher.external_attr=(0o100755 << 16)
    kit.writestr(launcher,(root/'tools/macos-diagnostics/booPhan-macOS.command').read_bytes())
    with zipfile.ZipFile(logs) as diag:
        if diag.testzip(): raise ValueError('Diagnostics archive CRC failed')
        for member in diag.infolist():
            if not member.filename.startswith('Diagnostics-macOS/') or '..' in Path(member.filename).parts:
                raise ValueError('Unexpected diagnostics member')
            content=diag.read(member)
            packaged=copy.copy(member)
            packaged.filename='booPhan-'+version+'/'+member.filename
            kit.writestr(packaged,content)
with zipfile.ZipFile(target) as kit:
    if kit.testzip():raise ValueError('Kit CRC failed')
rows=[]
for path in (exe,logs,target):rows.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name)
(output/'SHA256SUM.txt').write_text('\n'.join(rows)+'\n')
print('\n'.join(rows))
