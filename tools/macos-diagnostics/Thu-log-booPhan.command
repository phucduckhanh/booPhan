#!/bin/bash
# Read-only collector; never format, repair, bless, or change NVRAM.
set -u
set -o pipefail
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
task_temp=$(mktemp -d /tmp/boophan-report.XXXXXX) || exit 1
trap 'rm -rf "$task_temp"' EXIT
pb=/usr/libexec/PlistBuddy
get_key() {
    local task_key_value
    [ -s "$1" ] || return 0
    /usr/bin/plutil -lint -s "$1" >/dev/null 2>&1 || return 0
    # Read typed scalar values without depending only on PlistBuddy output.
    if task_key_value=$(/usr/bin/plutil -extract "${2//:/.}" raw -o - "$1" 2>/dev/null); then
        printf '%s\n' "$task_key_value"
    elif task_key_value=$("$pb" -c "Print :$2" "$1" 2>/dev/null); then
        printf '%s\n' "$task_key_value"
    fi
    return 0
}
text_key() {
    /usr/bin/awk -v key="$2" '
        {colon=index($0, ":"); if (!colon) next;
         name=substr($0,1,colon-1); gsub(/^[ \t]+|[ \t]+$/, "", name);
         if (name==key) {value=substr($0,colon+1); gsub(/^[ \t]+|[ \t\r]+$/, "", value); print value; exit}}
    ' "$1"
}
echo "booPhan - thu log USB chi doc"
echo "Khong xoa USB, khong sua GPT/FAT, khong doi NVRAM/SIP."
printf "Nhan may (A hoac B, Enter neu bo qua): "
IFS= read -r task_label || task_label=Mac
task_label=$(printf '%s' "$task_label" | tr -cd 'A-Za-z0-9_-')
[ -n "$task_label" ] || task_label=Mac
task_stamp=$(date '+%Y%m%d-%H%M%S')
task_report="$task_here/Reports/${task_label}-${task_stamp}"
mkdir -p "$task_report" || exit 1
{
    echo "collector.version=2"
    echo "machine.label=$task_label"
    echo "collector.build=booPhan-1.0.0-readonly-v2"
    date '+collected.local=%Y-%m-%dT%H:%M:%S%z'
    /usr/bin/sw_vers
    /usr/bin/uname -m
    if [ -f /Library/Filesystems/tuxera_ntfs.fs/Contents/Info.plist ]; then
        printf "tuxera.version="
        /usr/libexec/PlistBuddy -c "Print :CFBundleVersion" /Library/Filesystems/tuxera_ntfs.fs/Contents/Info.plist 2>/dev/null || true
    fi
    /usr/sbin/system_profiler SPHardwareDataType -detailLevel mini 2>&1 |
        /usr/bin/awk '/Model Name:|Model Identifier:|Processor Name:|Processor Speed:|Number of Processors:|Total Number of Cores:|Memory:|Boot ROM Version:|System Firmware Version:|OS Loader Version:|SMC Version/ {print}'
} > "$task_report/hardware.txt"
{
    [ ! -f "$task_here/BUILD-INFO.txt" ] || /usr/bin/head -n 16 "$task_here/BUILD-INFO.txt"
    /usr/bin/shasum -a 256 "$task_here/booPhan-audit" | /usr/bin/awk '{print "audit.sha256=" $1}'
} > "$task_report/collector-build.txt"
/usr/sbin/ioreg -p IOUSB -w0 > "$task_report/usb-topology.txt" 2>&1 || true
# Combine filtered and full inventories, then validate each candidate independently.
# Some macOS/USB-driver states omit a connected device from the filtered list.
echo "selection.source=diskutil_external_physical_and_all_plist_and_text" > "$task_report/device-enumeration.txt"
task_count=0
task_admin=0
task_round=0
while [ "$task_round" -lt 2 ]; do
    task_round=$((task_round+1))
    /usr/sbin/diskutil list -plist external physical > "$task_temp/disks.plist" 2>> "$task_report/diskutil-errors.txt" || true
    /usr/sbin/diskutil list external physical > "$task_temp/disks.txt" 2>> "$task_report/diskutil-errors.txt" || true
    /usr/sbin/diskutil list -plist > "$task_temp/all-disks.plist" 2>> "$task_report/diskutil-errors.txt" || true
    /usr/sbin/diskutil list > "$task_temp/all-disks.txt" 2>> "$task_report/diskutil-errors.txt" || true
    : > "$task_temp/candidates.txt"
    for task_list in "$task_temp/disks.plist" "$task_temp/all-disks.plist"; do
        task_i=0
        while [ "$task_i" -lt 1024 ]; do
            task_disk=$(get_key "$task_list" "AllDisksAndPartitions:$task_i:DeviceIdentifier")
            [ -n "$task_disk" ] || break
            task_i=$((task_i+1))
            printf '%s\n' "$task_disk" >> "$task_temp/candidates.txt"
        done
    done
    /usr/bin/awk '/^\/dev\/disk[0-9]+[ \t]/ {name=$1; sub(/^\/dev\//,"",name); print name}' "$task_temp/disks.txt" "$task_temp/all-disks.txt" >> "$task_temp/candidates.txt"
    /usr/bin/awk '/^disk[0-9]+$/' "$task_temp/candidates.txt" | /usr/bin/sort -u > "$task_temp/selected.txt"
    {
        echo "enumeration.round=$task_round"
        if /usr/bin/plutil -lint -s "$task_temp/disks.plist" >/dev/null 2>&1; then echo "list.plist.valid=YES"; else echo "list.plist.valid=NO"; fi
    } >> "$task_report/device-enumeration.txt"
