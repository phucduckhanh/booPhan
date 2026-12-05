/******************************************************************************
 * Ventoy.c
 *
 * Copyright (c) 2020, longpanda <admin@ventoy.net>
 *
 * This program is free software; you can redistribute it and/or
 * modify it under the terms of the GNU General Public License as
 * published by the Free Software Foundation; either version 3 of the
 * License, or (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful, but
 * WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
 * General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, see <http://www.gnu.org/licenses/>.
 *
 */

#include <Uefi.h>
#include <Library/DebugLib.h>
#include <Library/PrintLib.h>
#include <Library/UefiLib.h>
#include <Library/BaseMemoryLib.h>
#include <Library/DevicePathLib.h>
#include <Library/MemoryAllocationLib.h>
#include <Library/UefiBootServicesTableLib.h>
#include <Library/UefiRuntimeServicesTableLib.h>
#include <Library/UefiApplicationEntryPoint.h>
#include <Protocol/LoadedImage.h>
#include <Protocol/Smbios.h>
#include <IndustryStandard/SmBios.h>
#include <Guid/FileInfo.h>
#include <Guid/FileSystemInfo.h>
#include <Protocol/BlockIo.h>
#include <Protocol/RamDisk.h>
#include <Protocol/SimpleFileSystem.h>
#include <Protocol/DriverBinding.h>
#include <Ventoy.h>
#include "BooPhanVersion.h"

BOOLEAN gDebugPrint = FALSE;
BOOLEAN gBootFallBack = FALSE;
BOOLEAN gDotEfiBoot = FALSE;
BOOLEAN gLoadIsoEfi = FALSE;
BOOLEAN gIsoUdf = FALSE;
ventoy_ram_disk g_ramdisk_param;
ventoy_chain_head *g_chain;
void *g_vtoy_img_location_buf;
ventoy_img_chunk *g_chunk;
UINT8 *g_os_param_reserved;
UINT32 g_img_chunk_num;
ventoy_override_chunk *g_override_chunk;
UINT32 g_override_chunk_num;
ventoy_virt_chunk *g_virt_chunk;
UINT32 g_virt_chunk_num;
vtoy_block_data gBlockData;
static grub_env_get_pf grub_env_get = NULL;
static grub_env_set_pf grub_env_set = NULL;

ventoy_grub_param_file_replace *g_file_replace_list = NULL;
ventoy_efi_file_replace g_efi_file_replace;

ventoy_grub_param_file_replace *g_img_replace_list = NULL;
ventoy_efi_file_replace g_img_file_replace[VTOY_MAX_CONF_REPLACE];

CONST CHAR16 gIso9660EfiDriverPath[] = ISO9660_EFI_DRIVER_PATH;
CONST CHAR16 gUdfEfiDriverPath[] = UDF_EFI_DRIVER_PATH;

BOOLEAN g_fix_windows_1st_cdrom_issue = FALSE;

STATIC BOOLEAN g_hook_keyboard = FALSE;

CHAR16 gFirstTryBootFile[256] = {0};

STATIC EFI_GET_VARIABLE g_org_get_variable = NULL;
STATIC EFI_EXIT_BOOT_SERVICES g_org_exit_boot_service = NULL;

/* Boot filename */
UINTN gBootFileStartIndex = 1;
CONST CHAR16 *gEfiBootFileName[] =
{
    L"@",
    EFI_REMOVABLE_MEDIA_FILE_NAME,
#if   defined (MDE_CPU_IA32)
    L"\\EFI\\BOOT\\GRUBIA32.EFI",
    L"\\EFI\\BOOT\\BOOTia32.EFI",
    L"\\EFI\\BOOT\\bootia32.efi",
    L"\\efi\\boot\\bootia32.efi",
#elif defined (MDE_CPU_X64)
    L"\\EFI\\BOOT\\GRUBX64.EFI",
    L"\\EFI\\BOOT\\BOOTx64.EFI",
    L"\\EFI\\BOOT\\bootx64.efi",
    L"\\efi\\boot\\bootx64.efi",
#elif defined (MDE_CPU_ARM)
    L"\\EFI\\BOOT\\GRUBARM.EFI",
    L"\\EFI\\BOOT\\BOOTarm.EFI",
    L"\\EFI\\BOOT\\bootarm.efi",
    L"\\efi\\boot\\bootarm.efi",
#elif defined (MDE_CPU_AARCH64)
    L"\\EFI\\BOOT\\GRUBAA64.EFI",
    L"\\EFI\\BOOT\\BOOTaa64.EFI",
    L"\\EFI\\BOOT\\bootaa64.efi",
    L"\\efi\\boot\\bootaa64.efi",
#endif

};

VOID EFIAPI VtoyDebug(IN CONST CHAR8  *Format, ...)
{
    VA_LIST  Marker;
    CHAR16   Buffer[512];

    VA_START (Marker, Format);
    UnicodeVSPrintAsciiFormat(Buffer, sizeof(Buffer), Format, Marker);
    VA_END (Marker);

    gST->ConOut->OutputString(gST->ConOut, Buffer);
}

/* Ghi thông tin chẩn đoán vào phân vùng FAT khởi động hiện có. */
STATIC UINT32 gBootLogSequence = 0;
STATIC VOID ventoy_write_boot_log(IN EFI_HANDLE ImageHandle, IN CONST CHAR16 *Marker, IN EFI_STATUS Result);

STATIC CONST CHAR8 *ventoy_smbios_string(IN EFI_SMBIOS_TABLE_HEADER *Record, IN UINT8 StringIndex)
{
    CONST CHAR8 *Current;
    UINTN Scanned = 0;
    UINTN Length;
    UINTN CurrentIndex = 1;
    CONST UINTN MaxStringBytes = 256;

    if (Record == NULL || StringIndex == 0)
    {
        return "unknown";
    }

    Current = (CONST CHAR8 *)Record + Record->Length;
    while (Scanned < MaxStringBytes)
    {
        Length = 0;
        while (Scanned + Length < MaxStringBytes && Current[Length] != '\0')
        {
            Length++;
        }

        if (Length == 0 || Scanned + Length >= MaxStringBytes)
        {
            return "unknown";
        }

        if (CurrentIndex == StringIndex)
        {
            return Current;
        }

        Current += Length + 1;
        Scanned += Length + 1;
        CurrentIndex++;
    }

    return "unknown";
}

STATIC VOID ventoy_log_platform_information(IN EFI_HANDLE ImageHandle)
{
    EFI_STATUS Status;
    EFI_SMBIOS_PROTOCOL *Smbios = NULL;
    EFI_SMBIOS_HANDLE SmbiosHandle = SMBIOS_HANDLE_PI_RESERVED;
    EFI_SMBIOS_TYPE SmbiosType = EFI_SMBIOS_TYPE_SYSTEM_INFORMATION;
    EFI_SMBIOS_TABLE_HEADER *Record = NULL;
    SMBIOS_TABLE_TYPE1 *SystemInfo;
    CONST CHAR8 *Manufacturer = "unknown";
    CONST CHAR8 *ProductName = "unknown";
    CONST CHAR8 *ProductVersion = "unknown";
    CHAR16 LogMarker[512];

    Status = gBS->LocateProtocol(&gEfiSmbiosProtocolGuid, NULL, (VOID **)&Smbios);
    if (EFI_ERROR(Status) || Smbios == NULL)
    {
        ventoy_write_boot_log(ImageHandle, L"khong_co_giao_thuc_smbios", Status);
        return;
    }

    Status = Smbios->GetNext(Smbios, &SmbiosHandle, &SmbiosType, &Record, NULL);
    if (EFI_ERROR(Status) || Record == NULL)
    {
        ventoy_write_boot_log(ImageHandle, L"khong_tim_thay_ban_ghi_thong_tin_may", Status);
        return;
    }

    if (Record->Length < OFFSET_OF(SMBIOS_TABLE_TYPE1, Version) + sizeof(SystemInfo->Version))
    {
        ventoy_write_boot_log(ImageHandle, L"ban_ghi_smbios_khong_day_du", EFI_COMPROMISED_DATA);
        return;
    }

    SystemInfo = (SMBIOS_TABLE_TYPE1 *)Record;
    Manufacturer = ventoy_smbios_string(Record, SystemInfo->Manufacturer);
    ProductName = ventoy_smbios_string(Record, SystemInfo->ProductName);
    ProductVersion = ventoy_smbios_string(Record, SystemInfo->Version);

    UnicodeSPrint(LogMarker, sizeof(LogMarker), L"nha_san_xuat=%a model=%a phien_ban_may=%a",
                  Manufacturer, ProductName, ProductVersion);
    ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);

    /* These are the boot machine's specifications, not the later log collector. */
    SmbiosHandle = SMBIOS_HANDLE_PI_RESERVED;
    SmbiosType = EFI_SMBIOS_TYPE_PROCESSOR_INFORMATION;
    Status = Smbios->GetNext(Smbios, &SmbiosHandle, &SmbiosType, &Record, NULL);
    if (!EFI_ERROR(Status) && Record != NULL &&
        Record->Length >= OFFSET_OF(SMBIOS_TABLE_TYPE4, CurrentSpeed) + sizeof(UINT16))
    {
        SMBIOS_TABLE_TYPE4 *Cpu = (SMBIOS_TABLE_TYPE4 *)Record;
        UnicodeSPrint(LogMarker, sizeof(LogMarker), L"boot_cpu=%a current_mhz=%u max_mhz=%u",
                      ventoy_smbios_string(Record, Cpu->ProcessorVersion), Cpu->CurrentSpeed, Cpu->MaxSpeed);
        ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
    }
    {
        UINT64 TotalKiB = 0;
        UINTN Count = 0, Unknown = 0, Iteration;
        SmbiosHandle = SMBIOS_HANDLE_PI_RESERVED;
        for (Iteration = 0; Iteration < 256; Iteration++)
        {
            SMBIOS_TABLE_TYPE17 *Memory;
            SmbiosType = EFI_SMBIOS_TYPE_MEMORY_DEVICE;
            Status = Smbios->GetNext(Smbios, &SmbiosHandle, &SmbiosType, &Record, NULL);
            if (EFI_ERROR(Status) || Record == NULL) break;
            if (Record->Length < OFFSET_OF(SMBIOS_TABLE_TYPE17, Size) + sizeof(UINT16))
            { Unknown++; continue; }
            Memory = (SMBIOS_TABLE_TYPE17 *)Record;
            if (Memory->Size == 0) continue;
            if (Memory->Size == 0xFFFF) { Unknown++; continue; }
            if (Memory->Size == 0x7FFF)
            {
                if (Record->Length < OFFSET_OF(SMBIOS_TABLE_TYPE17, ExtendedSize) + sizeof(UINT32))
                { Unknown++; continue; }
                TotalKiB += (UINT64)(Memory->ExtendedSize & 0x7FFFFFFF) * 1024;
            }
            else if (Memory->Size & 0x8000) TotalKiB += Memory->Size & 0x7FFF;
            else TotalKiB += (UINT64)Memory->Size * 1024;
            Count++;
        }
        UnicodeSPrint(LogMarker, sizeof(LogMarker), L"boot_ram_known_mib=%Lu populated_modules=%u unknown_modules=%u",
                      TotalKiB / 1024, (UINT32)Count, (UINT32)Unknown);
        ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
    }
}

