/* Read-only USB/GPT/FAT/PE audit. Never opens any input for writing.
 * booPhan diagnostics, phucduckhanh, GPL-3.0-or-later.
 */
#define _FILE_OFFSET_BITS 64
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/stat.h>
#include <zlib.h>
#ifdef __APPLE__
#include <sys/disk.h>
#include <sys/ioctl.h>
#include <CommonCrypto/CommonDigest.h>
#else
#include <openssl/sha.h>
#define CC_SHA256_CTX SHA256_CTX
#define CC_SHA256_Init SHA256_Init
#define CC_SHA256_Update SHA256_Update
#define CC_SHA256_Final SHA256_Final
#endif
#include "fat_filelib.h"

static int input_fd;
static uint64_t input_bytes, target_bytes, fat_offset, fat_bytes;
static uint32_t block_size = 512;
void Log(const char *format, ...) { (void)format; }
static uint16_t le16(const unsigned char *p) { return p[0] | ((uint16_t)p[1] << 8); }
static uint32_t le32(const unsigned char *p) { return le16(p) | ((uint32_t)le16(p+2) << 16); }
static uint64_t le64(const unsigned char *p) { return le32(p) | ((uint64_t)le32(p+4) << 32); }

static int read_at(uint64_t offset, void *out, size_t length)
{
    unsigned char scratch[65536];
    unsigned char *dst = out;
    if (offset > input_bytes || length > input_bytes - offset) return 0;
    while (length) {
        uint64_t aligned = offset - offset % block_size;
        size_t skip = (size_t)(offset - aligned);
        size_t count = block_size;
        size_t copy = length < count-skip ? length : count-skip;
        if (pread(input_fd, scratch, count, (off_t)aligned) != (ssize_t)count) return 0;
        memcpy(dst, scratch+skip, copy);
        offset += copy; dst += copy; length -= copy;
    }
    return 1;
}

static int fat_read(uint32 sector, uint8 *out, uint32 count)
{
    uint64_t start = (uint64_t)sector * 512, length = (uint64_t)count * 512;
    if (start > fat_bytes || length > fat_bytes-start) return 0;
    return read_at(fat_offset+start, out, (size_t)length);
}

static int header_at(uint64_t lba, unsigned char *header)
{
    unsigned char copy[65536];
    uint32_t size, expected;
    if (lba > input_bytes / block_size - 1 || !read_at(lba*block_size, header, block_size)) return 0;
    if (memcmp(header, "EFI PART", 8)) return 0;
    size=le32(header+12); expected=le32(header+16);
    if (size<92 || size>block_size || le64(header+24)!=lba) return 0;
    memcpy(copy,header,size); memset(copy+16,0,4);
    return (uint32_t)crc32(0,copy,size)==expected;
}

static void hex(const unsigned char *bytes, size_t n)
{
    size_t i; for(i=0;i<n;i++) printf("%02x",bytes[i]);
}

