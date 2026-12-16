#!/bin/bash
# Run only inside sudo unshare --mount --net --propagation private on the project builder.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
[[ $1 == iso || $1 == smoke ]]
src=/home/builder/p9-check
repo=/home/builder/src/CustomOS
base=$repo/build/customos
root=$base/squashfs
cd "$src"
exec 9>runtime.lock
flock -n 9
[[ $(<runtime.ready) == a52fb584de44af00c9d626ddeed679b4e5a1c820c2d3bcc6521b76297b08a8c5 ]]
[[ $(df -Pk . | awk 'END{print $4}') -gt 11500000 ]]
scratch=$(mktemp -d "$src/stage.XXXXXXXX")
echo "Disposable stage $scratch"
(
for dir in squashfs custom; do
    mkdir "$scratch/$dir"{,-work,-view}
    lower=$base/$dir
    if [[ $dir == squashfs ]];then lower=$src/runtime/upper:$lower;fi
    mount -t overlay overlay -o "lowerdir=$lower,upperdir=$scratch/$dir,workdir=$scratch/$dir-work" "$scratch/$dir-view"
    mount --bind "$scratch/$dir-view" "$base/$dir"
    [[ $(findmnt -no FSTYPE "$base/$dir") == overlay ]]
done
mount --bind "$src/custom" "$repo/custom"
mkdir "$scratch/agent"
dpkg-deb -x novira-windows-bridge.deb "$scratch/agent"
mkdir "$root/tmp/novira9"
cp novira-windows-bridge.deb ../p7-lf/out/*/customos-branding-*.deb ../p7-check/out/ui/*.deb out/uhd/*.deb ../novira-windows-transfer-lab1.deb "$root/tmp/novira9/"
(cd "$root/tmp/novira9";sha256sum -c - <<'EOF'
6900114d8b624f9a33ae99beb892d3f630ebb1124df76818ca5b1599f5061c46  novira-windows-bridge.deb
664b50de4799f8e12589b9229aebcb3c0715b317022f9a2462c8bf642cad479c  customos-desktop-defaults_0.1.10~dev1_all.deb
1fbd5774255fead9903b20fd07fc9f46ab13f1bb0bed3dbd0fc53617fffe5d4e  novira-windows-transfer-lab1.deb
b936a458077099296b375220391ba2d8c8173f8b7a48d9ecdefe9704a4db556a  customos-branding-live_0.1.6~dev1_all.deb
823791b8a723b6acc05384744d051c42d78f328ab2e086031b92f9aec05bfdde  customos-branding-runtime_0.1.11~dev1_all.deb
ae05020365f2f019c3603c4f3837f7f2a6f9cfdf96345f16597bab6c4afc0de1  customos-app-center-ui_0.1.6~dev1_all.deb
EOF
[[ $(ls *.deb|wc -l) == 6 ]])
mount -t tmpfs -o size=1m tmpfs "$root/dev"
for d in null zero random urandom; do touch "$root/dev/$d";mount --bind "/dev/$d" "$root/dev/$d";done
mount -t proc proc "$root/proc"
test ! -e "$root/usr/sbin/policy-rc.d"
chroot "$root" bash -ec 'dpkg -i /tmp/novira9/*.deb; dpkg --audit >/tmp/audit; cat /tmp/audit;test ! -s /tmp/audit'
for f in usr/bin/novira-windows-bridge usr/bin/novira-bridge-associations usr/lib/novira-windows-bridge/{native_icon,runtime_catalog}.py usr/share/applications/novira-{windows-bridge,bridge-settings}.desktop;do
    cmp "$root/$f" "$scratch/agent/$f"
    [[ $(stat -c '%u:%g' "$root/$f") == 0:0 && -z $(find "$root/$f" -perm /022) ]]
done
[[ $(stat -c %a "$root/usr/share/applications/novira-windows-bridge.desktop") == 644 ]]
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
if [[ $1 == smoke ]];then
    python3 "$repo/custom/app-center/sync_skel.py" --rootfs "$root"
    python3 custom/windows-bridge/preview9.py "$root"
    python3 custom/build-metadata/manifest.py --rootfs "$root" --casper "$base/custom/casper"
    python3 custom/windows-bridge/check_iso.py "$base/custom/casper" preview9
    bash guest-p9-smoke.sh "$root"
    sha256sum guest-p9.sh guest-p9-smoke.sh runtime.ready novira-windows-bridge.deb custom/windows-bridge/preview9.py guest-custom-repack.sh > smoke.ready
    exit
fi
sha256sum -c smoke.ready
bash guest-custom-repack.sh NOVIRA-0.1-preview9-cinnamon-amd64.iso
mkdir "$src/meta"
cp "$base/custom/casper"/filesystem.manifest{,-remove} "$src/meta/"
)
