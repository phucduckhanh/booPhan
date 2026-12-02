#!/bin/sh
# Called after writing the selected USB. Never format or alter user ISO/config.
set -eu
part=$(readlink -f "$1")
name=${part##*/}
[ -b "$part" ] && [ "$(cat "/sys/class/block/$name/partition")" = 1 ] || exit 1
assets=./tool/VolumeRoot
mnt=$(mktemp -d /tmp/boophan-icons.XXXXXX)
mounted=0
cleanup() {
    if [ "$mounted" = 1 ]; then umount "$mnt" || return 1; fi
    rmdir "$mnt"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
fs=$(blkid -s TYPE -o value "$part")
if [ "$fs" = ntfs ]; then
    # Expose named streams so macOS's native NTFS FinderInfo is initialized too.
    ntfs-3g -o streams_interface=windows "$part" "$mnt"
else
    mount "$part" "$mnt"
fi
mounted=1
for file in autorun.inf booPhan.ico booPhan.png .VolumeIcon.icns ._.; do
    source=$file
    [ "$file" != ._. ] || source=FinderInfo.appledouble
    cp -f "$assets/$source" "$mnt/$file"
    cmp "$assets/$source" "$mnt/$file"
done
if [ "$fs" = ntfs ]; then
    afp="$mnt/:AFP_AfpInfo"
    if [ -e "$afp" ]; then
        [ "$(wc -c < "$afp" | tr -d ' ')" = 60 ] || exit 1
        [ "$(od -An -tx1 -N8 "$afp" | tr -d ' \n')" = 4146500000000100 ] || exit 1
        old=$(od -An -tu1 -j24 -N1 "$afp" | tr -d ' ')
        flag=$((old | 4))
        octal=$(printf '\\%03o' "$flag")
        printf "$octal" | dd of="$afp" bs=1 seek=24 count=1 conv=notrunc 2>/dev/null
    else
        cp "$assets/AFP_AfpInfo.bin" "$afp"
    fi
fi
sync
umount "$mnt"
mounted=0
echo "booPhan: volume icons and Finder metadata verified on $part"
