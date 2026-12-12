#!/bin/bash
# Update only the splash data on a verified preview-a4 stage.
set -euo pipefail
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
deb=/home/builder/silk-dev2/theme/customos-branding-plymouth_0.1.0~dev2_all.deb
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
if grep -F " $root/" /proc/self/mountinfo; then exit 1; fi
[[ -f $stage/INTEGRATED.before-silk && ! -e $stage/INTEGRATED ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-runtime) == 0.1.7~dev1 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-plymouth) == 0.1.0~dev1 ]]
grep -q 'Start NOVIRA' "$stage/custom/boot/grub/grub.cfg"
tmp=$(mktemp -d "$root/tmp/silk.XXXXXXXX")
install -m644 "$deb" "$tmp/theme.deb"
echo "48abb1a40772c1192c9e9ab2e89b214f88ba6224fe8e6c35c0fd3bcc1d76eb0c  $tmp/theme.deb" | sha256sum -c -
mounts=()
cleanup() {
    local i
    for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done
}
trap cleanup EXIT
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
image=$root/boot/initrd.img-6.14.0-37-generic
before=$(stat -c '%i:%y:%s' "$image")
chroot "$root" dpkg -i "${tmp#$root}/theme.deb"
unlink "$tmp/theme.deb"
rmdir "$tmp"
audit=$(chroot "$root" dpkg --audit)
[[ -z $audit ]] || { echo "$audit"; exit 1; }
[[ $(chroot "$root" readlink -f /usr/share/plymouth/themes/default.plymouth) == /usr/share/plymouth/themes/novira/novira.plymouth ]]
if [[ $(stat -c '%i:%y:%s' "$image") == "$before" ]]; then
    chroot "$root" update-initramfs -u -k 6.14.0-37-generic
fi
list=$stage/novira-silk.initrd.list
lsinitramfs "$image" > "$list"
grep -Fxq usr/share/plymouth/themes/customos/customos.plymouth "$list"
grep -Fxq usr/share/plymouth/themes/novira/novira.script "$list"
grep -Fxq usr/lib/x86_64-linux-gnu/plymouth/script.so "$list"
[[ $(grep -c '^usr/share/plymouth/themes/novira/.*\.png$' "$list") == 365 ]]
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
grep -Fxq 'customos-branding-plymouth 0.1.0~dev2' "$stage/custom/casper/filesystem.manifest"
mv -n "$stage/INTEGRATED.before-silk" "$stage/INTEGRATED"
echo NOVIRA_SILK_STAGE_COMPLETE
