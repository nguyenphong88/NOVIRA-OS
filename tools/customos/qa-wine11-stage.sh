#!/bin/bash
# Run as the public Live account. All extracted files stay in volatile storage.
set -euo pipefail
[[ $EUID != 0 && $(hostname) == caram && $(ls /sys/class/net) == lo ]]
grep -qw boot=casper /proc/cmdline
grep -q QEMU /proc/cpuinfo
[[ $(findmnt -no FSTYPE /) == overlay && ! -e /dev/vda1 ]]
echo '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df  /cdrom/casper/filesystem.manifest' | sha256sum -c -
dest=$HOME/w11-qa
case "$1" in
    base) label=NOVIRA_BRIDGE; mkdir -m 700 "$dest";;
    wine) label=NOVIRA_W11;;
    *) exit 2;;
esac
[[ $(realpath -e "$dest") == "$dest" ]]
dev=$(readlink -f "/dev/disk/by-label/$label")
[[ $dev =~ ^/dev/sr[12]$ ]]
dir=/run/$label
sudo -n mkdir -p "$dir"
if ! mountpoint -q "$dir";then sudo -n mount -o ro,nosuid,nodev,noexec "$dev" "$dir";fi
[[ $(findmnt -no SOURCE "$dir") == "$dev" ]]
cd "$dir"
if [[ $1 == wine ]];then
    echo '2203f49e5388e0b6af3efa21c0ec914cbea603dd86118241363df735752e1c0c  SHA256SUMS' | sha256sum -c -
    sha256sum -c --strict SHA256SUMS
    for pkg in wine-stable*.deb novira-windows-bridge.deb;do dpkg-deb -x "$pkg" "$dest";done
    test -x "$dest/opt/wine-stable/bin/wine"
    test -x "$dest/opt/wine-stable/bin/wineserver"
else
    sha256sum -c --strict SHA256SUMS >"$dest/base-check"
    [[ $(grep -c ': OK$' "$dest/base-check") == 249 ]]
    for pkg in *_i386.deb;do
        case $pkg in libwine_*|wine32_*) continue;;esac
        dpkg-deb -x "$pkg" "$dest"
    done
    test -e "$dest/usr/lib/i386-linux-gnu/ld-linux.so.2"
    cd "$dest"
    sudo -n umount "$dir"
fi
echo "QA_STAGE_OK $1"
