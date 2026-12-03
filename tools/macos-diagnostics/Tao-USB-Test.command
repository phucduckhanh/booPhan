#!/bin/bash
# Optional destructive experiment on a user-selected EXTERNAL USB only.
set -eu
set -o pipefail
task_here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
case "$task_here" in /Volumes/*) echo "Hay giai nen va chay bo cong cu tren o Mac (vi du Downloads), khong chay tu USB."; exit 1;; esac
task_temp=$(mktemp -d /tmp/boophan-probe.XXXXXX)
trap 'rm -rf "$task_temp"' EXIT
pb=/usr/libexec/PlistBuddy
get_key() { "$pb" -c "Print :$2" "$1" 2>/dev/null || true; }
/usr/sbin/diskutil list -plist > "$task_temp/disks.plist"
task_disks=(); task_sizes=(); task_names=()
task_i=0
while :; do
    task_disk=$(get_key "$task_temp/disks.plist" "AllDisksAndPartitions:$task_i:DeviceIdentifier")
    [ -n "$task_disk" ] || break
    task_i=$((task_i+1))
    case "$task_disk" in disk[0-9]*) ;; *) continue;; esac
    case "${task_disk#disk}" in ''|*[!0-9]*) continue;; esac
    /usr/sbin/diskutil info -plist "$task_disk" > "$task_temp/info.plist" || continue
    [ "$(get_key "$task_temp/info.plist" Whole)" = true ] || continue
    [ "$(get_key "$task_temp/info.plist" Internal)" = false ] || continue
    [ "$(get_key "$task_temp/info.plist" BusProtocol)" = USB ] || continue
    [ "$(get_key "$task_temp/info.plist" VirtualOrPhysical)" != Virtual ] || continue
    task_n=${#task_disks[@]}
    task_disks[$task_n]=$task_disk
    task_sizes[$task_n]=$(get_key "$task_temp/info.plist" TotalSize)
    task_names[$task_n]=$(get_key "$task_temp/info.plist" MediaName)
    printf '%s) /dev/%s  %s  %s bytes\n' "$((task_n+1))" "$task_disk" "${task_names[$task_n]}" "${task_sizes[$task_n]}"
done
[ "${#task_disks[@]}" -gt 0 ] || { echo "Khong co USB vat ly ben ngoai."; exit 1; }
echo "Chi dung USB PHU co the xoa. NEN rut USB booPhan goc va cac USB khac truoc."
printf "Chon so USB phu (Enter de huy): "
IFS= read -r task_choice
case "$task_choice" in ''|*[!0-9]*) exit 1;; esac
[ "$task_choice" -ge 1 ] && [ "$task_choice" -le "${#task_disks[@]}" ] || exit 1
task_n=$((task_choice-1)); task_disk=${task_disks[$task_n]}
echo "SE XOA TOAN BO /dev/$task_disk - ${task_names[$task_n]} - ${task_sizes[$task_n]} bytes."
echo "Tao GPT/FAT32 bang macOS theo dung dung luong USB, khong dung IMG 258 MiB."
printf "Nhap YES de xoa va tao USB Test (Enter de huy): "
IFS= read -r task_yes
case "$task_yes" in [Yy][Ee][Ss]) ;; *) echo "Da huy."; exit 1;; esac
# Revalidate identity immediately before erasing; never accept an internal disk.
/usr/sbin/diskutil info -plist "$task_disk" > "$task_temp/check.plist"
[ "$(get_key "$task_temp/check.plist" Whole)" = true ] &&
[ "$(get_key "$task_temp/check.plist" Internal)" = false ] &&
[ "$(get_key "$task_temp/check.plist" BusProtocol)" = USB ] &&
[ "$(get_key "$task_temp/check.plist" TotalSize)" = "${task_sizes[$task_n]}" ] &&
[ "$(get_key "$task_temp/check.plist" MediaName)" = "${task_names[$task_n]}" ] || { echo "USB da thay doi; dung lai."; exit 1; }
[ -f "$task_here/payload/BOOTX64.EFI" ] && [ -f "$task_here/payload/refind.conf" ] || exit 1
task_stamp=$(date '+%Y%m%d-%H%M%S')
mkdir -p "$task_here/Reports"
task_log="$task_here/Reports/tao-usb-$task_stamp.txt"
/usr/bin/sudo /usr/sbin/diskutil eraseDisk FAT32 BPTEST GPT "/dev/$task_disk" 2>&1 | /usr/bin/tee "$task_log"
/usr/bin/sudo /usr/sbin/diskutil mount "${task_disk}s1" >> "$task_log" 2>&1
/usr/sbin/diskutil info -plist "${task_disk}s1" > "$task_temp/esp.plist"
[ "$(get_key "$task_temp/esp.plist" ParentWholeDisk)" = "$task_disk" ] || exit 1
[ "$(get_key "$task_temp/esp.plist" Internal)" = false ] || exit 1
task_mount=$(get_key "$task_temp/esp.plist" MountPoint)
[ -n "$task_mount" ] && [ -d "$task_mount" ] || exit 1
/usr/bin/sudo /bin/mkdir -p "$task_mount/EFI/BOOT/vars"
/usr/bin/sudo /bin/cp "$task_here/payload/BOOTX64.EFI" "$task_mount/EFI/BOOT/BOOTX64.EFI"
/usr/bin/sudo /bin/cp "$task_here/payload/refind.conf" "$task_mount/EFI/BOOT/refind.conf"
/bin/sync
/usr/bin/sudo "$task_here/booPhan-audit" "/dev/$task_disk" >> "$task_log" 2>&1
/usr/bin/grep -q '^gpt.backup_at_device_end=YES$' "$task_log"
/usr/bin/grep -q '^gpt.backup_at_physical_end_crc=VALID$' "$task_log"
/usr/bin/grep -q '^gpt.tables_match=YES$' "$task_log"
/usr/bin/grep -q '^fat.mirrors=MATCH$' "$task_log"
/usr/bin/grep -q 'file./EFI/BOOT/BOOTX64.EFI.sha256=eac079520d3d263b652dcc5330182ccaf42a1d47b5540dbfc545f3eb145a7e74' "$task_log"
/usr/sbin/diskutil unmount "${task_disk}s1" >> "$task_log" 2>&1
echo "Da tao va doc lai USB Test. Log: $task_log"
echo "Cam them USB booPhan goc, khoi dong lai giu Option. Neu thay rEFInd, chon booPhan original USB."
echo "Sau phep thu, chay Thu-log-booPhan.command de lay ca refind.log."
echo "Khong cai rEFInd vao o trong, khong dung bless --setBoot."
printf "Nhan Enter de dong: "
IFS= read -r task_done || true
