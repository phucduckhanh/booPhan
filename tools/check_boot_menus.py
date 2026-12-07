"""Preflight all cfg files with the real language-menu generator on ordinary files.

The packer also checks the final FAT copy with its exact GRUB 2.04 checker.
This earlier check saves a full compiler run on a syntax/generation failure.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]


def check(checker=None):
    source=ROOT/'INSTALL/grub'
    packer=(ROOT/'INSTALL/ventoy_pack.sh').read_text()
    start=packer.index('vtlangtitle=$(grep VTLANG_LANGUAGE_NAME')
    end=packer.index('tar czf menu.tar.gz',start)
    with tempfile.TemporaryDirectory(prefix='boophan-menu-cfg-') as tmp:
        stage=Path(tmp)
        for path in source.glob('*.cfg'):shutil.copyfile(path,stage/path.name)
        shutil.copytree(source/'menu',stage/'menu')
        subprocess.run(['bash','-eu','-c',packer[start:end]],cwd=stage,check=True)
        generated=(stage/'menulang.cfg').read_text()
        for language in (source/'menu').glob('*.json'):
            if 'vt_load_menu_lang '+language.stem+'\n' not in generated:
                raise ValueError('Language menu missing '+language.name)
        if checker:
            for path in sorted(stage.glob('*.cfg')):
                subprocess.run([checker,str(path)],check=True)
        print('PASS: all cfg staged, language generator executed, every language present'+
              ('; syntax checker passed' if checker else '; generation check only'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checker',default=None)
    args=parser.parse_args();check(args.checker)
