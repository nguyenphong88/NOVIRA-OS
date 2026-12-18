#!/bin/bash
# Run only inside sudo unshare --mount --net --propagation private on the project builder.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
[[ $1 == iso || $1 == smoke ]]
[[ $(cat /sys/block/vda/serial) == NVR29BUILD ]]
src=/home/builder/p10-check
revision=${2:-r2}
[[ $revision == r2 || $revision == r3 || $revision == r3b || $revision == r4 || $revision == r5 ]]
if [[ $revision != r2 ]]; then src=/home/builder/p10-$revision-check; fi
p9=/home/builder/p9-check
repo=/home/builder/src/CustomOS
base=$repo/build/customos
root=$base/squashfs
cd "$src"
# Both revisions use the same repack workspace and the same P9 runtime.
exec 9>/home/builder/p10-check/runtime.lock
flock -n 9
[[ $(<"$p9/runtime.ready") == a52fb584de44af00c9d626ddeed679b4e5a1c820c2d3bcc6521b76297b08a8c5 ]]
[[ $(df -Pk . | awk 'END{print $4}') -gt 11500000 ]]
scratch=$(mktemp -d "$src/stage.XXXXXXXX")
echo "Disposable stage $scratch"
(
for dir in squashfs custom; do
    mkdir "$scratch/$dir"{,-work,-view}
    lower=$base/$dir
    if [[ $dir == squashfs ]];then lower=$p9/runtime/upper:$lower;fi
    mount -t overlay overlay -o "lowerdir=$lower,upperdir=$scratch/$dir,workdir=$scratch/$dir-work" "$scratch/$dir-view"
    mount --bind "$scratch/$dir-view" "$base/$dir"
    [[ $(findmnt -no FSTYPE "$base/$dir") == overlay ]]
done
mount --bind "$src/custom" "$repo/custom"
mkdir "$scratch/agent"
dpkg-deb -x novira-windows-bridge.deb "$scratch/agent"
mkdir "$root/tmp/novira10"
cp novira-windows-bridge.deb ../p7-lf/out/*/customos-branding-runtime_*.deb novira-device-manager_0.1~lab1_all.deb ../novira-windows-transfer-lab1.deb "$root/tmp/novira10/"
if [[ $revision == r4 || $revision == r5 ]]; then
    cp live7b/*.deb incoming/customos-*.deb incoming/novira-login_*.deb mesa-vulkan-drivers_*_i386.deb novira-wine-zalo-lab.deb "$root/tmp/novira10/"
    if [[ $revision == r5 ]]; then
        cp incoming/novira-bridge-inventory_0.1~qa1_all.deb "$root/tmp/novira10/"
    fi
elif [[ $revision != r2 ]]; then
    cp live7b/*.deb scaled/*.deb app/*.deb mesa-vulkan-drivers_*_i386.deb "$root/tmp/novira10/"
    if [[ $revision == r3b ]]; then
        cp novira-wine-zalo-lab.deb "$root/tmp/novira10/"
    fi
else
    cp ../p7-lf/out/*/customos-branding-live_*.deb ../p7-check/out/ui/*.deb "$p9"/out/uhd/*.deb "$root/tmp/novira10/"
fi
(cd "$root/tmp/novira10"
sha256sum -c - <<'EOF'
df84f3c9690d0624f9c39a8fbdfa389771191ed1d00abf1b9c3f8da9877d9432  novira-device-manager_0.1~lab1_all.deb
1fbd5774255fead9903b20fd07fc9f46ab13f1bb0bed3dbd0fc53617fffe5d4e  novira-windows-transfer-lab1.deb
823791b8a723b6acc05384744d051c42d78f328ab2e086031b92f9aec05bfdde  customos-branding-runtime_0.1.11~dev1_all.deb
EOF
if [[ $revision == r4 || $revision == r5 ]]; then
    sha256sum -c - <<'EOF'
6365a2127e3ba092746bfba0c8dd0db64b06790d26da3ca494ff56f372e70b6c  customos-branding-live_0.1.7~dev1_all.deb
1c2bd57e3be26b1f0909274d65a445e8ff49ef6637dfad220dfae181775df056  mesa-vulkan-drivers_25.2.8-0ubuntu0.24.04.5_i386.deb
57c3fc26a2696b45d0ea832103471d35b4573a493e4a936ba6c943c015149555  novira-windows-bridge.deb
735e4f28c2e7a42e035002fbf908951c4739fe2fb775d7526e679573ff229587  novira-wine-zalo-lab.deb
45421a4757e1430f666b9d0a55d51fc0be9d59fea44e9b0b998e8b0fa7a81688  customos-app-catalog_0.1.4~dev1_all.deb
b5350aab60e1bcf8a4c9563c4fc5810d4d53642d5220c022dd176d4e709f62bc  customos-desktop-defaults_0.1.12~dev1_all.deb
79f08b577b7da06165a2b80f52c41d9325ce6f9937bf41cf6346dd901b190506  customos-update-isolation_0.1.2~dev1_all.deb
9f871a3d21698084a00b30eb31c4fb01fa49b58006b70139a28e9228a84478ff  novira-login_0.1~qa2_amd64.deb
EOF
    if [[ $revision == r5 ]]; then
        sha256sum -c - <<'EOF'
086ee068922540626354f8648710e7376d1acdeaa9d736c83702db7561755550  customos-app-center-ui_0.1.9~dev1_all.deb
37eb49a203c688eeb7424b15b8d584eb1f9795029c0019e78ba39f8e6f24f453  novira-bridge-inventory_0.1~qa1_all.deb
EOF
        [[ $(ls *.deb|wc -l) == 13 ]]
    else
        echo 'fd70731b1480daab52a384b47790c1626b754025a7031c361db316d4c5e07a52  customos-app-center-ui_0.1.8~dev1_all.deb' | sha256sum -c -
        [[ $(ls *.deb|wc -l) == 12 ]]
    fi
elif [[ $revision != r2 ]]; then
    sha256sum -c - <<'EOF'
6365a2127e3ba092746bfba0c8dd0db64b06790d26da3ca494ff56f372e70b6c  customos-branding-live_0.1.7~dev1_all.deb
0b7129b4e0a62e0ea805609efbe43c1185a8c62c32333b6dd57dd1be3491826d  customos-desktop-defaults_0.1.11~dev1_all.deb
922cbc7c4141aff9fa0b7bac3e364ffd22b00084b79beb6fb917fe92bfcf9578  customos-app-center-ui_0.1.7~dev1_all.deb
1c2bd57e3be26b1f0909274d65a445e8ff49ef6637dfad220dfae181775df056  mesa-vulkan-drivers_25.2.8-0ubuntu0.24.04.5_i386.deb
EOF
    if [[ $revision == r3b ]]; then
        sha256sum -c - <<'EOF'
1a02a4c1ef6020e7c08f37b15d21ac3be70ac80f1fbbffb6a5f2559c46d78cde  novira-windows-bridge.deb
735e4f28c2e7a42e035002fbf908951c4739fe2fb775d7526e679573ff229587  novira-wine-zalo-lab.deb
EOF
        [[ $(ls *.deb|wc -l) == 9 ]]
    else
        echo '17669d7ab6b17122903d606e02f44eafee3d570c600a34727c992c0edb3972ed  novira-windows-bridge.deb' | sha256sum -c -
        [[ $(ls *.deb|wc -l) == 8 ]]
    fi
else
    sha256sum -c - <<'EOF'
b936a458077099296b375220391ba2d8c8173f8b7a48d9ecdefe9704a4db556a  customos-branding-live_0.1.6~dev1_all.deb
a1f49c554baddbd6ff3418f405668169ed5c5c0cc986accfda50cbff85143864  novira-windows-bridge.deb
664b50de4799f8e12589b9229aebcb3c0715b317022f9a2462c8bf642cad479c  customos-desktop-defaults_0.1.10~dev1_all.deb
ae05020365f2f019c3603c4f3837f7f2a6f9cfdf96345f16597bab6c4afc0de1  customos-app-center-ui_0.1.6~dev1_all.deb
EOF
    [[ $(ls *.deb|wc -l) == 7 ]]
fi)
mount -t tmpfs -o size=1m tmpfs "$root/dev"
for d in null zero random urandom; do touch "$root/dev/$d";mount --bind "/dev/$d" "$root/dev/$d";done
mount -t proc proc "$root/proc"
test ! -e "$root/usr/sbin/policy-rc.d"
chroot "$root" bash -ec 'dpkg -i /tmp/novira10/*.deb; dpkg --audit >/tmp/audit; cat /tmp/audit;test ! -s /tmp/audit'
if [[ $revision == r4 || $revision == r5 ]]; then
    # Exercise both routing paths with echo in place of launching the greeter.
    sed 's/^ *exec /exit_with_path /' "$root/usr/lib/novira/start-greeter" > "$scratch/probe"
    { echo 'exit_with_path() { echo "$1"; exit 0; }'; cat "$scratch/probe"; } | chroot "$root" /bin/sh | grep -Fx /usr/lib/novira/novira-slick
    { echo 'exit_with_path() { echo "$1"; exit 0; }'; sed 's/^base=.*/base=unreviewed/' "$scratch/probe"; } | chroot "$root" /bin/sh | grep -Fx /usr/sbin/slick-greeter
    test -x "$root/usr/sbin/slick-greeter"
fi
for f in usr/bin/novira-windows-bridge usr/bin/novira-bridge-associations usr/lib/novira-windows-bridge/{native_icon,runtime_catalog,office_bundle}.py usr/share/applications/novira-{windows-bridge,bridge-settings}.desktop;do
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
export NOVIRA_BACKUP_DIR="$scratch/boot"
iso=NOVIRA-0.1-preview10-$revision-cinnamon-amd64.iso
if [[ $1 == smoke ]];then
    bash guest-custom-repack.sh "$iso" smoke
    if [[ $revision != r2 ]]; then
        python3 custom/localization/stage.py --verify-wordcraft --rootfs "$root"
    fi
    sha256sum guest-p10.sh guest-p9-smoke.sh "$p9/runtime.ready" *.deb guest-custom-repack.sh > "$scratch/smoke.ready"
    if [[ $revision == r5 ]]; then
        sha256sum qa-r5-windows.py guest-p10-media.sh incoming/*.deb >> "$scratch/smoke.ready"
    fi
    find custom -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum >> "$scratch/smoke.ready"
    mv "$scratch/smoke.ready" smoke.ready
    exit
fi
sha256sum --quiet -c smoke.ready
bash guest-custom-repack.sh "$iso"
mkdir "$src/meta"
cp "$base/custom/casper"/filesystem.manifest{,-remove} "$src/meta/"
)
