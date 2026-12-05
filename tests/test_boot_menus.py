"""Exercise F6 dispatch and verify shipped menu references without booting disks."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
GRUB=ROOT/'INSTALL/grub'


def body(name):
    cfg=(GRUB/'grub.cfg').read_text()
    start=cfg.index('function '+name+' {');tail=cfg[start:]
    end=re.search(r'\nfunction ',tail)
    return re.sub(r'(?m)^(\s*)set ',r'\1',tail[:end.start()] if end else tail)


class BootMenus(unittest.TestCase):
    def test_f6_uses_builtin_without_a_custom_file_and_keeps_custom_priority(self):
        with tempfile.TemporaryDirectory(prefix='boophan menu ') as tmp:
            p=Path(tmp);(p/'ventoy').mkdir();custom=p/'ventoy/ventoy_grub.cfg'
            for exists in (False,True):
                if exists:custom.write_text('# custom menu\n')
                script='vt_plugin_path="$1"\nprefix="$2"\nconfigfile(){ printf "loaded=%s\\n" "$1"; }\n'+body('ventoy_ext_menu')+'\nventoy_ext_menu\n[ -z "$ventoy_new_context" ]\n'
                result=subprocess.run(['bash','-c',script,'test',str(p),str(GRUB)],capture_output=True,text=True,check=True)
                expected=custom if exists else GRUB/'boophan-menu.cfg'
                self.assertIn('loaded='+str(expected),result.stdout)
                self.assertNotIn('NOT exist',result.stdout)

    def test_all_static_menu_config_references_exist(self):
        found=0
        for path in GRUB.glob('*.cfg'):
            for filename in re.findall(r'(?:source|configfile)\s+["\']?\$prefix/([\w.-]+\.cfg)',path.read_text()):
                self.assertTrue((GRUB/filename).is_file(),(path.name,filename));found+=1
        self.assertGreaterEqual(found,7)

    def test_hotkey_targets_and_builtin_tools_are_wired(self):
        cfg=(GRUB/'grub.cfg').read_text()
        for key,target in [(2,'vt_browser_disk'),(4,'ventoy_localboot'),(5,'ventoy_diagnosis'),(6,'ventoy_ext_menu')]:
            self.assertIn('set VTOY_F%d_CMD="%s"'%(key,target),cfg)
        self.assertIn('set VTOY_F3_CMD="vt_dynamic_menu',cfg)
        debug=(GRUB/'debug.cfg').read_text()
        self.assertIn('boophan_read_speed',debug)
        self.assertIn('ventoy_cli_console',debug)
        self.assertIn('ventoy_gui_console',debug)
        extended=(GRUB/'boophan-menu.cfg').read_text()
        for target in ('hwinfo.cfg','ventoy_diagnosis','ventoy_localboot','Thu-log-booPhan.command','VTOY_RET'):
            self.assertIn(target,extended)


if __name__=='__main__':unittest.main()