STATIC VOID ventoy_utf8_to_unicode(IN CONST CHAR8 *Source, IN UINTN SourceBytes,
                                  OUT CHAR16 *Destination, IN UINTN DestinationChars)
{
    UINTN In = 0;
    UINTN Out = 0;
    UINT8 First;
    UINT8 Second;
    UINT8 Third;
    UINT8 Fourth;
    UINT32 CodePoint;

    if (Destination == NULL || DestinationChars == 0)
    {
        return;
    }

    while (Source != NULL && In < SourceBytes && Source[In] != '\0' && Out + 1 < DestinationChars)
    {
        First = (UINT8)Source[In];
        if (First < 0x80)
        {
            CodePoint = First;
            In++;
        }
        else if ((First & 0xE0) == 0xC0 && In + 1 < SourceBytes && Source[In + 1] != '\0')
        {
            Second = (UINT8)Source[In + 1];
            if ((Second & 0xC0) == 0x80)
            {
                CodePoint = ((UINT32)(First & 0x1F) << 6) | (Second & 0x3F);
                In += 2;
                if (CodePoint < 0x80)
                {
                    CodePoint = '?';
                }
            }
            else
            {
                CodePoint = '?';
                In++;
            }
        }
        else if ((First & 0xF0) == 0xE0 && In + 2 < SourceBytes &&
                 Source[In + 1] != '\0' && Source[In + 2] != '\0')
        {
            Second = (UINT8)Source[In + 1];
            Third = (UINT8)Source[In + 2];
            if ((Second & 0xC0) == 0x80 && (Third & 0xC0) == 0x80)
            {
                CodePoint = ((UINT32)(First & 0x0F) << 12) | ((UINT32)(Second & 0x3F) << 6) | (Third & 0x3F);
                In += 3;
                if (CodePoint < 0x800 || (CodePoint >= 0xD800 && CodePoint <= 0xDFFF))
                {
                    CodePoint = '?';
                }
            }
            else
            {
                CodePoint = '?';
                In++;
            }
        }
        else if ((First & 0xF8) == 0xF0 && In + 3 < SourceBytes && Source[In + 1] != '\0' &&
                 Source[In + 2] != '\0' && Source[In + 3] != '\0')
        {
            Second = (UINT8)Source[In + 1];
            Third = (UINT8)Source[In + 2];
            Fourth = (UINT8)Source[In + 3];
            if ((Second & 0xC0) == 0x80 && (Third & 0xC0) == 0x80 && (Fourth & 0xC0) == 0x80)
            {
                CodePoint = ((UINT32)(First & 0x07) << 18) | ((UINT32)(Second & 0x3F) << 12) |
                            ((UINT32)(Third & 0x3F) << 6) | (Fourth & 0x3F);
                In += 4;
                if (CodePoint < 0x10000 || CodePoint > 0x10FFFF)
                {
                    CodePoint = '?';
                }
            }
            else
            {
                CodePoint = '?';
                In++;
            }
        }
        else
        {
            CodePoint = '?';
            In++;
        }

        if (CodePoint > 0xFFFF)
        {
            if (Out + 2 >= DestinationChars)
            {
                break;
            }

            CodePoint -= 0x10000;
            Destination[Out++] = (CHAR16)(0xD800 + (CodePoint >> 10));
            Destination[Out++] = (CHAR16)(0xDC00 + (CodePoint & 0x3FF));
        }
        else
        {
            Destination[Out++] = (CHAR16)CodePoint;
        }
    }

    Destination[Out] = L'\0';
}

STATIC VOID ventoy_write_boot_log(IN EFI_HANDLE ImageHandle, IN CONST CHAR16 *Marker, IN EFI_STATUS Result)
{
    EFI_STATUS Status;
    EFI_LOADED_IMAGE_PROTOCOL *LoadedImage = NULL;
    EFI_SIMPLE_FILE_SYSTEM_PROTOCOL *BootFs = NULL;
    EFI_FILE_PROTOCOL *Root = NULL;
    EFI_FILE_PROTOCOL *LogFile = NULL;
    EFI_TIME Time;
    UINTN Size;
    UINT64 Position = 0;
    CHAR16 TimeText[40];
    CHAR16 Line[768];
    CHAR16 Bom = 0xFEFF;
    CHAR16 NewLine[] = L"\r\n";

    if (Marker == NULL)
    {
        return;
    }

    Status = gBS->HandleProtocol(ImageHandle, &gEfiLoadedImageProtocolGuid, (VOID **)&LoadedImage);
    if (EFI_ERROR(Status) || LoadedImage == NULL)
    {
        VtoyDebug("booPhan: khong doc duoc anh da nap de ghi log: %r\r\n", Status);
        return;
    }

    Status = gBS->HandleProtocol(LoadedImage->DeviceHandle, &gEfiSimpleFileSystemProtocolGuid, (VOID **)&BootFs);
    if (EFI_ERROR(Status) || BootFs == NULL)
    {
        VtoyDebug("booPhan: khong mo duoc he thong tep khoi dong de ghi log: %r\r\n", Status);
        return;
    }

    Status = BootFs->OpenVolume(BootFs, &Root);
    if (EFI_ERROR(Status) || Root == NULL)
    {
        VtoyDebug("booPhan: khong mo duoc phan vung khoi dong de ghi log: %r\r\n", Status);
        return;
    }

    Status = Root->Open(Root, &LogFile, L"\\booPhan-BootLog.txt",
                        EFI_FILE_MODE_READ | EFI_FILE_MODE_WRITE | EFI_FILE_MODE_CREATE,
                        EFI_FILE_ARCHIVE);
    if (!EFI_ERROR(Status) && LogFile != NULL)
    {
        Status = LogFile->SetPosition(LogFile, (UINT64)-1);
        if (!EFI_ERROR(Status))
        {
            Status = LogFile->GetPosition(LogFile, &Position);
        }

        if (!EFI_ERROR(Status))
        {
            if (Position == 0)
            {
                Size = sizeof(Bom);
                Status = LogFile->Write(LogFile, &Size, &Bom);
            }

            if (!EFI_ERROR(Status))
            {
                if (!EFI_ERROR(gRT->GetTime(&Time, NULL)))
                {
                    UnicodeSPrint(TimeText, sizeof(TimeText), L"%04u-%02u-%02uT%02u:%02u:%02u",
                                  Time.Year, Time.Month, Time.Day, Time.Hour, Time.Minute, Time.Second);
                }
                else
                {
                    UnicodeSPrint(TimeText, sizeof(TimeText), L"khong_co_thoi_gian");
                }

                gBootLogSequence++;
                UnicodeSPrint(Line, sizeof(Line), L"[%04u] %s ma_uefi=%r giai_doan=%s",
                              gBootLogSequence, TimeText, Result, Marker);
                Size = StrSize(Line) - sizeof(CHAR16);
                Status = LogFile->Write(LogFile, &Size, Line);
            }

            if (!EFI_ERROR(Status))
            {
                Size = sizeof(NewLine) - sizeof(CHAR16);
                Status = LogFile->Write(LogFile, &Size, NewLine);
            }

            if (!EFI_ERROR(Status))
            {
                Status = LogFile->Flush(LogFile);
            }
        }

        if (EFI_ERROR(Status))
        {
            VtoyDebug("booPhan: ghi log khoi dong that bai: %r\r\n", Status);
        }

        LogFile->Close(LogFile);
    }
    else
    {
        VtoyDebug("booPhan: mo tep log khoi dong that bai: %r\r\n", Status);
    }

    Root->Close(Root);
}

