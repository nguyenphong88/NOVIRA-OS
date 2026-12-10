#!/bin/bash
# Apply reviewed branding only to the existing disposable CustomOS build stage.
set -euo pipefail
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
input=/home/builder/customos-branding-upgrade
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ -f $stage/INTEGRATED && -s $input/SHA256SUMS ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
cd "$input"
sha256sum -c SHA256SUMS
mapfile -t names < <(sed -n 's/^[a-f0-9]\{64\}  \(customos-[a-z0-9_.~+-]*\.deb\)$/\1/p' SHA256SUMS)
[[ ${#names[@]} == 3 && $(wc -l < SHA256SUMS) == 3 ]]
temporary=$root/tmp/customos-branding-upgrade
[[ ! -e $temporary ]]
mkdir "$temporary"
cp -- SHA256SUMS "${names[@]}" "$temporary/"
mounts=()
cleanup() {
    local index
    for ((index=${#mounts[@]}-1;index>=0;index--)); do umount "${mounts[index]}"; done
}
trap cleanup EXIT
for path in dev proc sys; do ! mountpoint -q "$root/$path"; done
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
chroot "$root" /usr/bin/env DEBIAN_FRONTEND=noninteractive /bin/sh -c 'cd /tmp/customos-branding-upgrade && sha256sum -c SHA256SUMS && dpkg -i ./*.deb'
audit=$(chroot "$root" dpkg --audit)
[[ -z $audit ]] || { printf '%s\n' "$audit"; exit 1; }
# Separate Live adapter must disappear alongside Ubiquity; persistent branding stays.
policy=$stage/custom/casper/filesystem.manifest-remove
grep -qxF customos-branding-live "$policy" || printf '%s\n' customos-branding-live >> "$policy"
python3 "$checkout/custom/branding/apply_boot.py" --iso-tree "$stage/custom" \
    --assets "$root/usr/share/customos/branding/runtime" --backup "$stage/branding-boot-backup"
chroot "$root" update-initramfs -u -k all
latest_initrd=$(ls -1t "$root"/boot/initrd.img-* | head -1)
lsinitramfs "$latest_initrd" > "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/customos.plymouth' "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/animation-0001.png' "$stage/branding-initramfs-files.txt"
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
for name in SHA256SUMS "${names[@]}"; do rm -- "$temporary/$name"; done
rmdir "$temporary"
echo BRANDING_STAGE_COMPLETE
