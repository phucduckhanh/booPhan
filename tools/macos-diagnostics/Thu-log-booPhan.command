#!/bin/bash
# Read-only collector; never format, repair, bless, or change NVRAM.
set -u
set -o pipefail
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
task_temp=$(mktemp -d /tmp/boophan-report.XXXXXX) || exit 1
trap 'rm -rf "$task_temp"' EXIT
pb=/usr/libexec/PlistBuddy
get_key() {
    [ -s "$1" ] || return 0
    /usr/bin/plutil -lint -s "$1" >/dev/null 2>&1 || return 0
    "$pb" -c "Print :$2" "$1" 2>/dev/null || true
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
    echo "collector.version=1"
    echo "machine.label=$task_label"
    echo "collector.build=normal-test1-readonly"
    date '+collected.local=%Y-%m-%dT%H:%M:%S%z'
    /usr/bin/sw_vers
    /usr/bin/uname -m
    /usr/sbin/system_profiler SPHardwareDataType -detailLevel mini 2>&1 |
        /usr/bin/awk '/Model Name:|Model Identifier:|Processor Name:|Processor Speed:|Number of Processors:|Total Number of Cores:|Memory:|Boot ROM Version:|System Firmware Version:|OS Loader Version:|SMC Version/ {print}'
} > "$task_report/hardware.txt"
/usr/sbin/ioreg -p IOUSB -w0 > "$task_report/usb-topology.txt" 2>&1 || true
if ! /usr/sbin/diskutil list -plist > "$task_temp/disks.plist" 2> "$task_report/diskutil-errors.txt"; then
    echo "Khong doc duoc danh sach o. Da luu thong tin may va loi diskutil."
fi
task_count=0
task_admin=0
task_i=0
while :; do
    task_disk=$(get_key "$task_temp/disks.plist" "AllDisksAndPartitions:$task_i:DeviceIdentifier")
    [ -n "$task_disk" ] || break
    task_i=$((task_i+1))
    case "$task_disk" in disk[0-9]*) ;; *) continue;; esac
    case "${task_disk#disk}" in ''|*[!0-9]*) continue;; esac
    task_info="$task_temp/$task_disk.plist"
    /usr/sbin/diskutil info -plist "$task_disk" > "$task_info" 2>/dev/null || continue
    [ "$(get_key "$task_info" Whole)" = true ] || continue
    [ "$(get_key "$task_info" Internal)" = false ] || continue
    [ "$(get_key "$task_info" BusProtocol)" = USB ] || continue
    [ "$(get_key "$task_info" VirtualOrPhysical)" != Virtual ] || continue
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
    task_p=0
    while :; do
        task_part=$(get_key "$task_temp/disks.plist" "AllDisksAndPartitions:$((task_i-1)):Partitions:$task_p:DeviceIdentifier")
        [ -n "$task_part" ] || break
        task_p=$((task_p+1))
        /usr/sbin/diskutil info -plist "$task_part" > "$task_temp/part.plist" 2>/dev/null || continue
        task_mount=$(get_key "$task_temp/part.plist" MountPoint)
        {
            echo "partition=$task_part"
            for task_key in Content FilesystemName FilesystemType VolumeName Mounted MountPoint; do
                printf '%s=%s\n' "$task_key" "$(get_key "$task_temp/part.plist" "$task_key")"
            done
            if [ -n "$task_mount" ] && [ -d "$task_mount" ]; then
                echo "FinderInfo.hex:"
                /usr/bin/xattr -px com.apple.FinderInfo "$task_mount" 2>&1 || true
                if [ -f "$task_mount/EFI/BOOT/refind.log" ]; then
                    /usr/bin/head -c 2097152 "$task_mount/EFI/BOOT/refind.log" > "$task_report/$task_part-refind.log"
                fi
                for task_name in booPhan.ico booPhan.png .VolumeIcon.icns autorun.inf ._. ._; do
                    if [ -f "$task_mount/$task_name" ]; then
                        printf 'asset=%s ' "$task_name"
                        /usr/bin/stat -f 'flags=%Sf bytes=%z' "$task_mount/$task_name"
                    fi
                done
            fi
        } > "$task_report/$task_part-volume.txt"
    done
done
{
    echo "BAO CAO booPhan - may $task_label"
    echo "So USB vat ly ben ngoai da doc: $task_count"
    echo "Khong thay doi USB, bang phan vung, NVRAM, SIP hay o trong."
    echo "Cac muc can xem:"
    /usr/bin/grep -h '^finding=' "$task_report"/*audit.txt 2>/dev/null || true
    [ "$task_count" != 0 ] || echo "Khong tim thay USB vat ly: cam USB va chay lai."
    echo "Khong co finding khong dong nghia firmware se hien USB trong Option."
    echo "Chay tren hai iMac voi CUNG USB; dat nhan A va B. Co the cam them USB boot khac da hien de doi chieu."
    echo "Serial may/Hardware UUID khong duoc thu thap; USB topology va ten volume van nam trong bao cao."
} > "$task_report/TONG-KET.txt"
/usr/bin/ditto -c -k --keepParent "$task_report" "$task_report.zip"
echo "Da luu: $task_report.zip"
echo "Gui ZIP nay de doi chieu may A/B. Cong cu khong tu gui du lieu len mang."
printf "Nhan Enter de dong: "
IFS= read -r task_done || true
