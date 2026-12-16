#!/bin/bash
# Disposable dev23 Live only. Never mount a writable disk.
set -euo pipefail
export LC_ALL=C
[[ $EUID == 0 && $(hostname) == caram && $(ls /sys/class/net) == lo ]]
grep -qw boot=casper /proc/cmdline
grep -q QEMU /proc/cpuinfo
[[ $(findmnt -no FSTYPE /) == overlay && $(findmnt -no FSTYPE /rofs) == squashfs ]]
[[ $(ls /sys/block | grep -E '^(vd|sd|hd|nvme)') == vda && ! -e /dev/vda1 ]]
[[ $(cat /sys/block/vda/size) == 134217728 ]]
echo '4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df  /cdrom/casper/filesystem.manifest' | sha256sum -c -
for id in NOVIRA_BRIDGE NOVIRA_LAB10;do
    dev=$(readlink -f "/dev/disk/by-label/$id")
    [[ $dev =~ ^/dev/sr[12]$ ]]
    dir=/run/$id
    mkdir -p "$dir"
    if ! mountpoint -q "$dir";then mount -o ro,nosuid,nodev,noexec "$dev" "$dir";fi
    [[ $(findmnt -no SOURCE "$dir") == "$dev" ]]
done
cd /run/NOVIRA_LAB10
sha256sum -c --strict SHA256SUMS
echo 'dca11f4e251ec6550035f92600a4cba524aead3dbd401f341d074f2dd4de92cf  novira-windows-bridge.deb'|sha256sum -c -
case "$1" in
plan)
    (cd /run/NOVIRA_BRIDGE;sha256sum -c --strict SHA256SUMS >/run/bridge-check)
    [[ $(grep -c ': OK$' /run/bridge-check) == 249 ]]
    dpkg --add-architecture i386 ;;
apply) [[ ${2:-} =~ ^[0-9a-f]{64}$ ]] ;;
*) exit 2 ;;
esac
# APT treats local CD .debs as acquisitions too. The lo-only guard keeps this offline.
args=(--no-install-recommends --no-remove install "$PWD/novira-windows-bridge.deb")
for f in /run/NOVIRA_BRIDGE/*.deb;do
    if [[ ${f##*/} != novira-windows-bridge.deb ]];then args+=("$f");fi
done
apt-get -s "${args[@]}" >/run/lab10-plan
grep -E 'upgraded,|^Inst (wine|novira-windows)' /run/lab10-plan
sha256sum /run/lab10-plan
if [[ $1 == apply ]];then
    echo "$2  /run/lab10-plan"|sha256sum -c -
    [[ $(df -Pk /|awk 'END{print $4}') -gt 2800000 ]]
    DEBIAN_FRONTEND=noninteractive apt-get -y -o Dpkg::Options::=--force-confold "${args[@]}"
    dpkg --audit >/run/lab10-audit
    test ! -s /run/lab10-audit
    dpkg-query -W novira-windows-bridge wine wine32:i386 wine64
fi
