#!/bin/bash
# Upgrade only the already verified Preview 2 offline tree on the builder.
set -euo pipefail
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
src=/home/builder/preview3
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
backup=$stage/INTEGRATED.before-preview3
[[ -f $stage/INTEGRATED && ! -e $backup ]]
if grep -F " $root/" /proc/self/mountinfo; then exit 1; fi
[[ $(df -Pk "$stage" | awk 'END{print $4}') -gt 7000000 ]]
version() { chroot "$root" dpkg-query -W -f='${Version}' customos-branding-live; }
[[ $(version) == 0.1.4~dev1 ]]
[[ -z $(chroot "$root" dpkg --audit) ]]
echo "25bd214ffef20ad7a2569073df3a2385cbb5bb5547adbf5f3cf1526e15a8206f  $root/usr/sbin/casper-stop" | sha256sum -c -
echo "36355c85bcdcc2417b004c7ea315ef5ec7f0b0d6dd5f1683c65a11776f22d3f8  $root/usr/local/bin/novira-input-session" | sha256sum -c -
tmp=$(mktemp -d "$root/tmp/preview3.XXXXXXXX")
deb=$tmp/live.deb
install -m644 "$src/live/customos-branding-live_0.1.5~dev1_all.deb" "$deb"
echo "e0af1fdd690d11def7c6bdc219635c47fac8365a31e9cb793d07655c5e134e70  $deb" | sha256sum -c -
mv "$stage/INTEGRATED" "$backup"
mount --bind /dev "$root/dev"
trap 'umount "$root/dev"' EXIT
chroot "$root" dpkg -i "${deb#$root}"
unlink "$deb"
rmdir "$tmp"
audit=$(chroot "$root" dpkg --audit)
[[ -z $audit && $(version) == 0.1.5~dev1 ]]
helper=/usr/lib/customos/preload-live-shutdown
cmp custom/branding/preload-live-shutdown.sh "$root$helper"
chroot "$root" "$helper" --list > "$stage/preview3-closure.list"
for path in /usr/lib/systemd/systemd-shutdown /lib/x86_64-linux-gnu/{liblzma.so.5,libzstd.so.1}; do
    grep -Fxq "$path" "$stage/preview3-closure.list"
done
umount "$root/dev"
trap - EXIT
python3 custom/localization/stage.py --rootfs "$root"
cmp custom/localization/novira-input-session "$root/usr/local/bin/novira-input-session"
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
grep -Fxq customos-branding-live "$stage/custom/casper/filesystem.manifest-remove"
mv "$backup" "$stage/INTEGRATED"
echo NOVIRA_PREVIEW3_STAGE_COMPLETE