static void boot_file(const char *path)
{
    unsigned char bytes[65536], digest[32], pe[96];
    CC_SHA256_CTX hash;
    long length, consumed=0; int n; uint32_t pe_offset;
    void *file=fl_fopen(path,"rb");
    printf("file.%s.present=%s\n",path,file?"YES":"NO");
    if (!file) return;
    fl_fseek(file,0,SEEK_END); length=fl_ftell(file); fl_fseek(file,0,SEEK_SET);
    printf("file.%s.bytes=%ld\n",path,length);
    if (length<0 || length>8*1024*1024) { fl_fclose(file); return; }
    CC_SHA256_Init(&hash);
    while ((n=fl_fread(bytes,1,sizeof(bytes),file))>0) {CC_SHA256_Update(&hash,bytes,(unsigned int)n);consumed+=n;}
    if (consumed!=length) printf("finding=EFI_FILE_READ_ERROR %s\n",path);
    CC_SHA256_Final(digest,&hash);
    printf("file.%s.sha256=",path);hex(digest,32);puts("");
    fl_fseek(file,0,SEEK_SET);
    if (strstr(path,".efi") || strstr(path,".EFI")) {
        if (fl_fread(pe,1,64,file)==64 && pe[0]=='M' && pe[1]=='Z') {
            pe_offset=le32(pe+60);
            if (pe_offset<1024*1024 && fl_fseek(file,pe_offset,SEEK_SET)==0 && fl_fread(pe,1,96,file)==96 && !memcmp(pe,"PE\0\0",4)) {
                printf("file.%s.machine=0x%04x subsystem=%u\n",path,le16(pe+4),le16(pe+24+68));
                if(!strcmp(path,"/EFI/BOOT/BOOTX64.EFI") && (le16(pe+4)!=0x8664 || le16(pe+24+68)!=10))puts("finding=BOOTX64_ARCHITECTURE_OR_SUBSYSTEM_INVALID");
            } else printf("finding=INVALID_PE_HEADER %s\n",path);
        } else printf("finding=NOT_A_PE_IMAGE %s\n",path);
    }
    if (!strcmp(path,"/booPhan-Build.txt") || !strcmp(path,"/booPhan-SecureBootLog.txt") || !strcmp(path,"/booPhan-BootLog.txt") || !strcmp(path,"/EFI/BOOT/refind.log")) {
        size_t i; int utf16; long offset=0;
        fl_fseek(file,0,SEEK_SET); n=fl_fread(bytes,1,2,file);
        utf16=n==2 && bytes[0]==255 && bytes[1]==254;
        if(length>(long)sizeof(bytes)-2) offset=(length-(long)sizeof(bytes)+2)&~1L;
        fl_fseek(file,offset,SEEK_SET); n=fl_fread(bytes,1,sizeof(bytes)-2,file);
        printf("LOG_FILE_BEGIN %s tail_offset=%ld\n",path,offset);
        if (utf16) {
            for (i=offset==0?2:0;i+1<(size_t)n;i+=2) {
                uint32_t c=le16(bytes+i);
                if (c==0) continue;
                if (c>=0xd800 && c<=0xdbff && i+3<(size_t)n) {
                    uint32_t low=le16(bytes+i+2);
                    if(low>=0xdc00 && low<=0xdfff) {c=0x10000+((c-0xd800)<<10)+(low-0xdc00);i+=2;}
                }
                if(c<128) putchar(c);
                else if(c<2048) {putchar(0xc0|(c>>6));putchar(0x80|(c&63));}
                else if(c<65536) {putchar(0xe0|(c>>12));putchar(0x80|((c>>6)&63));putchar(0x80|(c&63));}
                else {putchar(0xf0|(c>>18));putchar(0x80|((c>>12)&63));putchar(0x80|((c>>6)&63));putchar(0x80|(c&63));}
            }
        } else if(n>0) fwrite(bytes,1,(size_t)n,stdout);
        puts("\nLOG_FILE_END");
    }
    fl_fclose(file);
}

