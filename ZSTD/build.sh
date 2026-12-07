#!/bin/bash
set -eu
CURDIR=$(pwd)
if [ ! -f zstd-1.6.0.tar.gz ]; then
    curl -fL --retry 3 https://github.com/meta/zstd/releases/download/v1.6.0/zstd-1.6.0.tar.gz -o zstd-1.6.0.tar.gz
fi
rm -rf zstd-1.6.0
tar xf zstd-1.6.0.tar.gz
cd zstd-1.6.0/build/single_file_libs
python3 combine.py -r ../../lib -x legacy/zstd_legacy.h -o zstddeclib.c zstddeclib-in.c
cp "$CURDIR/mini_zstdcat.c" examples/
cd examples
# Rebuild all shipped variants; never put an x64 helper into the ARM64 cpio.
gcc -m32 -std=c99 -static -Os -D_FILE_OFFSET_BITS=64 mini_zstdcat.c -o "$CURDIR/zstdcat"
gcc -specs /usr/local/musl/lib/musl-gcc.specs -std=c99 -static -Os -D_FILE_OFFSET_BITS=64 mini_zstdcat.c -o "$CURDIR/zstdcat64"
/opt/aarch64--uclibc--stable-2020.08-1/bin/aarch64-buildroot-linux-uclibc-gcc -std=c99 -static -Os -D_FILE_OFFSET_BITS=64 mini_zstdcat.c -o "$CURDIR/zstdcataa64"
strip --strip-all "$CURDIR/zstdcat" "$CURDIR/zstdcat64"
/opt/aarch64--uclibc--stable-2020.08-1/bin/aarch64-buildroot-linux-uclibc-strip --strip-all "$CURDIR/zstdcataa64"
cd "$CURDIR"
python3 ../tools/check_linux_helpers.py
rm -rf zstd-1.6.0
