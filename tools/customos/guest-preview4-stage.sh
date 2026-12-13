#!/bin/bash
# Upgrade one revision only. Restore the corresponding offline before-previewN snapshot on failure.
set -euo pipefail
export LC_ALL=C
rev=4
if [[ $# != 0 ]]; then
    [[ $# == 1 && $1 == --preview5 ]]
    rev=5
fi
[[ $EUID == 0 && $(hostname) == customos-builder ]]
cd /home/builder/src/CustomOS
stage=$PWD/build/customos
root=$stage/squashfs
src=/home/builder/p4-728df1b/pkgs4
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
exec 9>/home/builder/customos-branding-upgrade.lock
flock -n 9
backup=$stage/INTEGRATED.before-preview$rev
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
if [[ $rev == 5 ]]; then
    check 2~dev1 4~dev2 3~dev1 8~dev1 3~dev1 5~dev1
    src=/home/builder/p5-21ac183/out
else
    check 1~dev1 3~dev1 2~dev1 7~dev1 2~dev1 4~dev1
fi
tmp=$(mktemp -d "$root/tmp/preview$rev.XXXXXXXX")
if [[ $rev == 5 ]]; then
    cat > "$tmp/sums" <<'EOF'
08e163d89e68f9a65a1f1366b7994d901d5a8223de405cd3f7383e44998fcd1b  desktop/customos-desktop-defaults_0.1.7~dev1_all.deb
d843bca287aed41a7a5495c0283575b1fe017f4fc44a9304a437aa916aa47264  runtime/customos-branding-runtime_0.1.10~dev1_all.deb
EOF
else
    install -m644 "$src/SHA256SUMS" "$tmp/sums"
    echo "82eb20d5dc52921203689d33bc6214164b0def2d78030f3bbd2fa5006151d670  $tmp/sums" | sha256sum -c -
fi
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
if [[ $rev == 5 ]]; then
    check 2~dev1 4~dev2 3~dev1 10~dev1 3~dev1 7~dev1
    grep -Fxq 'content-align=center' "$root/etc/lightdm/slick-greeter.conf"
    grep -q 'def change_menu(' "$root/usr/bin/novira-appearance"
    if grep -Eq 'gsettings set org.nemo.desktop (network-icon-visible|volumes-visible) false' "$root/usr/bin/caramos-theme-apply"; then exit 1; fi
else
    check 2~dev1 4~dev2 3~dev1 8~dev1 3~dev1 5~dev1
fi
echo "76dd080ebefce078ef5e1b6e4c6a13fe78322ee437fb4d948fbe2279540de50f  $root/usr/share/caramos-app-center/catalog.json" | sha256sum -c -
test ! -e "$root/usr/share/gnome-background-properties/novira.xml"
test -s "$root/usr/share/gnome-background-properties/novira-vietnam.xml"
python3 custom/app-center/sync_skel.py --rootfs "$root"
python3 custom/desktop/sync_nemo.py --rootfs "$root"
python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$stage/custom/casper"
grep -Fxq customos-branding-ubiquity "$stage/custom/casper/filesystem.manifest-remove"
list=$stage/preview$rev.initrd.list
lsinitramfs "$root/boot/initrd.img-6.14.0-37-generic" > "$list"
grep -Fxq usr/share/plymouth/themes/novira/novira.script "$list"
[[ $(grep -c '^usr/share/plymouth/themes/novira/.*\.png$' "$list") == 365 ]]
mv "$backup" "$stage/INTEGRATED"
echo "NOVIRA_PREVIEW${rev}_STAGE_COMPLETE"