static void audit_fat(uint64_t start, uint64_t size, unsigned index)
{
    unsigned char b[512], a[65536], c[65536];
    uint32_t bps,reserved,fats,sectors,clusters,root_entries,per_cluster;
    uint64_t fat_size,root_sectors,total_sectors,position;
    int mirrors=1;
    printf("fat.partition=%u\n",index);
    if(start>input_bytes || size>input_bytes-start || !read_at(start,b,sizeof(b))) {puts("finding=FAT_UNREADABLE");return;}
    bps=le16(b+11);reserved=le16(b+14);fats=b[16];per_cluster=b[13];root_entries=le16(b+17);
    sectors=le16(b+22);if(!sectors)sectors=le32(b+36);
    total_sectors=le16(b+19);if(!total_sectors)total_sectors=le32(b+32);
    if (bps!=512 || !reserved || !sectors || !per_cluster || (per_cluster&(per_cluster-1)) || fats<1 || fats>2 || b[510]!=0x55 || b[511]!=0xaa) {
        puts("finding=UNSUPPORTED_OR_INVALID_FAT_BPB");return;
    }
    root_sectors=((uint64_t)root_entries*32+511)/512;
    if(total_sectors<=reserved+(uint64_t)fats*sectors+root_sectors || total_sectors>size/512) {puts("finding=INVALID_FAT_GEOMETRY");return;}
    clusters=(uint32_t)((total_sectors-reserved-(uint64_t)fats*sectors-root_sectors)/per_cluster);
    printf("fat.bits=%u bytes_per_sector=%u cluster_bytes=%u clusters=%u\n",clusters<4085?12:(clusters<65525?16:32),bps,per_cluster*bps,clusters);
    fat_size=(uint64_t)sectors*512;
    if(fat_size>16*1024*1024 || reserved+(uint64_t)fats*sectors>size/512) {puts("finding=INVALID_FAT_SIZE");return;}
    if(fats==2) for(position=0;position<fat_size;position+=sizeof(a)) {
        size_t n=(size_t)(fat_size-position);if(n>sizeof(a))n=sizeof(a);
        if(!read_at(start+(uint64_t)reserved*512+position,a,n) || !read_at(start+((uint64_t)reserved+sectors)*512+position,c,n) || memcmp(a,c,n)){mirrors=0;break;}
    }
    printf("fat.mirrors=%s\n",fats==1?"SINGLE_COPY":(mirrors?"MATCH":"DIFFERENT"));
    if(!mirrors)puts("finding=FAT_MIRROR_MISMATCH");
    fat_offset=start;fat_bytes=size;fl_init();
    if(fl_attach_media(fat_read,NULL)!=0){puts("finding=FAT_LIBRARY_ATTACH_FAILED");return;}
    boot_file("/EFI/BOOT/BOOTX64.EFI");
    boot_file("/EFI/BOOT/BOOTIA32.EFI");
    boot_file("/EFI/BOOT/grubx64_real.efi");
    boot_file("/EFI/BOOT/fbx64.efi");
    boot_file("/booPhan/ventoy_x64.efi");
    boot_file("/ventoy/ventoy_x64.efi");
    boot_file("/.VolumeIcon.icns");
    boot_file("/._.");
    boot_file("/booPhan-Build.txt");
    boot_file("/booPhan-BootLog.txt");
    boot_file("/booPhan-SecureBootLog.txt");
    boot_file("/EFI/BOOT/refind.log");
    fl_shutdown();
}

