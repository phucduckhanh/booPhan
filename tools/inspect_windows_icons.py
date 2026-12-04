"""Verify real PE group-icon pixels against the approved multi-frame ICO.

Usage: python3 tools/inspect_windows_icons.py APP.exe ICON.ico
Read-only; no Windows execution or device access. JSON proves resource frames,
not the Explorer cache or a monitor's rendering.
"""
import hashlib
import json
from pathlib import Path
import struct
import sys


def verify(exe, ico):
    if not exe.is_file() or not ico.is_file(): raise ValueError('Use regular PE/ICO files')
    pe=exe.read_bytes(); source=ico.read_bytes()
    if pe[:2]!=b'MZ': raise ValueError('Invalid DOS header')
    offset=struct.unpack_from('<I',pe,60)[0]
    if pe[offset:offset+4]!=b'PE\0\0':raise ValueError('Invalid PE signature')
    sections=struct.unpack_from('<H',pe,offset+6)[0]
    opt_size=struct.unpack_from('<H',pe,offset+20)[0]
    opt=offset+24; magic=struct.unpack_from('<H',pe,opt)[0]
    if magic not in (0x10b,0x20b):raise ValueError('Unsupported PE format')
    directory=opt+(96 if magic==0x10b else 112)
    rva,resource_size=struct.unpack_from('<II',pe,directory+16)
    table=opt+opt_size
    def physical(address):
        for i in range(sections):
            p=table+i*40
            virtual,first,size,raw=struct.unpack_from('<IIII',pe,p+8)
            if first<=address<first+max(virtual,size): return raw+address-first
        raise ValueError('Unmapped PE resource')
    base=physical(rva)
    def children(rel):
        p=base+rel
        named,ids=struct.unpack_from('<HH',pe,p+12)
        if named+ids>4096:raise ValueError('Excessive resource table')
        return [struct.unpack_from('<II',pe,p+16+8*i) for i in range(named+ids)]
    def resources(kind):
        result={}
        for typ,level in children(0):
            if typ!=kind or not level&0x80000000:continue
            for name,language_dir in children(level&0x7fffffff):
                if not language_dir&0x80000000:continue
                for language,entry in children(language_dir&0x7fffffff):
                    if entry&0x80000000:raise ValueError('Unexpected resource depth')
                    address,size=struct.unpack_from('<II',pe,base+entry)
                    p=physical(address)
                    if p+size>len(pe):raise ValueError('Truncated resource')
                    result[(name,language)]=pe[p:p+size]
        return result
    icons,groups=resources(3),resources(14)
    if source[:4]!=b'\0\0\1\0':raise ValueError('Invalid ICO')
    count=struct.unpack_from('<H',source,4)[0]; wanted=[]; pixels=[]
    for i in range(count):
        p=6+i*16; size,pos=struct.unpack_from('<II',source,p+8)
        wanted.append(hashlib.sha256(source[pos:pos+size]).hexdigest())
        pixels.append([source[p] or 256,source[p+1] or 256])
    matching=[]
    for (name,language),group in groups.items():
        if len(group)<6 or struct.unpack_from('<H',group,4)[0]!=count:continue
        hashes=[]
        for i in range(count):
            icon_id=struct.unpack_from('<H',group,6+i*14+12)[0]
            data=icons.get((icon_id,language))
            if data is None:raise ValueError('Missing icon image resource')
            hashes.append(hashlib.sha256(data).hexdigest())
        if hashes==wanted:matching.append(name)
    if not matching:raise ValueError('No PE group matches all approved ICO frames')
    if len(set(tuple(x) for x in pixels))<7:raise ValueError('Expected seven distinct icon dimensions')
    return {'file':exe.name,'exe_sha256':hashlib.sha256(pe).hexdigest(),
            'approved_ico_sha256':hashlib.sha256(source).hexdigest(),
            'matching_resource_groups':matching,'frame_pixels':pixels,'all_frame_bytes_match':True}


if __name__=='__main__':
    result=verify(Path(sys.argv[1]),Path(sys.argv[2]))
    print(json.dumps(result,indent=2))