VOID EFIAPI ventoy_clear_input(VOID)
{
    EFI_INPUT_KEY Key;
    UINTN Attempts = 0;

    gST->ConIn->Reset(gST->ConIn, FALSE);
    while (Attempts++ < 32 && EFI_SUCCESS == gST->ConIn->ReadKeyStroke(gST->ConIn, &Key))
    {
        ;
    }
    gST->ConIn->Reset(gST->ConIn, FALSE);
}

static void EFIAPI ventoy_dump_img_chunk(ventoy_chain_head *chain)
{
    UINT32 i;
    int errcnt = 0;
    UINT64 img_sec = 0;
    ventoy_img_chunk *chunk;

    chunk = (ventoy_img_chunk *)((char *)chain + chain->img_chunk_offset);

    debug("##################### ventoy_dump_img_chunk #######################");

    for (i = 0; i < chain->img_chunk_num; i++)
    {
        debug("%2u: [ %u - %u ] <==> [ %llu - %llu ]",
               i, chunk[i].img_start_sector, chunk[i].img_end_sector,
               chunk[i].disk_start_sector, chunk[i].disk_end_sector);

        if (i > 0 && (chunk[i].img_start_sector != chunk[i - 1].img_end_sector + 1))
        {
            errcnt++;
        }

        img_sec += chunk[i].img_end_sector - chunk[i].img_start_sector + 1;
    }

    if (errcnt == 0 && (img_sec * 2048 == g_chain->real_img_size_in_bytes))
    {
        debug("image chunk size check success");
    }
    else
    {
        debug("image chunk size check failed %d", errcnt);
    }

    ventoy_debug_pause();
}

static void EFIAPI ventoy_dump_override_chunk(ventoy_chain_head *chain)
{
    UINT32 i;
    ventoy_override_chunk *chunk;

    chunk = (ventoy_override_chunk *)((char *)chain + chain->override_chunk_offset);

    debug("##################### ventoy_dump_override_chunk #######################");

    for (i = 0; i < g_override_chunk_num; i++)
    {
        debug("%2u: [ %llu, %u ]", i, chunk[i].img_offset, chunk[i].override_size);
    }

    ventoy_debug_pause();
}

static void EFIAPI ventoy_dump_virt_chunk(ventoy_chain_head *chain)
{
    UINT32 i;
    ventoy_virt_chunk *node;

    debug("##################### ventoy_dump_virt_chunk #######################");
    debug("virt_chunk_offset=%u", chain->virt_chunk_offset);
    debug("virt_chunk_num=%u",    chain->virt_chunk_num);

    node = (ventoy_virt_chunk *)((char *)chain + chain->virt_chunk_offset);
    for (i = 0; i < chain->virt_chunk_num; i++, node++)
    {
        debug("%2u: mem:[ %u, %u, %u ]  remap:[ %u, %u, %u ]", i,
               node->mem_sector_start,
               node->mem_sector_end,
               node->mem_sector_offset,
               node->remap_sector_start,
               node->remap_sector_end,
               node->org_sector_start);
    }

    ventoy_debug_pause();
}

static void EFIAPI ventoy_dump_chain(ventoy_chain_head *chain)
{
    UINT32 i = 0;
    UINT8 chksum = 0;
    UINT8 *guid;

    guid = chain->os_param.vtoy_disk_guid;
    for (i = 0; i < sizeof(ventoy_os_param); i++)
    {
        chksum += *((UINT8 *)(&(chain->os_param)) + i);
    }

    debug("##################### ventoy_dump_chain #######################");

    debug("os_param->chksum=0x%x (%a)", chain->os_param.chksum, chksum ? "FAILED" : "SUCCESS");
    debug("os_param->vtoy_disk_guid=%02x%02x%02x%02x", guid[0], guid[1], guid[2], guid[3]);
    debug("os_param->vtoy_disk_size=%llu",     chain->os_param.vtoy_disk_size);
    debug("os_param->vtoy_disk_part_id=%u",    chain->os_param.vtoy_disk_part_id);
    debug("os_param->vtoy_disk_part_type=%u",  chain->os_param.vtoy_disk_part_type);
    debug("os_param->vtoy_img_path=<%a>",      chain->os_param.vtoy_img_path);
    debug("os_param->vtoy_img_size=<%llu>",    chain->os_param.vtoy_img_size);
    debug("os_param->vtoy_img_location_addr=<0x%llx>", chain->os_param.vtoy_img_location_addr);
    debug("os_param->vtoy_img_location_len=<%u>",    chain->os_param.vtoy_img_location_len);
    debug("os_param->vtoy_reserved=<%u %u %u %u %u %u %u>",
          g_os_param_reserved[0],
          g_os_param_reserved[1],
          g_os_param_reserved[2],
          g_os_param_reserved[3],
          g_os_param_reserved[4],
          g_os_param_reserved[5],
          g_os_param_reserved[6]
          );

    ventoy_debug_pause();

    debug("chain->disk_drive=0x%x",          chain->disk_drive);
    debug("chain->disk_sector_size=%u",      chain->disk_sector_size);
    debug("chain->real_img_size_in_bytes=%llu",   chain->real_img_size_in_bytes);
    debug("chain->virt_img_size_in_bytes=%llu", chain->virt_img_size_in_bytes);
    debug("chain->boot_catalog=%u",          chain->boot_catalog);
    debug("chain->img_chunk_offset=%u",      chain->img_chunk_offset);
    debug("chain->img_chunk_num=%u",         chain->img_chunk_num);
    debug("chain->override_chunk_offset=%u", chain->override_chunk_offset);
    debug("chain->override_chunk_num=%u",    chain->override_chunk_num);

    ventoy_debug_pause();

    ventoy_dump_img_chunk(chain);
    ventoy_dump_override_chunk(chain);
    ventoy_dump_virt_chunk(chain);
}

static int ventoy_update_image_location(ventoy_os_param *param)
{
    EFI_STATUS Status = EFI_SUCCESS;
    UINT8 chksum = 0;
    unsigned int i;
    unsigned int length;
    UINTN address = 0;
    void *buffer = NULL;
    ventoy_image_location *location = NULL;
    ventoy_image_disk_region *region = NULL;
    ventoy_img_chunk *chunk = g_chunk;

    length = sizeof(ventoy_image_location) + (g_img_chunk_num - 1) * sizeof(ventoy_image_disk_region);

    Status = gBS->AllocatePool(EfiRuntimeServicesData, length + 4096 * 2, &buffer);
    if (EFI_ERROR(Status) || NULL == buffer)
    {
        debug("Failed to allocate runtime pool %r\n", Status);
        return 1;
    }

    address = (UINTN)buffer;
    g_vtoy_img_location_buf = buffer;

    if (address % 4096)
    {
        address += 4096 - (address % 4096);
    }

    param->chksum = 0;
    param->vtoy_img_location_addr = address;
    param->vtoy_img_location_len = length;

    /* update check sum */
    for (i = 0; i < sizeof(ventoy_os_param); i++)
    {
        chksum += *((UINT8 *)param + i);
    }
    param->chksum = (chksum == 0) ? 0 : (UINT8)(0x100 - chksum);

    location = (ventoy_image_location *)(unsigned long)(param->vtoy_img_location_addr);
    if (NULL == location)
    {
        return 0;
    }

    CopyMem(&location->guid, &param->guid, sizeof(ventoy_guid));
    location->image_sector_size = gSector512Mode ? 512 : 2048;
    location->disk_sector_size  = g_chain->disk_sector_size;
    location->region_count = g_img_chunk_num;

    region = location->regions;

    if (gSector512Mode)
    {
        for (i = 0; i < g_img_chunk_num; i++)
        {
            region->image_sector_count = chunk->disk_end_sector - chunk->disk_start_sector + 1;
            region->image_start_sector = chunk->img_start_sector * 4;
            region->disk_start_sector  = chunk->disk_start_sector;
            region++;
            chunk++;
        }
    }
    else
    {
        for (i = 0; i < g_img_chunk_num; i++)
        {
            region->image_sector_count = chunk->img_end_sector - chunk->img_start_sector + 1;
            region->image_start_sector = chunk->img_start_sector;
            region->disk_start_sector  = chunk->disk_start_sector;
            region++;
            chunk++;
        }
    }

    return 0;
}

