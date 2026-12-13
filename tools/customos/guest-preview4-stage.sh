#!/bin/bash
# Only the offline Preview 3 tree. Restore the offline before-preview4 snapshot on failure.
set -euo pipefail
export LC_ALL=C
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
src=/home/builder/p4-728df1b/pkgs4
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
backup=$stage/INTEGRATED.before-preview4
[[ -f $stage/INTEGRATED && ! -e $backup ]]
if grep -F " $root/" /proc/self/mountinfo; then exit 1; fi
[[ $(df -Pk "$stage" | awk 'END{print $4}') -gt 10000000 ]]
check() {
    local audit versions
    audit=$(chroot "$root" dpkg --audit)
    [[ -z $audit ]] || { echo "$audit"; exit 1; }
    versions=$(chroot "$root" dpkg-query -W -f='${db:Status-Status} ${Version}\n' \
        customos-{app-catalog,app-center-ui,branding,branding-runtime,branding-ubiquity,desktop-defaults})
    printf '%s\n' "$versions"
    [[ $versions == "$(printf 'installed 0.1.%s\n' "$@")" ]]
}
check 1~dev1 3~dev1 2~dev1 7~dev1 2~dev1 4~dev1
tmp=$(mktemp -d "$root/tmp/preview4.XXXXXXXX")
install -m644 "$src/SHA256SUMS" "$tmp/sums"
echo "82eb20d5dc52921203689d33bc6214164b0def2d78030f3bbd2fa5006151d670  $tmp/sums" | sha256sum -c -
while read -r sum name; do
    file="$tmp/${name##*/}"
    install -m644 "$src/$name" "$file"
    echo "$sum  $file" | sha256sum -c -
done < "$tmp/sums"
chroot "$root" /bin/sh -ec 'dpkg --no-act -i "$1"/*.deb' sh "${tmp#$root}"
mounts=()
cleanup() {
    local i
    for ((i=${#mounts[@]}-1;i>=0;i--)); do umount "${mounts[i]}"; done
}
trap cleanup EXIT
mv "$stage/INTEGRATED" "$backup"
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
mount -t sysfs -o ro sysfs "$root/sys"; mounts+=("$root/sys")
chroot "$root" /bin/sh -ec 'dpkg -i "$1"/*.deb' sh "${tmp#$root}"
cleanup
trap - EXIT
for file in "$tmp"/*.deb "$tmp/sums"; do unlink "$file"; done
rmdir "$tmp"
check 2~dev1 4~dev2 3~dev1 8~dev1 3~dev1 5~dev1
echo "76dd080ebefce078ef5e1b6e4c6a13fe78322ee437fb4d948fbe2279540de50f  $root/usr/share/caramos-app-center/catalog.json" | sha256sum -c -
test ! -e "$root/usr/share/gnome-background-properties/novira.xml"
test -s "$root/usr/share/gnome-background-properties/novira-vietnam.xml"
python3 custom/app-center/sync_skel.py --rootfs "$root"
python3 custom/desktop/sync_nemo.py --rootfs "$root"
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
grep -Fxq customos-branding-ubiquity "$stage/custom/casper/filesystem.manifest-remove"
lsinitramfs "$root/boot/initrd.img-6.14.0-37-generic" > "$stage/preview4.initrd.list"
grep -Fxq usr/share/plymouth/themes/novira/novira.script "$stage/preview4.initrd.list"
[[ $(grep -c '^usr/share/plymouth/themes/novira/.*\.png$' "$stage/preview4.initrd.list") == 365 ]]
mv "$backup" "$stage/INTEGRATED"
echo NOVIRA_PREVIEW4_STAGE_COMPLETE
