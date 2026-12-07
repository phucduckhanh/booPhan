/* GPL-3.0-or-later. Included after the FAT disk/memory callbacks in PhyDrive.c.
 * Preserve an existing approved/custom ESP icon during Update, independently
 * of the fresh-install default. Every replacement is verified in memory first.
 */
#ifndef BOOPHAN_BOOT_ICON_H
#define BOOPHAN_BOOT_ICON_H
static BYTE *g_BooPhanSavedIcon = NULL;
static int g_BooPhanSavedIconBytes = 0;
static int g_BooPhanSavedIconDisk = -1;

static int BooPhanCaptureBootIcon(HANDLE Drive, UINT64 StartSector, int DiskId)
{
    HANDLE PreviousDrive = g_FatPhyDrive;
    UINT64 PreviousStart = g_Part2StartSec;
    void *File;
    long Size;
    UINT32 Fingerprint; int Index;
    if (g_BooPhanSavedIconDisk != DiskId)
    {
        free(g_BooPhanSavedIcon); g_BooPhanSavedIcon = NULL;
        g_BooPhanSavedIconBytes = 0; g_BooPhanSavedIconDisk = DiskId;
    }
    if (g_BooPhanSavedIcon != NULL) return 1;
    g_FatPhyDrive = Drive; g_Part2StartSec = StartSector;
    fl_init();
    if (fl_attach_media(VentoyFatDiskRead, NULL) == 0)
    {
        File = fl_fopen("/.VolumeIcon.icns", "rb");
        if (File)
        {
            fl_fseek(File, 0, SEEK_END); Size = fl_ftell(File); fl_fseek(File, 0, SEEK_SET);
            if (Size >= 8 && Size <= 2 * SIZE_1MB)
            {
                g_BooPhanSavedIcon = (BYTE *)malloc(Size);
                if (g_BooPhanSavedIcon && fl_fread(g_BooPhanSavedIcon, 1, (int)Size, File) == Size &&
                    memcmp(g_BooPhanSavedIcon, "icns", 4) == 0 &&
                    (((UINT32)g_BooPhanSavedIcon[4] << 24) | ((UINT32)g_BooPhanSavedIcon[5] << 16) |
                    ((UINT32)g_BooPhanSavedIcon[6] << 8) | g_BooPhanSavedIcon[7]) == (UINT32)Size)
                    g_BooPhanSavedIconBytes = (int)Size;
                else { free(g_BooPhanSavedIcon); g_BooPhanSavedIcon = NULL; }
            }
            fl_fclose(File);
            /* Earlier packages used the data-volume icon on both partitions.
             * Migrate that exact shipped asset; preserve genuine custom icons. */
            if (g_BooPhanSavedIconBytes == 1349191)
            {
                Fingerprint = 2166136261U;
                for (Index = 0; Index < g_BooPhanSavedIconBytes; Index++)
                    Fingerprint = (Fingerprint ^ g_BooPhanSavedIcon[Index]) * 16777619U;
                if (Fingerprint == 0xe152b5adU)
                {
                    free(g_BooPhanSavedIcon); g_BooPhanSavedIcon = NULL;
                    g_BooPhanSavedIconBytes = 0;
                    Log("booPhan legacy shared icon migrated to the distinct boot-volume default");
                }
            }
        }
    }
    fl_shutdown();
    g_FatPhyDrive = PreviousDrive; g_Part2StartSec = PreviousStart;
    Log("booPhan existing boot icon captured read-only: bytes=%d", g_BooPhanSavedIconBytes);
    return g_BooPhanSavedIconBytes > 0;
}

static int BooPhanRestoreBootIcon(void)
{
    void *File;
    BYTE *Check, Sector[512];
    char ShortName[12];
    unsigned Root, RootCount, Entries, i, j;
    int Ok = 0;
    if (g_BooPhanSavedIcon == NULL || g_BooPhanSavedIconBytes <= 0) return 0;
    Check = (BYTE *)malloc(g_BooPhanSavedIconBytes);
    if (!Check) return 1;
    fl_init();
    if (fl_attach_media(VentoyFatMemRead, VentoyFatMemWrite) == 0 && fl_remove("/.VolumeIcon.icns") == 0)
    {
        File = fl_fopen("/.VolumeIcon.icns", "wb");
        if (File)
        {
            memcpy(ShortName, ((FL_FILE *)File)->shortfilename, 11); ShortName[11] = 0;
            Ok = fl_fwrite(g_BooPhanSavedIcon, 1, g_BooPhanSavedIconBytes, File) == g_BooPhanSavedIconBytes;
            fl_fflush(File); fl_fclose(File);
            fl_shutdown(); fl_init();
            if (fl_attach_media(VentoyFatMemRead, VentoyFatMemWrite) != 0) Ok = 0;
            File = fl_fopen("/.VolumeIcon.icns", "rb");
            if (File)
            {
                fl_fseek(File, 0, SEEK_END); Ok = Ok && fl_ftell(File) == g_BooPhanSavedIconBytes;
                fl_fseek(File, 0, SEEK_SET);
                Ok = Ok && fl_fread(Check, 1, g_BooPhanSavedIconBytes, File) == g_BooPhanSavedIconBytes &&
                    memcmp(Check, g_BooPhanSavedIcon, g_BooPhanSavedIconBytes) == 0;
                fl_fclose(File);
            }
            else Ok = 0;
        }
    }
    fl_shutdown(); free(Check);
    if (!Ok) { Log("booPhan icon restore failed before attribute update, bytes=%d", g_BooPhanSavedIconBytes); return 1; }
    /* fl_remove/recreate is required to shrink correctly. Reapply Hidden/System. */
    if (!VentoyFatMemRead(0, Sector, 1) || Sector[11] != 0 || Sector[12] != 2 || Sector[16] != 2) return 1;
    Entries = Sector[17] | ((unsigned)Sector[18] << 8);
    Root = (Sector[14] | ((unsigned)Sector[15] << 8)) + 2 * (Sector[22] | ((unsigned)Sector[23] << 8));
    RootCount = (Entries * 32 + 511) / 512;
    if (!RootCount || Root >= 65536 || RootCount > 65536 - Root) return 1;
    for (i = 0; i < RootCount; i++)
    {
        if (!VentoyFatMemRead(Root + i, Sector, 1)) return 1;
        for (j = 0; j < 512; j += 32)
        {
            if (Sector[j] != 0xe5 && Sector[j + 11] != 0x0f && memcmp(Sector + j, ShortName, 11) == 0)
            {
                Sector[j + 11] |= 6;
                if (!VentoyFatMemWrite(Root + i, Sector, 1)) return 1;
                Log("booPhan approved boot icon preserved; size, bytes and hidden flags verified");
                return 0;
            }
        }
    }
    Log("booPhan icon restored but short-name attribute lookup failed: %.11s root=%u count=%u", ShortName, Root, RootCount);
    return 1;
}
#endif