EFI_HANDLE EFIAPI ventoy_get_parent_handle(IN EFI_DEVICE_PATH_PROTOCOL *pDevPath)
{
    EFI_HANDLE Handle = NULL;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_DEVICE_PATH_PROTOCOL *pLastNode = NULL;
    EFI_DEVICE_PATH_PROTOCOL *pCurNode = NULL;
    EFI_DEVICE_PATH_PROTOCOL *pTmpDevPath = NULL;

    pTmpDevPath = DuplicateDevicePath(pDevPath);
    if (!pTmpDevPath)
    {
        return NULL;
    }

    pCurNode = pTmpDevPath;
    while (!IsDevicePathEnd(pCurNode))
    {
        pLastNode = pCurNode;
        pCurNode = NextDevicePathNode(pCurNode);
    }
    if (pLastNode)
    {
        CopyMem(pLastNode, pCurNode, sizeof(EFI_DEVICE_PATH_PROTOCOL));
    }

    pCurNode = pTmpDevPath;
    Status = gBS->LocateDevicePath(&gEfiDevicePathProtocolGuid, &pCurNode, &Handle);
    debug("Status:%r Parent Handle:%p DP:%s", Status, Handle, ConvertDevicePathToText(pTmpDevPath, FALSE, FALSE));

    FreePool(pTmpDevPath);

    return Handle;
}

STATIC ventoy_ram_disk g_backup_ramdisk_param;
STATIC ventoy_os_param g_backup_os_param_var;


EFI_STATUS EFIAPI ventoy_save_ramdisk_param(VOID)
{
    UINTN DataSize;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_GUID VarGuid = VENTOY_GUID;

    DataSize = sizeof(g_backup_ramdisk_param);
    Status = gRT->GetVariable(L"VentoyRamDisk", &VarGuid, NULL, &DataSize, &g_backup_ramdisk_param);
    if (!EFI_ERROR(Status))
    {
        debug("find previous ramdisk variable <%llu>", g_backup_ramdisk_param.DiskSize);
    }

    Status = gRT->SetVariable(L"VentoyRamDisk", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  sizeof(g_ramdisk_param), &(g_ramdisk_param));
    debug("set ramdisk variable %r", Status);

    return Status;
}

EFI_STATUS EFIAPI ventoy_delete_ramdisk_param(VOID)
{
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_GUID VarGuid = VENTOY_GUID;

    if (g_backup_ramdisk_param.DiskSize > 0 && g_backup_ramdisk_param.PhyAddr > 0)
    {
        Status = gRT->SetVariable(L"VentoyRamDisk", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  sizeof(g_backup_ramdisk_param), &g_backup_ramdisk_param);
        debug("resotre ramdisk variable %r", Status);
    }
    else
    {
        Status = gRT->SetVariable(L"VentoyRamDisk", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  0, NULL);
        debug("delete ramdisk variable %r", Status);
    }

    return Status;
}

EFI_STATUS EFIAPI ventoy_save_variable(VOID)
{
    UINTN DataSize;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_GUID VarGuid = VENTOY_GUID;

    DataSize = sizeof(g_backup_os_param_var);
    Status = gRT->GetVariable(L"VentoyOsParam", &VarGuid, NULL, &DataSize, &g_backup_os_param_var);
    if (!EFI_ERROR(Status))
    {
        debug("find previous efi variable <%a>", g_backup_os_param_var.vtoy_img_path);
    }

    Status = gRT->SetVariable(L"VentoyOsParam", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  sizeof(g_chain->os_param), &(g_chain->os_param));
    debug("set efi variable %r", Status);

    return Status;
}

EFI_STATUS EFIAPI ventoy_delete_variable(VOID)
{
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_GUID VarGuid = VENTOY_GUID;

    if (0 == CompareMem(&(g_backup_os_param_var.guid), &VarGuid, sizeof(EFI_GUID)))
    {
        Status = gRT->SetVariable(L"VentoyOsParam", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  sizeof(g_backup_os_param_var), &(g_backup_os_param_var));
        debug("restore efi variable %r", Status);
    }
    else
    {
        Status = gRT->SetVariable(L"VentoyOsParam", &VarGuid,
                  EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                  0, NULL);
        debug("delete efi variable %r", Status);
    }

    return Status;
}

#if (VENTOY_DEVICE_WARN != 0)
STATIC VOID ventoy_warn_invalid_device(VOID)
{
    STATIC BOOLEAN flag = FALSE;

    if (flag)
    {
        return;
    }

    flag = TRUE;
    gST->ConOut->ClearScreen(gST->ConOut);
    gST->ConOut->OutputString(gST->ConOut, VTOY_WARNING L"\r\n");
    gST->ConOut->OutputString(gST->ConOut, VTOY_WARNING L"\r\n");
    gST->ConOut->OutputString(gST->ConOut, VTOY_WARNING L"\r\n\r\n\r\n");

    gST->ConOut->OutputString(gST->ConOut, L"This is NOT a standard booPhan device and is NOT supported.\r\n\r\n");
    gST->ConOut->OutputString(gST->ConOut, L"For booPhan support, contact Telegram @phucduckhanh\r\n");

    gST->ConOut->OutputString(gST->ConOut, L"\r\n\r\nWill exit after 10 seconds ...... ");

    sleep(10);
}
#else
STATIC VOID ventoy_warn_invalid_device(VOID)
{

}
#endif

STATIC EFI_STATUS EFIAPI ventoy_load_image
(
    IN EFI_HANDLE ImageHandle,
    IN EFI_DEVICE_PATH_PROTOCOL *pDevicePath,
    IN CONST CHAR16 *FileName,
    IN UINTN FileNameLen,
    OUT EFI_HANDLE *Image
)
{
    EFI_STATUS Status = EFI_SUCCESS;
    CHAR16 TmpBuf[256] = {0};
    FILEPATH_DEVICE_PATH *pFilePath = NULL;
    EFI_DEVICE_PATH_PROTOCOL *pImgPath = NULL;

    pFilePath = (FILEPATH_DEVICE_PATH *)TmpBuf;
    pFilePath->Header.Type = MEDIA_DEVICE_PATH;
    pFilePath->Header.SubType = MEDIA_FILEPATH_DP;
    pFilePath->Header.Length[0] = FileNameLen + sizeof(EFI_DEVICE_PATH_PROTOCOL);
    pFilePath->Header.Length[1] = 0;
    CopyMem(pFilePath->PathName, FileName, FileNameLen);

    pImgPath = AppendDevicePathNode(pDevicePath, (EFI_DEVICE_PATH_PROTOCOL *)pFilePath);
    if (!pImgPath)
    {
        return EFI_NOT_FOUND;
    }

    Status = gBS->LoadImage(FALSE, ImageHandle, pImgPath, NULL, 0, Image);

    debug("Load Image File %r DP: <%s>", Status, ConvertDevicePathToText(pImgPath, FALSE, FALSE));

    FreePool(pImgPath);

    return Status;
}


STATIC EFI_STATUS EFIAPI ventoy_find_iso_disk(IN EFI_HANDLE ImageHandle)
{
    UINTN i = 0;
    UINTN Count = 0;
    UINT64 DiskSize = 0;
    MBR_HEAD *pMBR = NULL;
    UINT8 *pBuffer = NULL;
    EFI_HANDLE *Handles;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_BLOCK_IO_PROTOCOL *pBlockIo;

    pBuffer = AllocatePool(2048);
    if (!pBuffer)
    {
        return EFI_OUT_OF_RESOURCES;
    }

    Status = gBS->LocateHandleBuffer(ByProtocol, &gEfiBlockIoProtocolGuid,
                                     NULL, &Count, &Handles);
    if (EFI_ERROR(Status))
    {
        FreePool(pBuffer);
        return Status;
    }

    for (i = 0; i < Count; i++)
    {
        Status = gBS->HandleProtocol(Handles[i], &gEfiBlockIoProtocolGuid, (VOID **)&pBlockIo);
        if (EFI_ERROR(Status))
        {
            continue;
        }

        DiskSize = (pBlockIo->Media->LastBlock + 1) * pBlockIo->Media->BlockSize;
        debug("This Disk size: %llu", DiskSize);
        if (g_chain->os_param.vtoy_disk_size != DiskSize)
        {
            continue;
        }

        Status = pBlockIo->ReadBlocks(pBlockIo, pBlockIo->Media->MediaId, 0, 512, pBuffer);
        if (EFI_ERROR(Status))
        {
            debug("ReadBlocks filed %r", Status);
            continue;
        }

        if (CompareMem(g_chain->os_param.vtoy_disk_guid, pBuffer + 0x180, 16) == 0 &&
            CompareMem(g_chain->os_param.vtoy_disk_signature, pBuffer + 0x1b8, 4) == 0)
        {
            pMBR = (MBR_HEAD *)pBuffer;
            if (g_os_param_reserved[6] == 0 && pMBR->PartTbl[0].FsFlag != 0xEE)
            {
                if (pMBR->PartTbl[0].StartSectorId != 2048 ||
                    pMBR->PartTbl[1].SectorCount != 65536 ||
                    pMBR->PartTbl[1].StartSectorId != pMBR->PartTbl[0].StartSectorId + pMBR->PartTbl[0].SectorCount)
                {
                    debug("Failed to check disk part table");
                    ventoy_warn_invalid_device();
                }
            }

            gBlockData.RawBlockIoHandle = Handles[i];
            gBlockData.pRawBlockIo = pBlockIo;
            gBS->OpenProtocol(Handles[i], &gEfiDevicePathProtocolGuid,
                              (VOID **)&(gBlockData.pDiskDevPath),
                              ImageHandle,
                              Handles[i],
                              EFI_OPEN_PROTOCOL_GET_PROTOCOL);

            debug("Find Ventoy Disk Sig Handle:%p DP:%s", Handles[i],
                ConvertDevicePathToText(gBlockData.pDiskDevPath, FALSE, FALSE));
            break;
        }
    }

    FreePool(Handles);

    if (i >= Count)
    {
        return EFI_NOT_FOUND;
    }
    else
    {
        return EFI_SUCCESS;
    }
}


