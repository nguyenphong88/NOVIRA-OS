#!/bin/bash
# Run only inside sudo unshare --mount --net --propagation private on the project builder.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
[[ $1 == iso ]]
src=/home/builder/p8-check
repo=/home/builder/src/CustomOS
base=$repo/build/customos
root=$base/squashfs
cd "$src"
scratch=$(mktemp -d /tmp/novira8.XXXXXXXX)
trap 'rmdir "$scratch"' EXIT
(
mount -t tmpfs -o size=5G,mode=0700 tmpfs "$scratch"
trap 'cd /; umount -R "$scratch"' EXIT
for dir in squashfs custom; do
    mkdir "$scratch/$dir"{,-work,-view}
    mount -t overlay overlay -o "lowerdir=$base/$dir,upperdir=$scratch/$dir,workdir=$scratch/$dir-work" "$scratch/$dir-view"
    mount --bind "$scratch/$dir-view" "$base/$dir"
    [[ $(findmnt -no FSTYPE "$base/$dir") == overlay ]]
done
mount --bind "$src/custom" "$repo/custom"
mkdir "$root/tmp/novira8"
cp ../p7-lf/out/*/customos-branding-*.deb ../p7-check/out/ui/*.deb out/uhd/*.deb ../novira-windows-transfer-lab1.deb "$root/tmp/novira8/"
(cd "$root/tmp/novira8";sha256sum -c - <<'EOF'
aeec692aaa9435252b2f2ef7c7eb89ea6a313790d06a942570308a8f7a6023e3  customos-desktop-defaults_0.1.9~dev2_all.deb
1fbd5774255fead9903b20fd07fc9f46ab13f1bb0bed3dbd0fc53617fffe5d4e  novira-windows-transfer-lab1.deb
b936a458077099296b375220391ba2d8c8173f8b7a48d9ecdefe9704a4db556a  customos-branding-live_0.1.6~dev1_all.deb
823791b8a723b6acc05384744d051c42d78f328ab2e086031b92f9aec05bfdde  customos-branding-runtime_0.1.11~dev1_all.deb
ae05020365f2f019c3603c4f3837f7f2a6f9cfdf96345f16597bab6c4afc0de1  customos-app-center-ui_0.1.6~dev1_all.deb
EOF
[[ $(ls *.deb|wc -l) == 5 ]])
mount -t tmpfs -o size=1m tmpfs "$root/dev"
for d in null zero random urandom; do touch "$root/dev/$d";mount --bind "/dev/$d" "$root/dev/$d";done
mount -t proc proc "$root/proc"
chroot "$root" bash -ec 'dpkg -i /tmp/novira8/*.deb; dpkg --audit >/tmp/audit; cat /tmp/audit;test ! -s /tmp/audit'
umount "$root/proc"
umount -R "$root/dev"
(cd "$root/usr/share/novira/landscapes" && sha256sum -c "$src/custom/desktop/landscapes.sha256")
apps=$root/usr/share/applications
old=$apps/caramos-windows-transfer.desktop
grep -Fx 'Exec=caramos-windows-transfer' "$old"
grep -Fx 'Exec=novira-windows-transfer' "$apps/novira-windows-transfer.desktop"
test -x "$root/usr/bin/novira-windows-transfer"
test ! -L "$old"
sed -i '/^\[Desktop Entry\]$/a Hidden=true' "$old"
grep -F 'x11-randr-fractional-scaling' "$root/usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py"
bash tools/customos/guest-custom-repack.sh NOVIRA-0.1-preview8-cinnamon-amd64.iso
mkdir "$src/meta"
cp "$base/custom/casper"/filesystem.manifest{,-remove} "$src/meta/"
)