while IFS= read -r task_disk; do
    task_info="$task_temp/$task_disk.plist"
    task_text="$task_temp/$task_disk.txt"
    /usr/sbin/diskutil info -plist "$task_disk" > "$task_info" 2>> "$task_report/diskutil-errors.txt" || true
    /usr/sbin/diskutil info "$task_disk" > "$task_text" 2>> "$task_report/diskutil-errors.txt" || true
    task_identity=$(get_key "$task_info" DeviceIdentifier)
    [ -n "$task_identity" ] || task_identity=$(text_key "$task_text" 'Device Identifier')
    if [ "$task_identity" != "$task_disk" ]; then
        printf 'skipped=%s reason=DEVICE_IDENTITY_NOT_CONFIRMED\n' "$task_disk" >> "$task_report/device-enumeration.txt"
        continue
    fi
    task_whole=$(get_key "$task_info" Whole)
    task_internal=$(get_key "$task_info" Internal)
    task_bus=$(get_key "$task_info" BusProtocol)
    task_kind=$(get_key "$task_info" VirtualOrPhysical)
    if [ -z "$task_whole" ]; then
        case "$(text_key "$task_text" Whole)" in Yes) task_whole=true;; No) task_whole=false;; esac
    fi
    if [ -z "$task_internal" ]; then
        case "$(text_key "$task_text" 'Device Location')" in External) task_internal=false;; Internal) task_internal=true;; esac
    fi
    [ -n "$task_bus" ] || task_bus=$(text_key "$task_text" Protocol)
    {
        printf 'candidate=%s whole=%s internal=%s bus=%s kind=%s\n' "$task_disk" "$task_whole" "$task_internal" "$task_bus" "$task_kind"
        /usr/bin/awk '/^[ \t]*(Device Identifier|Whole|Protocol|Device Location|Virtual):/ {print}' "$task_text"
    } >> "$task_report/device-enumeration.txt"
    task_reason=
    if [ "$task_whole" != true ]; then task_reason=NOT_CONFIRMED_WHOLE_DISK
    elif [ "$task_internal" != false ]; then task_reason=NOT_CONFIRMED_EXTERNAL
    elif [ "$task_bus" != USB ]; then task_reason=NOT_CONFIRMED_USB
    elif [ "$task_kind" = Virtual ]; then task_reason=VIRTUAL_DEVICE
    fi
    if [ -n "$task_reason" ]; then
        printf 'skipped=%s reason=%s\n' "$task_disk" "$task_reason" >> "$task_report/device-enumeration.txt"
        continue
    fi
    printf 'accepted=%s\n' "$task_disk" >> "$task_report/device-enumeration.txt"
    task_count=$((task_count+1))
    echo "Dang doc USB $task_disk: $(get_key "$task_info" MediaName)"
    {
        for task_key in DeviceIdentifier MediaName BusProtocol TotalSize DeviceBlockSize Whole Internal VirtualOrPhysical Removable RemovableMedia ReadOnlyMedia; do
            printf '%s=%s\n' "$task_key" "$(get_key "$task_info" "$task_key")"
        done
    } > "$task_report/$task_disk-device.txt"
    if [ "$task_admin" = 0 ]; then
        echo "Can mat khau quan tri mot lan de DOC truc tiep GPT/EFI. Khong co thao tac ghi o."
        if /usr/bin/sudo -v; then task_admin=1; else task_admin=2; fi
    fi
    if [ "$task_admin" = 1 ]; then
        if ! /usr/bin/sudo "$task_here/booPhan-audit" "/dev/$task_disk" > "$task_report/$task_disk-audit.txt" 2>&1; then
            echo "finding=RAW_AUDIT_INCOMPLETE" >> "$task_report/$task_disk-audit.txt"
        fi
    else
        echo "finding=RAW_AUDIT_NOT_AUTHORIZED" > "$task_report/$task_disk-audit.txt"
    fi
    /usr/sbin/diskutil list -plist "$task_disk" > "$task_temp/parts.plist" 2>> "$task_report/diskutil-errors.txt" || true
    task_p=0
    while :; do
        task_part=$(get_key "$task_temp/parts.plist" "AllDisksAndPartitions:0:Partitions:$task_p:DeviceIdentifier")
        [ -n "$task_part" ] || break
        task_p=$((task_p+1))
        case "$task_part" in "$task_disk"s[0-9]*) ;; *) continue;; esac
        case "${task_part#"$task_disk"s}" in ''|*[!0-9]*) continue;; esac
        /usr/sbin/diskutil info -plist "$task_part" > "$task_temp/part.plist" 2>/dev/null || continue
        task_mount=$(get_key "$task_temp/part.plist" MountPoint)
        {
            echo "partition=$task_part"
            for task_key in Content FilesystemName FilesystemType VolumeName Mounted MountPoint; do
                printf '%s=%s\n' "$task_key" "$(get_key "$task_temp/part.plist" "$task_key")"
            done
            if [ -n "$task_mount" ] && [ -d "$task_mount" ]; then
                /usr/bin/stat -f 'root.flags=%Sf' "$task_mount"
                echo "FinderInfo.hex:"
                /usr/bin/xattr -px com.apple.FinderInfo "$task_mount" 2>&1 || true
                if [ -f "$task_mount/EFI/BOOT/refind.log" ]; then
                    /usr/bin/head -c 2097152 "$task_mount/EFI/BOOT/refind.log" > "$task_report/$task_part-refind.log"
                fi
                for task_name in booPhan.ico booPhan.png .VolumeIcon.icns autorun.inf ._. ._; do
                    if [ -f "$task_mount/$task_name" ]; then
                        printf 'asset=%s ' "$task_name"
                        /usr/bin/stat -f 'flags=%Sf bytes=%z' "$task_mount/$task_name"
                        task_asset_bytes=$(/usr/bin/stat -f '%z' "$task_mount/$task_name" 2>/dev/null)
                        case "$task_asset_bytes" in ''|*[!0-9]*) ;; *)
                            if [ "$task_asset_bytes" -le 2097152 ]; then
                                /usr/bin/shasum -a 256 "$task_mount/$task_name" | /usr/bin/awk -v asset="$task_name" '{print "asset.sha256=" asset " " $1}'
                            fi;;
                        esac
                    fi
                done
            fi
        } > "$task_report/$task_part-volume.txt"
    done
