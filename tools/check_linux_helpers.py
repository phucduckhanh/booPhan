"""Validate freshly built ZSTD helper architecture and actual decompression.

Uses only a tiny in-memory Zstandard raw-block frame, never a disk device.
Run from ZSTD/ after compiling the three variants.
"""
from pathlib import Path
import argparse
import struct
import subprocess

root=Path(__file__).resolve().parents[1]/'ZSTD'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--native-only',action='store_true',help='early compiler preflight only; full build still requires ARM64')
args=parser.parse_args()
variants=[('zstdcat',3),('zstdcat64',62)]
if not args.native_only:variants.append(('zstdcataa64',183))
for name,machine in variants:
    data=(root/name).read_bytes()
    if data[:4]!=b'\x7fELF' or struct.unpack_from('<H',data,18)[0]!=machine:
        raise SystemExit('Wrong helper architecture: '+name)
payload=b'booPhan upstream decompression check\n'
frame=b'\x28\xb5\x2f\xfd\x20'+bytes([len(payload)])+((len(payload)<<3)|1).to_bytes(3,'little')+payload
for name in ('zstdcat','zstdcat64'):
    result=subprocess.run([str(root/name)],input=frame,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    if result.stdout!=payload:raise SystemExit('Decompression output mismatch: '+name)
    truncated=subprocess.run([str(root/name)],input=frame[:-3],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if truncated.returncode==0:raise SystemExit('Truncated input silently accepted: '+name)
print('PASS: helper architectures; actual 32/64-bit decompression and truncated input')
