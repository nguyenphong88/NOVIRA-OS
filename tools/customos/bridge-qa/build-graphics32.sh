#!/bin/bash
set -euo pipefail
[[ $EUID != 0 && $(hostname) == caram && $(ls /sys/class/net) == lo ]]
grep -qw boot=casper /proc/cmdline
grep -q QEMU /proc/cpuinfo
[[ $(findmnt -no FSTYPE /) == overlay && ! -e /dev/vda1 ]]
echo '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df  /cdrom/casper/filesystem.manifest' | sha256sum -c -
cd "$HOME"
[[ ! -e graphics32 && ! -L graphics32 ]]
lib=usr/lib/i386-linux-gnu
gcc -m32 -nostdlib -Wl,--allow-shlib-undefined -Wl,-e,_start \
    -L"w11-qa/$lib" -L"gl32/$lib" "$(dirname "$0")/graphics32.c" \
    -l:libX11.so.6 -l:libEGL.so.1 -l:libGL.so.1 -l:libc.so.6 -o graphics32
file graphics32
sha256sum graphics32