STATIC EFI_STATUS EFIAPI ventoy_find_iso_disk_fs(IN EFI_HANDLE ImageHandle)
{
    UINTN i = 0;
    UINTN Count = 0;
    EFI_HANDLE Parent = NULL;
    EFI_HANDLE *Handles = NULL;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_SIMPLE_FILE_SYSTEM_PROTOCOL *pFile = NULL;
    EFI_DEVICE_PATH_PROTOCOL *pDevPath = NULL;

    Status = gBS->LocateHandleBuffer(ByProtocol, &gEfiSimpleFileSystemProtocolGuid,
                                     NULL, &Count, &Handles);
    if (EFI_ERROR(Status))
    {
        return Status;
    }

    debug("ventoy_find_iso_disk_fs fs count:%u", Count);

    for (i = 0; i < Count; i++)
    {
        Status = gBS->HandleProtocol(Handles[i], &gEfiSimpleFileSystemProtocolGuid, (VOID **)&pFile);
        if (EFI_ERROR(Status))
        {
            continue;
        }

        Status = gBS->OpenProtocol(Handles[i], &gEfiDevicePathProtocolGuid,
                                   (VOID **)&pDevPath,
                                   ImageHandle,
                                   Handles[i],
                                   EFI_OPEN_PROTOCOL_GET_PROTOCOL);
        if (EFI_ERROR(Status))
        {
            debug("Failed to open device path protocol %r", Status);
            continue;
        }

        debug("Handle:%p FS DP: <%s>", Handles[i], ConvertDevicePathToText(pDevPath, FALSE, FALSE));
        Parent = ventoy_get_parent_handle(pDevPath);

        if (Parent == gBlockData.RawBlockIoHandle)
        {
            debug("Find ventoy disk fs");
            gBlockData.DiskFsHandle = Handles[i];
            gBlockData.pDiskFs = pFile;
            gBlockData.pDiskFsDevPath = pDevPath;
            break;
        }
    }

    FreePool(Handles);

    return EFI_SUCCESS;
}

STATIC EFI_STATUS EFIAPI ventoy_load_isoefi_driver(IN EFI_HANDLE ImageHandle)
{
    EFI_HANDLE Image = NULL;
    EFI_STATUS Status = EFI_SUCCESS;
    CHAR16 LogVar[4] = L"5";

    if (gIsoUdf)
    {
        Status = ventoy_load_image(ImageHandle, gBlockData.pDiskFsDevPath,
                                   gUdfEfiDriverPath,
                                   sizeof(gUdfEfiDriverPath),
                                   &Image);
        debug("load iso UDF efi driver status:%r", Status);
    }
    else
    {
        Status = ventoy_load_image(ImageHandle, gBlockData.pDiskFsDevPath,
                                   gIso9660EfiDriverPath,
                                   sizeof(gIso9660EfiDriverPath),
                                   &Image);
        debug("load iso 9660 efi driver status:%r", Status);
    }

    if (gDebugPrint)
    {
        gRT->SetVariable(L"FS_LOGGING", &gShellVariableGuid,
                         EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                         sizeof(LogVar), LogVar);
    }

    gRT->SetVariable(L"FS_NAME_NOCASE", &gShellVariableGuid,
                     EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS,
                     sizeof(LogVar), LogVar);

    gBlockData.IsoDriverImage = Image;
    Status = gBS->StartImage(Image, NULL, NULL);
    debug("Start iso efi driver status:%r", Status);

    return EFI_SUCCESS;
}

STATIC EFI_STATUS ventoy_proc_img_replace_name(ventoy_grub_param_file_replace *replace)
{
    UINT32 i;
    char tmp[256];

    if (replace->magic != GRUB_IMG_REPLACE_MAGIC)
    {
        return EFI_SUCCESS;
    }

    if (replace->old_file_name[0][0] == 0)
    {
        return EFI_SUCCESS;
    }

    AsciiStrCpyS(tmp, sizeof(tmp), replace->old_file_name[0]);

    for (i = 0; i < 256 && tmp[i]; i++)
    {
        if (tmp[i] == '/')
        {
            tmp[i] = '\\';
        }
    }

    AsciiStrCpyS(replace->old_file_name[0], 256, tmp);
    return EFI_SUCCESS;
}

EFI_STATUS EFIAPI ventoy_get_variable_wrapper
(
    IN     CHAR16                      *VariableName,
    IN     EFI_GUID                    *VendorGuid,
    OUT    UINT32                      *Attributes,    OPTIONAL
    IN OUT UINTN                       *DataSize,
    OUT    VOID                        *Data           OPTIONAL
)
{
    EFI_STATUS Status = EFI_SUCCESS;

    Status = g_org_get_variable(VariableName, VendorGuid, Attributes, DataSize, Data);
    if (StrCmp(VariableName, L"SecureBoot") == 0)
    {
        if ((*DataSize == 1) && Data)
        {
            *(UINT8 *)Data = 0;
        }
    }

    return Status;
}

EFI_STATUS EFIAPI ventoy_exit_boot_service_wrapper
(
    IN  EFI_HANDLE                   ImageHandle,
    IN  UINTN                        MapKey
)
{
    if (g_org_get_variable)
    {
        gRT->GetVariable = g_org_get_variable;
        g_org_get_variable = NULL;
    }

    return g_org_exit_boot_service(ImageHandle, MapKey);
}

STATIC EFI_STATUS EFIAPI ventoy_disable_secure_boot(IN EFI_HANDLE ImageHandle)
{
    UINT8 Value = 0;
    UINTN DataSize = 1;
    EFI_STATUS Status = EFI_SUCCESS;

    Status = gRT->GetVariable(L"SecureBoot", &gEfiGlobalVariableGuid, NULL, &DataSize, &Value);
    if (!EFI_ERROR(Status))
    {
        if (DataSize == 1 && Value == 0)
        {
            debug("Current secure boot is off, no need to disable");
            return EFI_SUCCESS;
        }
    }

    debug("ventoy_disable_secure_boot");

    /* step1: wrapper security protocol. */
    /* Do we still need it since we have been loaded ? */


    /* step2: fake SecureBoot variable */
    g_org_exit_boot_service = gBS->ExitBootServices;
    gBS->ExitBootServices = ventoy_exit_boot_service_wrapper;

    g_org_get_variable = gRT->GetVariable;
    gRT->GetVariable = ventoy_get_variable_wrapper;

    return EFI_SUCCESS;
}


