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

/* The booPhan EFI partition is hidden and not auto-mounted. Mount it briefly
   (nobrowse) on the same USB as the data volume, apply its own icon set, then
   unmount it again so it stays hidden. Never formats or changes boot files. */
typedef struct { volatile int done; volatile int ok; } BooPhanDAWait;

static void BooPhanDADone(DADiskRef disk, DADissenterRef dissenter, void *context) {
    BooPhanDAWait *wait = context;
    wait->ok = dissenter == NULL;
    if (dissenter) fprintf(stderr,"DiskArbitration status 0x%x\n",(unsigned)DADissenterGetStatus(dissenter));
    wait->done = 1;
}

static BOOL BooPhanDAWaitFor(BooPhanDAWait *wait) {
    for (int i = 0; i < 60 && !wait->done; i++)
        CFRunLoopRunInMode(kCFRunLoopDefaultMode, 0.5, true);
    return wait->done && wait->ok;
}

static int ApplyHiddenEfi(DASessionRef session, DADiskRef dataDisk) {
    DADiskRef whole = DADiskCopyWholeDisk(dataDisk);
    if (!whole) return 0;
    const char *wholeName = DADiskGetBSDName(whole);
    char wholeBsd[64] = {0};
    if (wholeName) strlcpy(wholeBsd, wholeName, sizeof(wholeBsd));
    CFRelease(whole);
    if (!wholeBsd[0]) return 0;
    int failed = 0;
    for (int index = 1; index <= 8; index++) {
        char bsd[80];
        snprintf(bsd, sizeof(bsd), "%ss%d", wholeBsd, index);
        DADiskRef part = DADiskCreateFromBSDName(kCFAllocatorDefault, session, bsd);
        if (!part) continue;
        CFDictionaryRef ref = DADiskCopyDescription(part);
        if (!ref) { CFRelease(part); continue; }
        NSDictionary *d = (__bridge NSDictionary *)ref;
        NSString *name = d[(__bridge NSString *)kDADiskDescriptionVolumeNameKey];
        NSString *kind = d[(__bridge NSString *)kDADiskDescriptionVolumeKindKey];
        NSURL *path = d[(__bridge NSString *)kDADiskDescriptionVolumePathKey];
        BOOL efi = name && [name caseInsensitiveCompare:@"booPhan"] == NSOrderedSame &&
            [kind isEqualToString:@"msdos"];
        CFRelease(ref);
        if (!efi || path) { CFRelease(part); continue; } /* mounted ones are handled by the main loop */
        printf("efi_partition=%s hidden=YES mounting_temporarily=nobrowse\n", bsd);
        BooPhanDAWait mount = {0, 0};
        CFStringRef args[] = { CFSTR("nobrowse"), NULL };
        DADiskMountWithArguments(part, NULL, kDADiskMountOptionDefault, BooPhanDADone, &mount, args);
        if (!BooPhanDAWaitFor(&mount)) {
            fprintf(stderr,"EFI mount failed: %s\n", bsd); failed++; CFRelease(part); continue;
        }
        ref = DADiskCopyDescription(part);
        path = ref ? ((__bridge NSDictionary *)ref)[(__bridge NSString *)kDADiskDescriptionVolumePathKey] : nil;
        NSString *root = path.path;
        if (ref) CFRelease(ref);
        BOOL ok = NO;
        if (root) {
            NSString *icon = [root stringByAppendingPathComponent:@".VolumeIcon.icns"];
            NSString *ico = [root stringByAppendingPathComponent:@"booPhan.ico"];
            if ([NSFileManager.defaultManager fileExistsAtPath:icon] &&
                [NSFileManager.defaultManager fileExistsAtPath:ico])
                ok = Apply(root, icon);
            else
                fprintf(stderr,"EFI icon assets missing on %s\n", bsd);
        }
        BooPhanDAWait unmount = {0, 0};
        DADiskUnmount(part, kDADiskUnmountOptionDefault, BooPhanDADone, &unmount);
        if (!BooPhanDAWaitFor(&unmount)) fprintf(stderr,"EFI unmount failed: %s (eject the USB safely)\n", bsd);
        else printf("efi_partition=%s unmounted_again=YES\n", bsd);
        if (!ok) failed++;
        CFRelease(part);
        return failed ? -1 : 1;
    }
    return 0;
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
        DASessionScheduleWithRunLoop(session,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
        NSMutableArray *dataDisks=[NSMutableArray array];
        int count=0,failed=0;
        NSArray *volumes=[NSFileManager.defaultManager mountedVolumeURLsIncludingResourceValuesForKeys:nil options:0];
        for (NSURL *url in volumes) {
            DADiskRef disk=DADiskCreateFromVolumePath(kCFAllocatorDefault,session,(__bridge CFURLRef)url);
            if (!disk)continue;
            CFDictionaryRef ref=DADiskCopyDescription(disk);
            if (!ref){CFRelease(disk);continue;}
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
                if ([name isEqualToString:@"ファン"]) [dataDisks addObject:(__bridge id)disk];
            }
            CFRelease(disk);
            CFRelease(ref);
        }
        for (id disk in dataDisks) {
            int efi=ApplyHiddenEfi(session,(__bridge DADiskRef)disk);
            if (efi!=0) count++;
            if (efi<0) failed++;
        }
        DASessionUnscheduleFromRunLoop(session,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
        CFRelease(session);
        if (!count) {fprintf(stderr,"No mounted booPhan USB with icon assets found. EFI may remain hidden.\n");return 1;}
        printf("volumes=%d failed=%d; eject safely and reconnect if Finder keeps the old icon.\n",count,failed);
        return failed?1:0;
    }
}
