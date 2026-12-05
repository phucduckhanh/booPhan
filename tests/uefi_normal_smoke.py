"""Boot a packaged booPhan USB image in QEMU/OVMF and reach an ISO EFI probe.

Only regular temporary image files are written. No physical disks or user ISO.
Requires Ubuntu: qemu-system-x86 ovmf gnu-efi mtools dosfstools gdisk xorriso.
This does not emulate Apple firmware or validate WinPE/WIM patching.
"""
import argparse
import json
import lzma
import re
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import time
import uuid
import zipfile

from verify_packaged_boot import verify


def run(*args):
    subprocess.run([str(a) for a in args], check=True, stdout=subprocess.DEVNULL)


def main(payload, work, secure_support=False, menu_checks=False):
    work.mkdir(parents=True, exist_ok=False)
    work = work.resolve()
    with zipfile.ZipFile(payload) as z:
        names = z.namelist()
        boot = next(n for n in names if n.endswith('/boot/boot.img'))
        esp = next(n for n in names if n.endswith('/ventoy/ventoy.disk.img.xz'))
        mbr = z.read(boot)
        (work/'esp.img.xz').write_bytes(z.read(esp))
    verify(work/'esp.img.xz', work/'esp.img')
    if secure_support:
        (work/'esp.img').write_bytes(lzma.decompress((work/'esp.img.xz').read_bytes()))
    if menu_checks:
        # Instrument only this regular synthetic image; keep the shipped menu logic.
        run('mcopy','-i',work/'esp.img','::/grub/grub.cfg',work/'menu-test-grub.cfg')
        config=(work/'menu-test-grub.cfg').read_text()
        serial_setup = """serial --unit=0 --speed=115200
terminal_output --append serial
function ventoy_cli_console { terminal_output console serial; }
function ventoy_gui_console { terminal_output gfxterm serial; }
"""
        config=config.replace('#Main menu',serial_setup+'\n#Main menu',1)
        (work/'menu-test-grub.cfg').write_text(config)
        run('mcopy','-o','-i',work/'esp.img',work/'menu-test-grub.cfg','::/grub/grub.cfg')


    # A tiny x64 EFI deliberately returns EFI_ABORTED after proving the ISO
    # handoff. It uses a QEMU-only debug port, without console-library dependencies.
    (work/'probe.c').write_text(r'''
#include <efi.h>
#include <efilib.h>
EFI_STATUS efi_main(EFI_HANDLE image, EFI_SYSTEM_TABLE *table) {
    const char *p = "BOOPHAN_NORMAL_PROBE_ENTERED\n";
    (void)image; (void)table;
    for (; *p; p++) __asm__ volatile("outb %0, %1" : : "a"(*p), "Nd"((unsigned short)0x402));
    return EFI_ABORTED;
}
''')
    lib = next(p for p in (Path('/usr/lib'), Path('/usr/lib/x86_64-linux-gnu'))
               if (p/'crt0-efi-x86_64.o').exists())
    run('gcc','-I/usr/include/efi','-I/usr/include/efi/x86_64','-fpic',
        '-fshort-wchar','-mno-red-zone','-fno-stack-protector',
        '-DEFI_FUNCTION_WRAPPER','-c',work/'probe.c','-o',work/'probe.o')
    run('ld','-nostdlib','-znocombreloc','-T',lib/'elf_x86_64_efi.lds',
        '-shared','-Bsymbolic',lib/'crt0-efi-x86_64.o',work/'probe.o',
        '-L'+str(lib),'-lefi','-lgnuefi','-o',work/'probe.so')
    run('objcopy','-j','.text','-j','.sdata','-j','.data','-j','.rodata*','-j','.bss','-j','.dynamic',
        '-j','.dynsym','-j','.rel','-j','.rela','-j','.reloc',
        '--output-target=efi-app-x86_64',work/'probe.so',work/'BOOTX64.EFI')
    probe = (work/'BOOTX64.EFI').read_bytes()
    pe = struct.unpack_from('<I', probe, 60)[0]
    if probe[:2] != b'MZ' or probe[pe:pe+4] != b'PE\0\0' or struct.unpack_from('<H', probe, pe+4)[0] != 0x8664 or struct.unpack_from('<H', probe, pe+24+68)[0] != 10:
        raise RuntimeError('The synthetic probe must be a valid x64 EFI application')
    root = work/'iso-root'; (root/'efi/boot').mkdir(parents=True)
    shutil.copy2(work/'BOOTX64.EFI',root/'efi/boot/bootx64.efi')
    # Windows dispatch without a real WIM: exercises unknown-image Normal.
    shutil.copy2(work/'BOOTX64.EFI',root/'bootmgr.efi')
    with (root/'efiboot.img').open('wb') as f: f.truncate(4*1024**2)
    run('mkfs.fat','-F','12','-s','4',root/'efiboot.img')
    run('mmd','-i',root/'efiboot.img','::/EFI','::/EFI/BOOT')
    run('mcopy','-i',root/'efiboot.img',work/'BOOTX64.EFI','::/EFI/BOOT/BOOTX64.EFI')
    run('xorriso','-as','mkisofs','-quiet','-iso-level','3','-V','BP_NORMAL_TEST',
        '-eltorito-alt-boot','-e','efiboot.img','-no-emul-boot',
        '-o',work/'normal-probe.iso',root)

    sectors = 96*1024**2//512
    esp_first = sectors-65536-40
    disk = work/'usb.img'
    with disk.open('wb') as f: f.truncate(sectors*512)
    run('sgdisk','--clear','--set-alignment=1',f'--new=1:2048:{esp_first-1}', '--typecode=1:0700',
        f'--new=2:{esp_first}:{esp_first+65535}','--typecode=2:ef00',disk)
    data = work/'data.img'
    with data.open('wb') as f: f.truncate((esp_first-2048)*512)
    run('mkfs.fat','-F','16','-n','BP_DATA',data)
    run('mmd','-i',data,'::/Test')
    run('mcopy','-i',data,work/'normal-probe.iso','::/Test/normal-probe.iso')
    run('mmd','-i',data,'::/ventoy')
    (work/'ventoy.json').write_text(json.dumps({'control':[
        {'VTOY_MENU_TIMEOUT':'-1'}, {'VTOY_DEFAULT_IMAGE':'/Test/normal-probe.iso'}]}))
    run('mcopy','-i',data,work/'ventoy.json','::/ventoy/ventoy.json')
    with disk.open('r+b') as f:
        f.write(mbr[:440]); f.seek(0x180); f.write(uuid.UUID(int=4).bytes_le)
        f.seek(440); f.write(b'BP01')
        f.seek(2048*512); f.write(data.read_bytes())
        f.seek(esp_first*512); f.write((work/'esp.img').read_bytes())

    # OVMF paths differ between Ubuntu packages; use a matching code/vars pair.
    firmware = Path('/usr/share/OVMF')
    suffix = '_4M' if (firmware/'OVMF_CODE_4M.fd').exists() else ''
    code = firmware/f'OVMF_CODE{suffix}.fd'
    vars_template = firmware/f'OVMF_VARS{suffix}.fd'
    shutil.copy2(vars_template,work/'vars.fd')
    qmp_path=work/'qmp.sock'
    debug=work/'qemu-debug.log'
    output=(work/'qemu-stderr.log').open('wb')
    proc=subprocess.Popen(['qemu-system-x86_64','-machine','q35', '-accel','tcg',
        '-serial',f'file:{work/"menu-serial.log"}',
        '-m','512','-display','none','-no-reboot','-net','none',
        '-drive',f'if=pflash,format=raw,readonly=on,file={code}',
        '-drive',f'if=pflash,format=raw,file={work/"vars.fd"}',
        '-device','qemu-xhci','-device','usb-storage,drive=usb,bootindex=1',
        '-drive',f'if=none,id=usb,format=raw,file={disk}',
        '-debugcon',f'file:{debug}','-global','isa-debugcon.iobase=0x402',
        '-qmp',f'unix:{qmp_path},server=on,wait=off'],stdout=output,stderr=output)
    passed=False
    try:
        start=time.monotonic()
        while not qmp_path.exists():
            if proc.poll() is not None or time.monotonic()-start>10:
                raise RuntimeError('QEMU did not create QMP socket')
            time.sleep(.2)
        conn=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); conn.settimeout(10);conn.connect(str(qmp_path))
        stream=conn.makefile('rb');stream.readline()
        def command(name, arguments=None):
            request={'execute':name}
            if arguments: request['arguments']=arguments
            conn.sendall((json.dumps(request)+'\n').encode())
            while True:
                reply=json.loads(stream.readline())
                if 'return' in reply:return reply['return']
                if 'error' in reply:raise RuntimeError(str(reply))
        command('qmp_capabilities')
        if menu_checks:
            serial_path=work/'menu-serial.log'
            def serial_text(offset=0):
                raw=serial_path.read_bytes()[offset:] if serial_path.exists() else b''
                value=raw.decode('utf-8',errors='replace')
                return re.sub(r'\x1b(?:\[[0-?]*[ -/]*[@-~]|[()][A-Z0-9])','',value)
            def wait_text(value,offset=0,limit=15):
                deadline=time.monotonic()+limit
                while time.monotonic()<deadline:
                    if value.lower() in serial_text(offset).lower():return
                    time.sleep(.2)
                command('screendump',{'filename':str(work/'menu-failure.ppm')})
                raise RuntimeError('Menu did not display expected text: '+value)
            def press(key):
                command('human-monitor-command',{'command-line':'sendkey '+key})
                time.sleep(1.0)
            def snapshot(name):command('screendump',{'filename':str(work/(name+'.ppm'))})
            wait_text('normal-probe.iso',limit=50)
            snapshot('menu')
            results=[]
            for key,expected in [('f6','booPhan - Tools'),('f4','BOOTX64.EFI'),('f2','BP_DATA')]:
                offset=serial_path.stat().st_size
                press(key);wait_text(expected,offset);snapshot('menu-'+key)
                results.append(key+': opened and returned');press('esc')
            offset=serial_path.stat().st_size
            press('f3');wait_text('Test',offset);snapshot('menu-f3')
            # The nested tree context intentionally ignores another F3.
            # Use its real Return to ListView entry before other hotkeys.
            offset=serial_path.stat().st_size
            press('home');press('ret');wait_text('normal-probe.iso',offset)
            results.append('f3: tree opened; Return to ListView restored the list')
            offset=serial_path.stat().st_size
            press('f1');wait_text('F6',offset);snapshot('menu-f1');press('esc')
            results.append('f1: help opened and returned')
            press('f5');press('end');press('up')
            snapshot('menu-f5')
            offset=serial_path.stat().st_size
            press('ret');wait_text('Read size 512 KiB',offset,limit=30)
            wait_text('Press Enter to return.',offset,limit=30)
            snapshot('usb-speed-result');press('ret');press('esc')
            results.append('f5: actual 32/128/512 KiB read-speed test completed')
            (work/'MENU-RESULT.txt').write_text('PASS\n'+'\n'.join(results)+'\n')
            start=time.monotonic()

        actions=({2:('enter',''),7:('enter',''),20:('snapshot','normal')} if menu_checks else
                 {15:('snapshot','menu'),20:('enter',''),30:('enter',''),40:('snapshot','normal'),45:('enter',''),60:('enter','')})
        done=set()
        while time.monotonic()-start<85:
            now=time.monotonic()-start
            for at,(kind,name) in actions.items():
                if now>=at and at not in done:
                    done.add(at)
                    if kind=='snapshot':command('screendump',{'filename':str(work/f'{name}.ppm')})
                    else:command('human-monitor-command',{'command-line':'sendkey ret'})
            if debug.exists() and b'BOOPHAN_NORMAL_PROBE_ENTERED' in debug.read_bytes():
                time.sleep(12)
                command('screendump',{'filename':str(work/'normal-result.ppm')})
                passed=True;break
            if proc.poll() is not None:break
            time.sleep(.5)
        if not passed:command('screendump',{'filename':str(work/'failure.ppm')})
        conn.close()
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        output.close()
        # Preserve failure screenshots too; an exception skips code below finally.
        from PIL import Image
        for ppm in work.glob('*.ppm'):
            with Image.open(ppm) as im: im.save(ppm.with_suffix('.png'))
    # Read only after VM exit, never mount an image or access a host disk.
    subprocess.run(['mcopy','-i',str(disk)+f'@@{esp_first*512}',
                    '::/booPhan-BootLog.txt',str(work/'boot-log-utf16.txt')],check=False)
    if secure_support:
        subprocess.run(['mcopy','-i',str(disk)+f'@@{esp_first*512}',
                        '::/booPhan-SecureBootLog.txt',str(work/'secure-route-utf16.txt')],check=True)
        route=(work/'secure-route-utf16.txt').read_bytes().decode('utf-16')
        (work/'secure-route.txt').write_text(route)
        if 'route=direct' not in route or 'route=secure' in route:
            raise RuntimeError('ON must select direct route on the non-Secure-Boot OVMF fixture')
    log=work/'boot-log-utf16.txt'
    if log.exists():
        (work/'boot-log.txt').write_text(log.read_bytes().decode('utf-16',errors='replace'))
        version=(Path(__file__).resolve().parents[1]/'VERSION').read_text().strip()
        if 'boophan_version='+version+' ' not in (work/'boot-log.txt').read_text():
            raise RuntimeError('Runtime EFI log version differs from the release VERSION')
    (work/'RESULT.txt').write_text(('PASS' if passed else 'FAIL')+
        ': QEMU/OVMF Windows-dispatch Normal to synthetic EFI probe.\n'+
        'No real Windows WIM, Socola ISO, Apple firmware or physical iMac was tested.\n')
    if not passed:raise SystemExit('Normal probe was not reached; inspect screenshots/logs')
    print('PASS: Normal reached the EFI inside a synthetic ISO; Apple/WinPE remain unverified')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--payload',type=Path,required=True);p.add_argument('--work',type=Path,required=True)
    p.add_argument('--secure-support',action='store_true');p.add_argument('--menu-checks',action='store_true')
    a=p.parse_args();main(a.payload,a.work,a.secure_support,a.menu_checks)