STATIC EFI_STATUS EFIAPI ventoy_parse_cmdline(IN EFI_HANDLE ImageHandle)
{
    UINT32 i = 0;
    UINT32 old_cnt = 0;
    UINTN size = 0;
    UINT8 chksum = 0;
    const char *pEnv = NULL;
    CHAR16 *pPos = NULL;
    CHAR16 *pCmdLine = NULL;
    EFI_STATUS Status = EFI_SUCCESS;
    ventoy_grub_param *pGrubParam = NULL;
    EFI_LOADED_IMAGE_PROTOCOL *pImageInfo = NULL;
    ventoy_chain_head *chain = NULL;
    ventoy_grub_param_file_replace *replace = NULL;

    Status = gBS->HandleProtocol(ImageHandle, &gEfiLoadedImageProtocolGuid, (VOID **)&pImageInfo);
    if (EFI_ERROR(Status))
    {
        VtoyDebug("Failed to handle load image protocol %r", Status);
        return Status;
    }

    pCmdLine = (CHAR16 *)AllocatePool(pImageInfo->LoadOptionsSize + 4);
    SetMem(pCmdLine, pImageInfo->LoadOptionsSize + 4, 0);
    CopyMem(pCmdLine, pImageInfo->LoadOptions, pImageInfo->LoadOptionsSize);

    if (StrStr(pCmdLine, L"debug"))
    {
        gDebugPrint = TRUE;
    }

    if (StrStr(pCmdLine, L"fallback"))
    {
        gBootFallBack = TRUE;
    }

    if (StrStr(pCmdLine, L"dotefi"))
    {
        gDotEfiBoot = TRUE;
    }

    if (StrStr(pCmdLine, L"isoefi=on"))
    {
        gLoadIsoEfi = TRUE;
    }

    if (StrStr(pCmdLine, L"iso_udf"))
    {
        gIsoUdf = TRUE;
    }

    pPos = StrStr(pCmdLine, L"FirstTry=@");
    if (pPos)
    {
        pPos += StrLen(L"FirstTry=");
        for (i = 0; i < ARRAY_SIZE(gFirstTryBootFile); i++, pPos++)
        {
            if (*pPos != L' ' && *pPos != L'\t' && *pPos)
            {
                gFirstTryBootFile[i] = (*pPos == '@') ? '\\' : *pPos;
            }
            else
            {
                break;
            }
        }

        gEfiBootFileName[0] = gFirstTryBootFile;
        gBootFileStartIndex = 0;
    }

    debug("cmdline:<%s>", pCmdLine);

    if (gFirstTryBootFile[0])
    {
        debug("First Try:<%s>", gFirstTryBootFile);
    }

    pPos = StrStr(pCmdLine, L"env_param=");
    if (!pPos)
    {
        return EFI_INVALID_PARAMETER;
    }

    pGrubParam = (ventoy_grub_param *)StrHexToUintn(pPos + StrLen(L"env_param="));
    grub_env_set = pGrubParam->grub_env_set;
    grub_env_get = pGrubParam->grub_env_get;
    pEnv = grub_env_get("VTOY_CHKDEV_RESULT_STRING");
    if (!pEnv)
    {
        return EFI_INVALID_PARAMETER;
    }

    if (pEnv[0] != '0' || pEnv[1] != 0)
    {
        ventoy_warn_invalid_device();
        return EFI_INVALID_PARAMETER;
    }

    g_file_replace_list = &pGrubParam->file_replace;
    old_cnt = g_file_replace_list->old_file_cnt;
    debug("file replace: magic:0x%x virtid:%u name count:%u <%a> <%a> <%a> <%a>",
        g_file_replace_list->magic,
        g_file_replace_list->new_file_virtual_id,
        old_cnt,
        old_cnt > 0 ? g_file_replace_list->old_file_name[0] : "",
        old_cnt > 1 ? g_file_replace_list->old_file_name[1] : "",
        old_cnt > 2 ? g_file_replace_list->old_file_name[2] : "",
        old_cnt > 3 ? g_file_replace_list->old_file_name[3] : ""
        );


    for (i = 0; i < VTOY_MAX_CONF_REPLACE; i++)
    {
        replace = pGrubParam->img_replace + i;
        if (replace->magic == GRUB_IMG_REPLACE_MAGIC)
        {
            ventoy_proc_img_replace_name(replace);
            old_cnt = replace->old_file_cnt;
            debug("img replace[%d]: magic:0x%x virtid:%u name count:%u <%a> <%a> <%a> <%a>",
                  i, replace->magic,
                  replace->new_file_virtual_id,
                  old_cnt,
                  old_cnt > 0 ? replace->old_file_name[0] : "",
                  old_cnt > 1 ? replace->old_file_name[1] : "",
                  old_cnt > 2 ? replace->old_file_name[2] : "",
                  old_cnt > 3 ? replace->old_file_name[3] : ""
                  );
            g_img_replace_list = pGrubParam->img_replace;
        }
    }


    pPos = StrStr(pCmdLine, L"mem:");
    chain = (ventoy_chain_head *)StrHexToUintn(pPos + 4);

    pPos = StrStr(pPos, L"size:");
    size = StrDecimalToUintn(pPos + 5);

    debug("memory addr:%p size:%lu", chain, size);

    if (StrStr(pCmdLine, L"sector512"))
    {
        gSector512Mode = TRUE;
    }

    if (StrStr(pCmdLine, L"memdisk"))
    {
        g_iso_data_buf = (UINT8 *)chain + sizeof(ventoy_chain_head);
        g_iso_buf_size = size - sizeof(ventoy_chain_head);
        debug("memdisk mode iso_buf_size:%u", g_iso_buf_size);

        g_chain = chain;
        g_os_param_reserved = (UINT8 *)(g_chain->os_param.vtoy_reserved);
        gMemdiskMode = TRUE;
    }
    else
    {
        debug("This is normal mode");
        g_chain = AllocatePool(size);
        CopyMem(g_chain, chain, size);

        g_chunk = (ventoy_img_chunk *)((char *)g_chain + g_chain->img_chunk_offset);
        g_img_chunk_num = g_chain->img_chunk_num;
        g_override_chunk = (ventoy_override_chunk *)((char *)g_chain + g_chain->override_chunk_offset);
        g_override_chunk_num = g_chain->override_chunk_num;
        g_virt_chunk = (ventoy_virt_chunk *)((char *)g_chain + g_chain->virt_chunk_offset);
        g_virt_chunk_num = g_chain->virt_chunk_num;

        g_os_param_reserved = (UINT8 *)(g_chain->os_param.vtoy_reserved);

        /* Workaround for Windows & ISO9660 */
        if (g_os_param_reserved[2] == ventoy_chain_windows && g_os_param_reserved[3] == 0)
        {
            g_fixup_iso9660_secover_enable = TRUE;
        }

        if (g_os_param_reserved[2] == ventoy_chain_windows && g_os_param_reserved[4] != 1)
        {
            g_hook_keyboard = TRUE;
        }

        if (g_os_param_reserved[5] == 1 && g_os_param_reserved[2] == ventoy_chain_linux)
        {
            ventoy_disable_secure_boot(ImageHandle);
        }

        debug("internal param: secover:%u keyboard:%u", g_fixup_iso9660_secover_enable, g_hook_keyboard);

        for (i = 0; i < sizeof(ventoy_os_param); i++)
        {
            chksum += *((UINT8 *)(&(g_chain->os_param)) + i);
        }

        if (gDebugPrint)
        {
            debug("os param checksum: 0x%x %a", g_chain->os_param.chksum, chksum ? "FAILED" : "SUCCESS");
        }

        ventoy_update_image_location(&(g_chain->os_param));

        if (gDebugPrint)
        {
            ventoy_dump_chain(g_chain);
        }
    }

    g_fix_windows_1st_cdrom_issue = FALSE;
    if (ventoy_chain_windows == g_os_param_reserved[2] ||
        ventoy_chain_wim == g_os_param_reserved[2])
    {
        if (ventoy_is_cdrom_dp_exist())
        {
            debug("fixup the 1st cdrom influences when boot windows ...");
            g_fix_windows_1st_cdrom_issue = TRUE;
        }
    }

    ventoy_debug_pause();

    FreePool(pCmdLine);
    return EFI_SUCCESS;
}

EFI_STATUS EFIAPI ventoy_clean_env(VOID)
{
    FreePool(g_sector_flag);
    g_sector_flag_num = 0;

    if (gLoadIsoEfi && gBlockData.IsoDriverImage)
    {
        gBS->UnloadImage(gBlockData.IsoDriverImage);
    }

    gBS->DisconnectController(gBlockData.Handle, NULL, NULL);

    gBS->UninstallMultipleProtocolInterfaces(gBlockData.Handle,
            &gEfiBlockIoProtocolGuid, &gBlockData.BlockIo,
            &gEfiDevicePathProtocolGuid, gBlockData.Path,
            NULL);

    ventoy_delete_variable();

    if (g_vtoy_img_location_buf)
    {
        FreePool(g_vtoy_img_location_buf);
    }

    if (!gMemdiskMode)
    {
        FreePool(g_chain);
    }

    return EFI_SUCCESS;
}

STATIC EFI_STATUS ventoy_hook_start(VOID)
{
    /* don't add debug print in this function */

    if (g_fix_windows_1st_cdrom_issue)
    {
        ventoy_hook_1st_cdrom_start();
    }

    /* let this the last */
    if (g_hook_keyboard)
    {
        ventoy_hook_keyboard_start();
    }

    return EFI_SUCCESS;
}

STATIC EFI_STATUS ventoy_hook_stop(VOID)
{
    /* don't add debug print in this function */

    if (g_fix_windows_1st_cdrom_issue)
    {
        ventoy_hook_1st_cdrom_stop();
    }

    /* let this the last */
    if (g_hook_keyboard)
    {
        ventoy_hook_keyboard_stop();
    }

    return EFI_SUCCESS;
}

