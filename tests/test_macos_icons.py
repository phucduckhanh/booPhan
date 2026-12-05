"""Exercise native icon activation and preserve Finder fields on a temp folder."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform=='darwin','Requires macOS Finder metadata APIs')
class MacIconMetadata(unittest.TestCase):
    def test_preserves_fields_is_idempotent_and_rejects_missing_image(self):
        with tempfile.TemporaryDirectory(prefix='boophan-icon-test-') as tmp:
            work=Path(tmp)
            code='#define main BooPhanOriginalMain\n#include "'+str(ROOT/'tools/macos-diagnostics/icons.m')+'"\n#undef main\n'
            code+=r'''
int main(int argc,const char **argv) {
    @autoreleasepool {
        if(argc!=3)return 2;
        NSString *root=[NSString stringWithUTF8String:argv[1]];
        NSString *icon=[root stringByAppendingPathComponent:@".VolumeIcon.icns"];
        if(![NSFileManager.defaultManager copyItemAtPath:[NSString stringWithUTF8String:argv[2]] toPath:icon error:NULL])return 3;
        unsigned char before[32]={0},after[32];
        before[8]=0x40;before[12]=0x77;before[24]=0x33;
        if(setxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",before,32,0,0))return 4;
        if(!Apply(root,icon))return 5;
        before[8]|=4;
        if(getxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",after,32,0,0)!=32 || memcmp(before,after,32))return 6;
        if(!Apply(root,icon))return 7;
        if(Apply(root,[root stringByAppendingPathComponent:@"missing.icns"]))return 8;
        if(getxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",after,32,0,0)!=32 || memcmp(before,after,32))return 9;
        return 0;
    }
}
'''
            (work/'fixture.m').write_text(code)
            subprocess.run(['clang','-fobjc-arc','-Wno-deprecated-declarations',str(work/'fixture.m'),
                '-framework','AppKit','-framework','DiskArbitration','-o',str(work/'fixture')],check=True)
            root=work/'volume';root.mkdir()
            subprocess.run([str(work/'fixture'),str(root),str(ROOT/'ICON/VolumeRoot/.VolumeIcon.icns')],check=True)


if __name__=='__main__':unittest.main()