done < "$task_temp/selected.txt"
    [ "$task_count" -eq 0 ] || break
    [ "$task_round" -ge 2 ] || /bin/sleep 2
done
if [ "$task_count" -eq 0 ] && /usr/bin/grep -q 'IOUSBHostDevice' "$task_report/usb-topology.txt"; then
    echo "finding=USB_VISIBLE_NO_VERIFIED_BLOCK_DISK" >> "$task_report/device-enumeration.txt"
fi
{
    echo "BAO CAO booPhan - may $task_label"
    echo "So USB vat ly ben ngoai da doc: $task_count"
    echo "Khong thay doi USB, bang phan vung, NVRAM, SIP hay o trong."
    echo "Cac muc can xem:"
    /usr/bin/grep -h '^finding=' "$task_report"/*audit.txt 2>/dev/null || true
    [ "$task_count" != 0 ] || echo "CHUA DOC DUOC USB: xem device-enumeration.txt va diskutil-errors.txt de biet ly do. Khong ket luan USB chua cam."
    if [ "$task_count" -eq 0 ]; then
        echo "Da thu lai va doi chieu ca danh sach day du. Neu may ao Windows dang giu USB, chuyen USB ve macOS roi chay lai."
        /usr/bin/grep '^finding=' "$task_report/device-enumeration.txt" || true
    fi
    echo "Khong co finding khong dong nghia firmware se hien USB trong Option."
    echo "Bao cao co the doc USB sau khi thu Normal tren iMac; khong bat buoc tao USB phu."
    echo "Serial may/Hardware UUID khong duoc thu thap; USB topology va ten volume van nam trong bao cao."
} > "$task_report/TONG-KET.txt"
/usr/bin/ditto -c -k --keepParent "$task_report" "$task_report.zip"
echo "Da luu: $task_report.zip"
echo "Gui ZIP nay de doi chieu may A/B. Cong cu khong tu gui du lieu len mang."
printf "Nhan Enter de dong: "
IFS= read -r task_done || true