EFI_STATUS EFIAPI ventoy_boot(IN EFI_HANDLE ImageHandle)
{
    UINTN t = 0;
    UINTN i = 0;
    UINTN j = 0;
    UINTN Find = 0;
    UINTN Count = 0;
    EFI_HANDLE Image = NULL;
    EFI_HANDLE *Handles = NULL;
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_SIMPLE_FILE_SYSTEM_PROTOCOL *pFile = NULL;
    EFI_DEVICE_PATH_PROTOCOL *pDevPath = NULL;
    CHAR16 LogMarker[512];

    ventoy_write_boot_log(ImageHandle, L"do_efi_bat_dau", EFI_SUCCESS);

    for (t = 0; t < 3; t++)
    {
        Count = 0;
        Handles = NULL;

        Status = gBS->LocateHandleBuffer(ByProtocol, &gEfiSimpleFileSystemProtocolGuid,
                                     NULL, &Count, &Handles);
        if (EFI_ERROR(Status))
        {
            ventoy_write_boot_log(ImageHandle, L"tim_handle_filesystem_that_bai", Status);
            return Status;
        }

        UnicodeSPrint(LogMarker, sizeof(LogMarker), L"luot_do_efi attempt=%u so_handle=%u",
                      t + 1, Count);
        ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);

        debug("ventoy_boot fs count:%u", Count);

        for (i = 0; i < Count; i++)
        {
            Status = gBS->HandleProtocol(Handles[i], &gEfiSimpleFileSystemProtocolGuid, (VOID **)&pFile);
            if (EFI_ERROR(Status))
            {
                ventoy_write_boot_log(ImageHandle, L"mo_giao_thuc_filesystem_that_bai", Status);
                continue;
            }

            debug("FS:%u Protocol:%p  OpenVolume:%p", i, pFile, pFile->OpenVolume);

            Status = gBS->OpenProtocol(Handles[i], &gEfiDevicePathProtocolGuid,
                                       (VOID **)&pDevPath,
                                       ImageHandle,
                                       Handles[i],
                                       EFI_OPEN_PROTOCOL_GET_PROTOCOL);
            if (EFI_ERROR(Status))
            {
                debug("Failed to open device path protocol %r", Status);
                ventoy_write_boot_log(ImageHandle, L"mo_duong_dan_thiet_bi_that_bai", Status);
                continue;
            }

            debug("Handle:%p FS DP: <%s>", Handles[i], ConvertDevicePathToText(pDevPath, FALSE, FALSE));
            if (CompareMem(gBlockData.Path, pDevPath, gBlockData.DevicePathCompareLen))
            {
                debug("Not ventoy disk file system");
                continue;
            }

            ventoy_write_boot_log(ImageHandle, L"da_nhan_dien_filesystem_iso", EFI_SUCCESS);

            for (j = gBootFileStartIndex; j < ARRAY_SIZE(gEfiBootFileName); j++)
            {
                Status = ventoy_load_image(ImageHandle, pDevPath, gEfiBootFileName[j],
                                           StrSize(gEfiBootFileName[j]), &Image);
                UnicodeSPrint(LogMarker, sizeof(LogMarker), L"thu_tap_tin_efi tep=%s",
                              gEfiBootFileName[j]);
                ventoy_write_boot_log(ImageHandle, LogMarker, Status);
                if (EFI_SUCCESS == Status)
                {
                    break;
                }
                debug("Failed to load image %r <%s>", Status, gEfiBootFileName[j]);
            }

            if (j >= ARRAY_SIZE(gEfiBootFileName))
            {
                continue;
            }

            {
                UINT64 Bytes, Hits, Misses;
                ventoy_read_cache_summary(&Bytes, &Hits, &Misses);
                UnicodeSPrint(LogMarker, sizeof(LogMarker), L"normal_io_truoc_ban_giao small_read_bytes=%lu cache_hits=%lu cache_misses=%lu", Bytes, Hits, Misses);
                ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
            }
            Find++;
            debug("Find boot file, now try to boot .....");
            UnicodeSPrint(LogMarker, sizeof(LogMarker), L"ban_giao_efi_bat_dau tep=%s",
                          gEfiBootFileName[j]);
            ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
            ventoy_debug_pause();

            if (gDebugPrint)
            {
                gST->ConIn->Reset(gST->ConIn, FALSE);
            }

            if ((g_file_replace_list && g_file_replace_list->magic == GRUB_FILE_REPLACE_MAGIC) || g_img_replace_list)
            {
                ventoy_wrapper_push_openvolume(pFile->OpenVolume);
                pFile->OpenVolume = ventoy_wrapper_open_volume;
            }

            ventoy_hook_start();
            /* can't add debug print here */
            //ventoy_wrapper_system();
            Status = gBS->StartImage(Image, NULL, NULL);
            ventoy_hook_stop();

            ventoy_write_boot_log(ImageHandle, L"efi_tra_quyen_dieu_khien", Status);

            if (EFI_ERROR(Status))
            {
                debug("Failed to start image %r", Status);
                sleep(3);
                gBS->UnloadImage(Image);
                break;
            }
        }

        FreePool(Handles);

        if (Find == 0)
        {
            if (gDotEfiBoot)
            {
                break;
            }

            debug("Fs not found, now wait and retry...");
            sleep(1);
        }
    }

    if (Find == 0)
    {
        ventoy_write_boot_log(ImageHandle, L"khong_tim_thay_tap_tin_efi", EFI_NOT_FOUND);
        return EFI_NOT_FOUND;
    }

    return Status;
}

/* Literal phase output avoids UefiLib Print() pool allocation during startup. */
STATIC VOID ventoy_phase(CONST CHAR16 *Text)
{
    if (gDebugPrint && gST != NULL && gST->ConOut != NULL && gST->ConOut->OutputString != NULL)
        gST->ConOut->OutputString(gST->ConOut, (CHAR16 *)Text);
}

/* Debug mode must be known before the first phase marker, which runs before
   ventoy_parse_cmdline(). Scan the raw load options without allocating. */
STATIC VOID ventoy_detect_debug_early(IN EFI_HANDLE ImageHandle)
{
    EFI_LOADED_IMAGE_PROTOCOL *Image = NULL;
    CONST CHAR16 *Options;
    CONST CHAR16 Key[] = L"debug";
    UINTN Count, Index, Pos;

    if (gBS == NULL ||
        EFI_ERROR(gBS->HandleProtocol(ImageHandle, &gEfiLoadedImageProtocolGuid, (VOID **)&Image)) ||
        Image == NULL || Image->LoadOptions == NULL)
        return;
    Options = (CONST CHAR16 *)Image->LoadOptions;
    Count = Image->LoadOptionsSize / sizeof(CHAR16);
    for (Index = 0; Index + 5 <= Count; Index++)
    {
        for (Pos = 0; Pos < 5 && Options[Index + Pos] == Key[Pos]; Pos++)
            ;
        if (Pos == 5)
        {
            gDebugPrint = TRUE;
            return;
        }
    }
}

