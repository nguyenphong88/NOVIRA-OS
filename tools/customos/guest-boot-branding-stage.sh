#!/bin/bash
# Integrate reviewed boot/installer packages into the copied CustomOS stage only.
set -euo pipefail
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
input=/home/builder/customos-branding-boot-final/revision1/custom/branding/build
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ -f $stage/INTEGRATED ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
for path in dev proc sys; do ! mountpoint -q "$root/$path"; done
runtime=$input/runtime/customos-branding-runtime_0.1.4~dev1_all.deb
live=$input/live/customos-branding-live_0.1.1~dev1_all.deb
[[ $(sha256sum < "$runtime" | cut -d ' ' -f1) == 4da134235512a99e91483c015da0f712d673724997c57a97c69a873a6d388bc5 ]]
[[ $(sha256sum < "$live" | cut -d ' ' -f1) == 823f45bfa3e16a6e6ac5105fd95cfc0457ea6492889df92bd489b6fd838de23a ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-runtime) == 0.1.3~dev1 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-live) == 0.1.0~dev1 ]]
temporary=$root/tmp/customos-boot-branding
[[ ! -e $temporary ]]
mkdir "$temporary"
cp -- "$runtime" "$live" "$temporary/"
mounts=()
cleanup() {
    local index
    for ((index=${#mounts[@]}-1;index>=0;index--)); do umount "${mounts[index]}"; done
}
trap cleanup EXIT
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
before=$(stat -c '%Y:%s' "$root/boot/initrd.img-6.14.0-37-generic")
chroot "$root" /bin/sh -c 'dpkg -i /tmp/customos-boot-branding/*.deb'
[[ -z $(chroot "$root" dpkg --audit) ]]
after=$(stat -c '%Y:%s' "$root/boot/initrd.img-6.14.0-37-generic")
if [[ $before == "$after" ]]; then chroot "$root" update-initramfs -u -k all; fi
lsinitramfs "$root/boot/initrd.img-6.14.0-37-generic" > "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/customos.plymouth' "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/animation-0001.png' "$stage/branding-initramfs-files.txt"
test -x "$root/usr/lib/ubiquity/target-config/49customos_root_label"
test -f "$root/boot/grub/themes/customos/background.png"
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
rm -- "$temporary/$(basename "$runtime")" "$temporary/$(basename "$live")"
rmdir "$temporary"
echo BOOT_BRANDING_STAGE_COMPLETE
