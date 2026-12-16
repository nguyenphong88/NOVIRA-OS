#!/bin/bash
# dev23 only. Extract into the volatile Live user's tree, never run dpkg -i.
set -euo pipefail
[[ $EUID != 0 && $(hostname) == caram && $(ls /sys/class/net) == lo ]]
grep -qw boot=casper /proc/cmdline
grep -q QEMU /proc/cpuinfo
[[ $(findmnt -no FSTYPE /) == overlay && ! -e /dev/vda1 ]]
echo '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df  /cdrom/casper/filesystem.manifest' | sha256sum -c -
dest=$HOME/gl32
case "$1" in
    gl)
        label=NOVIRA_GL32
        hash=9676e07a08dd7b5f7dbe58af44f7b7d560a7797e4db9c2e76c61edd8250a244c
        mkdir -m 700 "$dest"
        ;;
    egl)
        label=NOVIRA_EGL32
        hash=ff2eac49d3a5933c57b63c716552f9ce8f15652d7514cf940d4867c641bff6db
        test -e "$dest/usr/lib/i386-linux-gnu/dri/swrast_dri.so"
        ;;
    *) exit 2;;
esac
[[ $(realpath -e "$dest") == "$dest" ]]
dev=$(readlink -f "/dev/disk/by-label/$label")
[[ $dev =~ ^/dev/sr[12]$ ]]
dir=/run/$label
sudo -n mkdir -p "$dir"
sudo -n mount -o ro,nosuid,nodev,noexec "$dev" "$dir"
[[ $(findmnt -no SOURCE "$dir") == "$dev" ]]
cd "$dir"
echo "$hash  SHA256SUMS" | sha256sum -c -
sha256sum -c --strict SHA256SUMS >"$dest/$label-check"
while read -r _ pkg; do
    [[ $pkg == *_i386.deb ]] || continue
    dpkg-deb -x "$pkg" "$dest"
done < SHA256SUMS
cd "$dest"
sudo -n umount "$dir"
echo "QA_STAGE_OK $label"