EFI_STATUS EFIAPI VentoyEfiMain
(
    IN EFI_HANDLE         ImageHandle,
    IN EFI_SYSTEM_TABLE  *SystemTable
)
{
    EFI_STATUS Status = EFI_SUCCESS;
    EFI_SIMPLE_TEXT_INPUT_EX_PROTOCOL *Protocol;
    CHAR16 LogMarker[768];
    CHAR16 IsoPath[400];
    CONST CHAR16 *ChainTypeText = L"unknown";
    CONST CHAR16 *EfiArchitecture = L"unknown";
    UINT8 SecureBootValue = 0xFF;
    UINTN SecureBootSize = sizeof(SecureBootValue);

#if defined (MDE_CPU_X64)
    EfiArchitecture = L"x86_64";
#elif defined (MDE_CPU_IA32)
    EfiArchitecture = L"x86";
#elif defined (MDE_CPU_AARCH64)
    EfiArchitecture = L"AArch64";
#elif defined (MDE_CPU_ARM)
    EfiArchitecture = L"ARM";
#endif

    /* Visible markers precede filesystem logging: a failed logger must not
       hide whether firmware actually entered this application. */
    ventoy_detect_debug_early(ImageHandle);
    if (!gDebugPrint && gST->ConOut != NULL)
    {
        /* Apple firmware prints its APFS driver log while loading this image.
           Clear it so a normal boot does not show firmware text. */
        gST->ConOut->ClearScreen(gST->ConOut);
    }
    ventoy_phase(L"BP-EFI E01 application entry\r\n");
    ventoy_phase(L"BP-EFI E02 initial boot log begin\r\n");
    ventoy_write_boot_log(ImageHandle, L"bat_dau_phien_log format=2 boophan_version=" BOOPHAN_RELEASE_VERSION L" normal_core=2", EFI_SUCCESS);
    ventoy_write_boot_log(ImageHandle, L"ung_dung_efi_bat_dau", EFI_SUCCESS);
    UnicodeSPrint(LogMarker, sizeof(LogMarker), L"hang_firmware=%s phien_ban=0x%08x uefi_revision=0x%08x efi_arch=%s",
                  gST->FirmwareVendor != NULL ? gST->FirmwareVendor : L"unknown",
                  gST->FirmwareRevision, gST->Hdr.Revision, EfiArchitecture);
    ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
    ventoy_log_platform_information(ImageHandle);

    ventoy_phase(L"BP-EFI E03 initial boot log done\r\n");
    Status = gRT->GetVariable(L"SecureBoot", &gEfiGlobalVariableGuid, NULL,
                              &SecureBootSize, &SecureBootValue);
    UnicodeSPrint(LogMarker, sizeof(LogMarker), L"trang_thai_secure_boot=%u", SecureBootValue);
    ventoy_write_boot_log(ImageHandle, LogMarker, Status);

    /* Limit read-ahead to the firmware family confirmed in the iMac report. */
    ventoy_read_cache_policy(gST->Hdr.Revision < 0x00020000 &&
        gST->FirmwareVendor != NULL && StrStr(gST->FirmwareVendor, L"Apple") != NULL);
    UnicodeSPrint(LogMarker, sizeof(LogMarker), L"normal_io native_block_mapping=1 max_read_kib=128 apple_efi1_readahead_kib=%u no_wimboot_fallback=1",
        gST->Hdr.Revision < 0x00020000 && gST->FirmwareVendor != NULL && StrStr(gST->FirmwareVendor, L"Apple") != NULL ? 64 : 0);
    ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
    g_sector_flag_num = 512; /* initial value */

    g_sector_flag = AllocatePool(g_sector_flag_num * sizeof(ventoy_sector_flag));
    if (NULL == g_sector_flag)
    {
        ventoy_write_boot_log(ImageHandle, L"cap_phat_bo_nho_sector_flag", EFI_OUT_OF_RESOURCES);
        return EFI_OUT_OF_RESOURCES;
    }

    Status = gBS->HandleProtocol(gST->ConsoleInHandle, &gEfiSimpleTextInputExProtocolGuid, (VOID **)&Protocol);
    if (EFI_SUCCESS == Status)
    {
        g_con_simple_input_ex = Protocol;
    }

    ventoy_phase(L"BP-EFI E04 keyboard drain begin\r\n");
    ventoy_clear_input();
    ventoy_phase(L"BP-EFI E05 keyboard drain done\r\n");

    ventoy_write_boot_log(ImageHandle, L"phan_tich_tham_so_chain_bat_dau", EFI_SUCCESS);
    ventoy_phase(L"BP-EFI E06 parse ISO chain begin\r\n");
    Status = ventoy_parse_cmdline(ImageHandle);
    bp_trace(L"BP-EFI E07 parse ISO chain returned: %r\r\n", Status);
    ventoy_write_boot_log(ImageHandle, L"phan_tich_tham_so_chain_ket_thuc", Status);
    if (EFI_ERROR(Status))
    {
        ventoy_write_boot_log(ImageHandle, L"ung_dung_efi_ket_thuc", Status);
        return Status;
    }

    if (g_chain != NULL && g_os_param_reserved != NULL)
    {
        ventoy_utf8_to_unicode(g_chain->os_param.vtoy_img_path,
                               sizeof(g_chain->os_param.vtoy_img_path),
                               IsoPath, sizeof(IsoPath) / sizeof(IsoPath[0]));

        if (g_os_param_reserved[2] == ventoy_chain_linux)
        {
            ChainTypeText = L"Linux";
        }
        else if (g_os_param_reserved[2] == ventoy_chain_windows)
        {
            ChainTypeText = L"Windows";
        }
        else if (g_os_param_reserved[2] == ventoy_chain_wim)
        {
            ChainTypeText = L"WIM";
        }

        UnicodeSPrint(LogMarker, sizeof(LogMarker),
                      L"iso_duoc_chon tep=%s kich_thuoc_cao=%u kich_thuoc_thap=%u loai_chain=%s ma_chain=%u phan_vung=%u ma_he_thong_tap_tin=%u",
                      IsoPath,
                      (UINT32)(g_chain->os_param.vtoy_img_size >> 32),
                      (UINT32)g_chain->os_param.vtoy_img_size,
                      ChainTypeText,
                      g_os_param_reserved[2],
                      g_chain->os_param.vtoy_disk_part_id,
                      g_chain->os_param.vtoy_disk_part_type);
        ventoy_write_boot_log(ImageHandle, LogMarker, EFI_SUCCESS);
    }

    if (g_os_param_reserved[11])
    {
        ventoy_lock_res(g_os_param_reserved[11]);
    }

    ventoy_disable_ex_filesystem();

    if (gMemdiskMode)
    {
        ventoy_write_boot_log(ImageHandle, L"che_do_memdisk", EFI_SUCCESS);
        g_ramdisk_param.PhyAddr = (UINT64)(UINTN)g_iso_data_buf;
        g_ramdisk_param.DiskSize = (UINT64)g_iso_buf_size;

        ventoy_save_ramdisk_param();

        if (gLoadIsoEfi)
        {
            ventoy_find_iso_disk(ImageHandle);
            ventoy_find_iso_disk_fs(ImageHandle);
            ventoy_load_isoefi_driver(ImageHandle);
        }

        ventoy_install_blockio(ImageHandle, g_iso_buf_size);
        ventoy_write_boot_log(ImageHandle, L"memdisk_cai_dat_block_io", EFI_SUCCESS);
        ventoy_debug_pause();

        Status = ventoy_boot(ImageHandle);

        ventoy_delete_ramdisk_param();

        if (gLoadIsoEfi && gBlockData.IsoDriverImage)
        {
            gBS->UnloadImage(gBlockData.IsoDriverImage);
        }

        gBS->DisconnectController(gBlockData.Handle, NULL, NULL);
        gBS->UninstallMultipleProtocolInterfaces(gBlockData.Handle,
                &gEfiBlockIoProtocolGuid, &gBlockData.BlockIo,
                &gEfiDevicePathProtocolGuid, gBlockData.Path,
                NULL);
    }
    else
    {
        ventoy_write_boot_log(ImageHandle, L"che_do_image_chain", EFI_SUCCESS);
        ventoy_save_variable();
        ventoy_write_boot_log(ImageHandle, L"tim_dia_iso_bat_dau", EFI_SUCCESS);
        ventoy_phase(L"BP-EFI E08 find physical USB begin\r\n");
        Status = ventoy_find_iso_disk(ImageHandle);
        bp_trace(L"BP-EFI E09 find physical USB returned: %r\r\n", Status);
        ventoy_write_boot_log(ImageHandle, L"tim_dia_iso_ket_thuc", Status);
        if (!EFI_ERROR(Status))
        {
            if (gLoadIsoEfi)
            {
                ventoy_find_iso_disk_fs(ImageHandle);
                ventoy_load_isoefi_driver(ImageHandle);
            }

            ventoy_debug_pause();

            ventoy_phase(L"BP-EFI E10 connect ISO BlockIO begin\r\n");
            Status = ventoy_install_blockio(ImageHandle, g_chain->virt_img_size_in_bytes);
            bp_trace(L"BP-EFI E11 connect ISO BlockIO returned: %r\r\n", Status);
            ventoy_write_boot_log(ImageHandle, L"iso_cai_dat_block_io", Status);

            ventoy_debug_pause();

            if (!EFI_ERROR(Status))
            {
                ventoy_phase(L"BP-EFI E12 launch ISO EFI begin\r\n");
                Status = ventoy_boot(ImageHandle);
                bp_trace(L"BP-EFI E13 ISO EFI returned: %r\r\n", Status);
            }
        }

        ventoy_clean_env();
    }

    if (FALSE == gDotEfiBoot && FALSE == gBootFallBack)
    {
        if (EFI_NOT_FOUND == Status)
        {
            gST->ConOut->OutputString(gST->ConOut, L"No bootfile found for UEFI!\r\n");
            gST->ConOut->OutputString(gST->ConOut, L"Maybe the image does not support " VENTOY_UEFI_DESC  L"!\r\n");
            sleep(30);
        }
    }

    ventoy_write_boot_log(ImageHandle, L"ung_dung_efi_ket_thuc", Status);
    bp_trace(L"BP-EFI E99 application return: %r\r\n", Status);
    if (EFI_ERROR(Status) && !gDebugPrint && !(gDotEfiBoot && EFI_NOT_FOUND == Status))
    {
        /* Users still see why the ISO did not start; press Ctrl+D for full traces. */
        Print(L"booPhan: ISO boot failed (%r). Ctrl+D in the menu enables debug details.\r\n", Status);
    }
    ventoy_clear_input();
    /* Keep the final diagnostic visible when returning to GRUB. */

    if (gDotEfiBoot && (EFI_NOT_FOUND == Status))
    {
        grub_env_set("vtoy_dotefi_retry", "YES");
    }

    ventoy_enable_ex_filesystem();

    if (g_os_param_reserved[11])
    {
        ventoy_unlock_res();
    }

    ventoy_read_cache_free();
    return Status;
}

