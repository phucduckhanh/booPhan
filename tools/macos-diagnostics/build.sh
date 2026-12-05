#!/bin/sh
set -eu
task_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_dir=$(CDPATH= cd -- "$task_dir/../.." && pwd)
task_out=${1:?Pass an output directory}
mkdir -p "$task_out"
fat_dir="$repo_dir/Ventoy2Disk/Ventoy2Disk/fat_io_lib"
for arch in x86_64 arm64; do
    case "$arch" in x86_64) minimum=10.11;; arm64) minimum=11.0;; esac
    clang -arch "$arch" -mmacosx-version-min="$minimum" -std=gnu99 -O2 -Wall -Wextra \
        -Wno-deprecated-declarations -Wno-unused-function -Wno-unused-parameter -DFATFS_INC_WRITE_SUPPORT=0 -DFATFS_INC_FORMAT_SUPPORT=0 \
        -include "$task_dir/compat.h" -I "$fat_dir" "$task_dir/audit.c" "$fat_dir"/*.c \
        -lz -o "$task_out/audit-$arch"
    clang -arch "$arch" -mmacosx-version-min="$minimum" -O2 -Wall -Wextra \
        -Wno-deprecated-declarations -fobjc-arc "$task_dir/icons.m" \
        -framework AppKit -framework DiskArbitration -o "$task_out/icons-$arch"
done
lipo -create "$task_out/audit-x86_64" "$task_out/audit-arm64" -output "$task_out/booPhan-audit"
codesign --force --sign - "$task_out/booPhan-audit"
lipo -create "$task_out/icons-x86_64" "$task_out/icons-arm64" -output "$task_out/booPhan-icons"
codesign --force --sign - "$task_out/booPhan-icons"
rm "$task_out/icons-x86_64" "$task_out/icons-arm64"
rm "$task_out/audit-x86_64" "$task_out/audit-arm64"
