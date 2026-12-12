#!/bin/bash
# One-time dev5 -> NOVIRA preview upgrade in the isolated builder only.
# Recover a partial transaction from the pre-stage builder snapshot.
set -euo pipefail
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
src=/home/builder/preview-a4
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs && -f $stage/INTEGRATED ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
if grep -F " $root/" /proc/self/mountinfo; then exit 1; fi
[[ $(df -Pk "$stage" | awk 'END{print $4}') -gt 11000000 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-live) == 0.1.2~dev1 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-runtime) == 0.1.4~dev1 ]]
[[ $(sha256sum < "$src/SHA256SUMS" | cut -d' ' -f1) == 488cf39723b454ec96756803c3b4898e9df423f63b431dcb57555c85c5c9da1a ]]
(cd "$src" && sha256sum -c SHA256SUMS)
drop=usr/lib/systemd/system/fcitx5-lotus-server@.service.d/50-novira-retry.conf
[[ ! -e $root/$drop && ! -L $root/$drop ]]
tmp=$(mktemp -d "$root/tmp/novira.XXXXXXXX")
mounts=()
cleanup() {
    local i
    for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done
}
trap cleanup EXIT
while read -r hash file; do
    install -m644 "$src/$file" "$tmp/${file##*/}"
    echo "$hash  $tmp/${file##*/}" | sha256sum -c -
done < "$src/SHA256SUMS"
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
install -Dm644 "config/includes.chroot/$drop" "$root/$drop"
chroot "$root" /bin/sh -ec 'dpkg -i "$1"/*.deb' sh "${tmp#$root}"
audit=$(chroot "$root" dpkg --audit)
[[ -z $audit ]] || { echo "$audit"; exit 1; }
[[ $(chroot "$root" readlink -f /usr/share/plymouth/themes/default.plymouth) == /usr/share/plymouth/themes/novira/novira.plymouth ]]
[[ ! -e $root/usr/lib/ubiquity/target-config/49customos_root_label ]]
[[ $(chroot "$root" dpkg-divert --listpackage /usr/lib/ubiquity/target-config/50caramos_root_label) == customos-branding-live ]]
for deb in "$tmp"/*.deb; do unlink "$deb"; done
rmdir "$tmp"
python3 custom/branding/apply_boot.py --iso-tree "$stage/custom" --assets "$root/usr/share/customos/branding/runtime" --backup "$stage/before-novira-a4"
chroot "$root" update-initramfs -u -k 6.14.0-37-generic
list=$stage/novira-a4.initrd.list
lsinitramfs "$root/boot/initrd.img-6.14.0-37-generic" > "$list"
grep -Fxq usr/share/plymouth/themes/customos/customos.plymouth "$list"
grep -Fxq usr/share/plymouth/themes/novira/novira.script "$list"
grep -Fxq usr/lib/x86_64-linux-gnu/plymouth/script.so "$list"
[[ $(grep -c '^usr/share/plymouth/themes/novira/.*\.png$' "$list") == 365 ]]
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
echo NOVIRA_STAGE_COMPLETE
