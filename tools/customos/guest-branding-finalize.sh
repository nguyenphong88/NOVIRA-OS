#!/bin/bash
# Resume only the verified branding stage after its initrd-theme gate stopped.
set -euo pipefail
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
input=/home/builder/customos-branding-upgrade
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ -f $stage/branding-boot-backup/changes.json ]]
cd "$input"
sha256sum -c RUNTIME-SHA256SUMS
mapfile -t names < <(sed -n 's/^[a-f0-9]\{64\}  \(customos-branding-runtime_[a-z0-9_.~+-]*\.deb\)$/\1/p' RUNTIME-SHA256SUMS)
[[ ${#names[@]} == 1 ]]
cp -- "${names[0]}" "$root/tmp/"
mounts=()
cleanup() { local i; for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done; }
trap cleanup EXIT
for path in dev proc sys; do ! mountpoint -q "$root/$path"; done
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
latest_before=$(ls -1t "$root"/boot/initrd.img-* | head -1)
before_stamp=$(stat -c '%Y:%s' "$latest_before")
chroot "$root" dpkg -i "/tmp/${names[0]}"
audit=$(chroot "$root" dpkg --audit); [[ -z $audit ]]
after_stamp=$(stat -c '%Y:%s' "$latest_before")
if [[ $before_stamp == "$after_stamp" ]]; then chroot "$root" update-initramfs -u -k all; fi
latest=$(ls -1t "$root"/boot/initrd.img-* | head -1)
lsinitramfs "$latest" > "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/customos.plymouth' "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/animation-0001.png' "$stage/branding-initramfs-files.txt"
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
rm -- "$root/tmp/${names[0]}"
# This exact directory was created fresh by guest-branding-update.sh for DEBs only.
if [[ -d $root/tmp/customos-branding-upgrade ]]; then
    find "$root/tmp/customos-branding-upgrade" -maxdepth 1 -type f -delete
    rmdir "$root/tmp/customos-branding-upgrade"
fi
echo BRANDING_STAGE_COMPLETE
