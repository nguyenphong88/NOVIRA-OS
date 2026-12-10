#!/bin/bash
# Apply only the validated first-login runtime revision to the disposable stage.
set -euo pipefail
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
deb=/home/builder/branding-first-login/build/runtime-013/customos-branding-runtime_0.1.3~dev1_all.deb
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ -f $stage/INTEGRATED ]]
for path in dev proc sys; do ! mountpoint -q "$root/$path"; done
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
[[ $(sha256sum < "$deb" | cut -d ' ' -f1) == 893c55092f20223f9b2bfa2f3041b63566530734e9e85acba82e88fdb2d8d4c7 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-runtime) == 0.1.2~dev1 ]]
temporary=$root/tmp/customos-firstlogin-runtime.deb
[[ ! -e $temporary ]]
cp -- "$deb" "$temporary"
chroot "$root" dpkg -i /tmp/customos-firstlogin-runtime.deb
[[ -z $(chroot "$root" dpkg --audit) ]]
! grep -q 'gsettings set org.cinnamon.desktop.background' "$root/usr/bin/caramos-theme-apply"
! grep -q 'gsettings set org.gnome.desktop.background' "$root/usr/bin/caramos-theme-apply"
rm -- "$temporary"
# Artwork is unchanged semantically; regenerate initrd to keep copied bytes coherent.
mounts=()
cleanup() {
    local index
    for ((index=${#mounts[@]}-1;index>=0;index--)); do umount "${mounts[index]}"; done
}
trap cleanup EXIT
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
chroot "$root" update-initramfs -u -k all
latest=$(ls -1t "$root"/boot/initrd.img-* | head -1)
lsinitramfs "$latest" > "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/customos.plymouth' "$stage/branding-initramfs-files.txt"
grep -q 'usr/share/plymouth/themes/customos/animation-0001.png' "$stage/branding-initramfs-files.txt"
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
echo FIRSTLOGIN_STAGE_COMPLETE