int main(int argc,char **argv)
{
    unsigned char mbr[512],h[65536],backup[65536];
    unsigned char *table;
    uint64_t count=0,last,table_lba,bytes;uint32_t entries,entry_size;unsigned i;
    struct stat st;
    static const unsigned char esp[16]={0x28,0x73,0x2a,0xc1,0x1f,0xf8,0xd2,0x11,0xba,0x4b,0,0xa0,0xc9,0x3e,0xc9,0x3b};
    if(argc<2 || argc>3){fprintf(stderr,"Usage: audit REGULAR_IMAGE_OR_SELECTED_USB [simulated_device_bytes_for_image]\n");return 2;}
    alarm(90);
    input_fd=open(argv[1],O_RDONLY|O_NOFOLLOW);
    if(input_fd<0){fprintf(stderr,"read_only_open_error=%s\n",strerror(errno));return 2;}
    if(fstat(input_fd,&st)){close(input_fd);return 2;}
    if(S_ISREG(st.st_mode))input_bytes=(uint64_t)st.st_size;
#ifdef __APPLE__
    else if((S_ISCHR(st.st_mode)||S_ISBLK(st.st_mode)) && ioctl(input_fd,DKIOCGETBLOCKSIZE,&block_size)==0 && ioctl(input_fd,DKIOCGETBLOCKCOUNT,&count)==0 && block_size && count<=UINT64_MAX/block_size)input_bytes=count*block_size;
#endif
    if(!input_bytes || block_size<512 || block_size>65536 || (block_size&(block_size-1)) || input_bytes%block_size){puts("finding=UNSUPPORTED_INPUT_GEOMETRY");close(input_fd);return 2;}
    target_bytes=input_bytes;
    if(argc==3) {
        char *end=NULL;
        if(!S_ISREG(st.st_mode)){close(input_fd);return 2;}
        target_bytes=strtoull(argv[2],&end,10);
        if(!end || *end || target_bytes<input_bytes || target_bytes%block_size){close(input_fd);return 2;}
    }
    printf("audit.version=1\ninput=%s\ndevice.bytes=%llu\ndevice.block_size=%u\n",argv[1],(unsigned long long)target_bytes,block_size);
    if(!read_at(0,mbr,sizeof(mbr))){puts("finding=MBR_READ_FAILED");close(input_fd);return 2;}
    printf("mbr.signature=%s\n",mbr[510]==0x55&&mbr[511]==0xaa?"OK":"INVALID");
    for(i=0;i<4;i++) if(mbr[446+i*16+4]) {
        uint64_t expected=target_bytes/block_size-1;
        if(expected>0xffffffffULL)expected=0xffffffffULL;
        printf("mbr.partition.%u.type=0x%02x active=0x%02x first=%u sectors=%u\n",i+1,mbr[446+i*16+4],mbr[446+i*16],le32(mbr+446+i*16+8),le32(mbr+446+i*16+12));
        if(mbr[446+i*16+4]==0xee && le32(mbr+446+i*16+12)!=expected)puts("finding=PROTECTIVE_MBR_SIZE_MISMATCH");
    }
    if(!header_at(1,h)) {
        puts("gpt.primary=INVALID_OR_ABSENT");
        for(i=0;i<4;i++) {
            unsigned type=mbr[446+i*16+4];
            if(type==0xee)puts("finding=PROTECTIVE_MBR_WITH_INVALID_GPT");
            if(type==1 || type==4 || type==6 || type==0xb || type==0xc || type==0xe || type==0xef)
                audit_fat((uint64_t)le32(mbr+446+i*16+8)*block_size,(uint64_t)le32(mbr+446+i*16+12)*block_size,i+1);
        }
        close(input_fd);return 0;
    }
    puts("gpt.primary=VALID");printf("gpt.disk_guid=");hex(h+56,16);puts("");
    last=target_bytes/block_size-1;
    printf("gpt.backup_lba=%llu\ngpt.device_last_lba=%llu\n",(unsigned long long)le64(h+32),(unsigned long long)last);
    printf("gpt.backup_at_device_end=%s\n",le64(h+32)==last?"YES":"NO");
    if(le64(h+32)!=last)puts("finding=GPT_BACKUP_NOT_AT_PHYSICAL_END");
    {
        int valid=header_at(last,backup);
        printf("gpt.backup_at_physical_end_crc=%s\n",valid?"VALID":"INVALID_OR_UNREADABLE");
        if(!valid)puts("finding=GPT_BACKUP_INVALID_OR_UNREADABLE");
    }
    table_lba=le64(h+72);entries=le32(h+80);entry_size=le32(h+84);
    if(!entries || entries>4096 || entry_size<128 || entry_size>4096 || (uint64_t)entries*entry_size>1024*1024 || table_lba>input_bytes/block_size) {puts("finding=INVALID_GPT_TABLE_GEOMETRY");close(input_fd);return 0;}
    bytes=(uint64_t)entries*entry_size;table=malloc((size_t)bytes);
    if(!table || !read_at(table_lba*block_size,table,(size_t)bytes)){free(table);close(input_fd);return 2;}
    if((uint32_t)crc32(0,table,(unsigned int)bytes)!=le32(h+88)){puts("finding=GPT_TABLE_CRC_MISMATCH");free(table);close(input_fd);return 0;}
    puts("gpt.table_crc=VALID");
    if(header_at(last,backup)) {
        unsigned char *other=malloc((size_t)bytes);
        uint64_t other_lba=le64(backup+72);
        int valid=other && other_lba<input_bytes/block_size && le32(backup+80)==entries && le32(backup+84)==entry_size &&
            read_at(other_lba*block_size,other,(size_t)bytes) && (uint32_t)crc32(0,other,(unsigned int)bytes)==le32(backup+88) &&
            !memcmp(table,other,(size_t)bytes) && le64(backup+32)==1 && !memcmp(h+56,backup+56,16);
        printf("gpt.tables_match=%s\n",valid?"YES":"NO");
        if(!valid)puts("finding=GPT_BACKUP_TABLE_MISMATCH");
        free(other);
    }
    for(i=0;i<entries;i++) {
        unsigned char *p=table+i*entry_size;
        uint64_t first=le64(p+32),end=le64(p+40);
        if(!first)continue;
        printf("partition.%u.first=%llu last=%llu attr=0x%llx type=",i+1,(unsigned long long)first,(unsigned long long)end,(unsigned long long)le64(p+48));hex(p,16);puts("");
        if(end<first || end>=target_bytes/block_size){puts("finding=PARTITION_OUT_OF_BOUNDS");continue;}
        if(!memcmp(p,esp,16))audit_fat(first*block_size,(end-first+1)*block_size,i+1);
    }
    free(table);close(input_fd);return 0;
}
