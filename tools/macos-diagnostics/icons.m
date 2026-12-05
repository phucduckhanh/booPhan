/* Native Finder icon activation; separate from the read-only collector. */
#import <AppKit/AppKit.h>
#import <DiskArbitration/DiskArbitration.h>
#include <sys/xattr.h>

static BOOL Apply(NSString *root, NSString *icon) {
    NSImage *image = [[NSImage alloc] initWithContentsOfFile:icon];
    if (!image || !image.valid) { fprintf(stderr,"Invalid/missing ICNS\n"); return NO; }
    unsigned char info[32] = {0};
    ssize_t size = getxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",info,sizeof(info),0,0);
    if (size < 0 && errno != ENOATTR) { perror("FinderInfo read"); return NO; }
    if (size >= 0 && size != sizeof(info)) { fprintf(stderr,"Unexpected FinderInfo size; preserved\n"); return NO; }
    /* Ask macOS to create its native icon/resource metadata through the active
       filesystem driver; Windows ADS alone is not exposed by every NTFS driver. */
    if (![NSWorkspace.sharedWorkspace setIcon:image forFile:root options:0]) {
        fprintf(stderr,"Native icon API failed (volume or NTFS driver may be read only)\n");
        return NO;
    }
    /* Preserve all Finder fields and enable kHasCustomIcon (big endian 0x0400). */
    info[8] |= 4;
    if (setxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",info,sizeof(info),0,0)) {
        perror("FinderInfo write (NTFS driver may be read only)"); return NO;
    }
    unsigned char check[32];
    if (getxattr(root.fileSystemRepresentation,"com.apple.FinderInfo",check,sizeof(check),0,0)!=32 ||
        memcmp(check,info,32)) { fprintf(stderr,"FinderInfo readback failed\n"); return NO; }
    [[NSWorkspace sharedWorkspace] noteFileSystemChanged:root];
    printf("native_icon_api=SUCCESS\n");
    printf("FinderInfo.custom_icon=YES volume=%s\n",root.lastPathComponent.UTF8String);
    return YES;
}

int main(int argc,const char **argv) {
    @autoreleasepool {
        if (argc==3 && !strcmp(argv[1],"--self-test")) {
            /* A newly created APFS temporary folder, never a USB destination. */
            NSString *root=[NSTemporaryDirectory() stringByAppendingPathComponent:[[NSUUID UUID] UUIDString]];
            NSFileManager *fm=NSFileManager.defaultManager;
            if (![fm createDirectoryAtPath:root withIntermediateDirectories:NO attributes:nil error:NULL])return 1;
            NSString *icon=[root stringByAppendingPathComponent:@".VolumeIcon.icns"];
            BOOL ok=[fm copyItemAtPath:[NSString stringWithUTF8String:argv[2]] toPath:icon error:NULL] && Apply(root,icon);
            [fm removeItemAtPath:root error:NULL]; return ok?0:1;
        }
        if (argc!=1) {fprintf(stderr,"Run without arguments to activate mounted booPhan USB icons.\n");return 2;}
        DASessionRef session=DASessionCreate(kCFAllocatorDefault);
        if (!session)return 1;
        int count=0,failed=0;
        NSArray *volumes=[NSFileManager.defaultManager mountedVolumeURLsIncludingResourceValuesForKeys:nil options:0];
        for (NSURL *url in volumes) {
            DADiskRef disk=DADiskCreateFromVolumePath(kCFAllocatorDefault,session,(__bridge CFURLRef)url);
            if (!disk)continue;
            CFDictionaryRef ref=DADiskCopyDescription(disk);CFRelease(disk);
            if (!ref)continue;
            NSDictionary *description=(__bridge NSDictionary *)ref;
            NSString *protocol=description[(__bridge NSString *)kDADiskDescriptionDeviceProtocolKey];
            NSNumber *internal=description[(__bridge NSString *)kDADiskDescriptionDeviceInternalKey];
            NSString *name=description[(__bridge NSString *)kDADiskDescriptionVolumeNameKey];
            BOOL target=[protocol isEqualToString:@"USB"] && internal && !internal.boolValue &&
                ([name isEqualToString:@"ファン"] || [name isEqualToString:@"booPhan"]);
            NSString *root=url.path;
            NSString *ico=[root stringByAppendingPathComponent:@"booPhan.ico"];
            NSString *icon=[root stringByAppendingPathComponent:@".VolumeIcon.icns"];
            if (target && [NSFileManager.defaultManager fileExistsAtPath:ico] &&
                [NSFileManager.defaultManager fileExistsAtPath:icon]) {
                count++;if(!Apply(root,icon))failed++;
            }
            CFRelease(ref);
        }
        CFRelease(session);
        if (!count) {fprintf(stderr,"No mounted booPhan USB with icon assets found. EFI may remain hidden.\n");return 1;}
        printf("volumes=%d failed=%d; eject safely and reconnect if Finder keeps the old icon.\n",count,failed);
        return failed?1:0;
    }
}
