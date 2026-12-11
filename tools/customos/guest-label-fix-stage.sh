#!/bin/bash
set -euo pipefail
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
deb=$checkout/custom/branding/build/label-cache-fix/customos-branding-live_0.1.2~dev1_all.deb
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ $(sha256sum < "$deb" | cut -d ' ' -f1) == 13d3a2f0cf0b9cb41b89ff7751ce740136e0b70f3343dda3fa99a91a20496087 ]]
[[ $(chroot "$root" dpkg-query -W -f='${Version}' customos-branding-live) == 0.1.1~dev1 ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
for path in dev proc sys; do ! mountpoint -q "$root/$path"; done
temporary=$root/tmp/customos-label-fix.deb
[[ ! -e $temporary ]]
cp -- "$deb" "$temporary"
mounts=()
cleanup() { local i; for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done; }
trap cleanup EXIT
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
chroot "$root" dpkg -i /tmp/customos-label-fix.deb
[[ -z $(chroot "$root" dpkg --audit) ]]
hook=usr/lib/ubiquity/target-config/50caramos_root_label
[[ ! -e $root/usr/lib/ubiquity/target-config/49customos_root_label ]]
[[ -x $root/$hook ]]
[[ $(sha256sum < "$root/$hook.customos-upstream" | cut -d ' ' -f1) == 4a1f8b00c8afbc4a0d7af7a114bbff2f70c30a82f394ef07598d8e8b9322d194 ]]
[[ $(chroot "$root" dpkg-divert --listpackage /$hook) == customos-branding-live ]]
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
rm -- "$temporary"
echo LABEL_FIX_STAGE_COMPLETE
