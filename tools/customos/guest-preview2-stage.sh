#!/bin/bash
# Upgrade only the offline Preview 1 staging tree. Keep the original ISO for recovery.
set -euo pipefail
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
src=/home/builder/preview2-970c4dc
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
[[ -f $stage/INTEGRATED && ! -e $stage/INTEGRATED.before-preview2 ]]
if grep -F " $root/" /proc/self/mountinfo; then exit 1; fi
[[ $(df -Pk "$stage" | awk 'END{print $4}') -gt 10000000 ]]
version() { chroot "$root" dpkg-query -W -f='${Version}' "customos-$1"; }
[[ $(version branding-live) == 0.1.3~dev1 && $(version branding-plymouth) == 0.1.0~dev2 ]]
[[ $(version app-catalog) == 0.1.0~dev1 && $(version app-center-ui) == 0.1.2~dev1 ]]
[[ -x $root/usr/bin/dd && -f $root/usr/lib/x86_64-linux-gnu/libzstd.so.1 ]]
echo "25bd214ffef20ad7a2569073df3a2385cbb5bb5547adbf5f3cf1526e15a8206f  $root/usr/sbin/casper-stop" | sha256sum -c -
tmp=$(mktemp -d "$root/tmp/preview2.XXXXXXXX")
while read -r sum name; do
    file="$tmp/${name##*/}"
    install -m644 "$src/$name" "$file"
    echo "$sum  $file" | sha256sum -c -
done <<'PACKAGES'
61e314d03f03a9cf33d47b4bf9ed61c37fc94237fbf1acb55780b3a6c6ea0f61 catalog/customos-app-catalog_0.1.1~dev1_all.deb
1f9ea74744a131466677f2fd464ca81f80b511e18076148f8bdea765d7c1b99a ui/customos-app-center-ui_0.1.3~dev1_all.deb
757ebb15fdf59e3199afaacc683944a80debaf6d58240a3cbeabf329b9ce7425 splash/customos-branding-plymouth_0.1.0~dev3_all.deb
9603288824eab2e02d64d90ff9812ad31bb5eb97f091fa6b057dec5cbde4287b live/customos-branding-live_0.1.4~dev1_all.deb
PACKAGES
mounts=()
cleanup() {
    local i
    for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done
}
trap cleanup EXIT
mv "$stage/INTEGRATED" "$stage/INTEGRATED.before-preview2"
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
chroot "$root" /bin/sh -ec 'dpkg -i "$1"/*.deb' sh "${tmp#$root}"
for file in "$tmp"/*.deb; do unlink "$file"; done
rmdir "$tmp"
audit=$(chroot "$root" dpkg --audit)
[[ -z $audit ]] || { echo "$audit"; exit 1; }
[[ $(version branding-live) == 0.1.4~dev1 && $(version branding-plymouth) == 0.1.0~dev3 ]]
[[ $(version app-catalog) == 0.1.1~dev1 && $(version app-center-ui) == 0.1.3~dev1 ]]
echo "dd60adb6348107f54f45d68c09c6d14bc8e839ad017b51f01defff2dd7efe282  $root/usr/share/caramos-app-center/catalog.json" | sha256sum -c -
test -x "$root/usr/share/caramos-app-center/recipes/misterdownloadmanager"
grep -Fq 'libzstd.so.1' "$root/usr/lib/systemd/system/casper.service.d/50-novira-preload.conf"
grep -Fq 'global.message_active' "$root/usr/share/plymouth/themes/novira/novira.script"
chroot "$root" update-initramfs -u -k 6.14.0-37-generic
lsinitramfs "$root/boot/initrd.img-6.14.0-37-generic" > "$stage/preview2.initrd.list"
grep -Fxq usr/share/plymouth/themes/novira/novira.script "$stage/preview2.initrd.list"
[[ $(grep -c '^usr/share/plymouth/themes/novira/.*\.png$' "$stage/preview2.initrd.list") == 365 ]]
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
grep -Fxq customos-branding-live "$stage/custom/casper/filesystem.manifest-remove"
cleanup
trap - EXIT
mv "$stage/INTEGRATED.before-preview2" "$stage/INTEGRATED"
echo NOVIRA_PREVIEW2_STAGE_COMPLETE
