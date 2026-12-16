#!/bin/bash
# Run only inside sudo unshare --mount --net --propagation private on the project builder.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
[[ $1 == qa || $1 == iso ]]
src=/home/builder/p7-check
repo=/home/builder/src/CustomOS
base=$repo/build/customos
root=$base/squashfs
cd "$src"
scratch=$(mktemp -d /tmp/novira7.XXXXXXXX)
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
mkdir "$root/tmp/novira7"
cp ../p7-lf/out/*/*.deb out/ui/*.deb "$root/tmp/novira7/"
(cd "$root/tmp/novira7";sha256sum -c - <<'EOF'
1399ad7c1c0244a113567fb83b5a88fc33c4bd02f79365d8d2ac167791b47122  customos-desktop-defaults_0.1.9~dev1_all.deb
b936a458077099296b375220391ba2d8c8173f8b7a48d9ecdefe9704a4db556a  customos-branding-live_0.1.6~dev1_all.deb
823791b8a723b6acc05384744d051c42d78f328ab2e086031b92f9aec05bfdde  customos-branding-runtime_0.1.11~dev1_all.deb
ae05020365f2f019c3603c4f3837f7f2a6f9cfdf96345f16597bab6c4afc0de1  customos-app-center-ui_0.1.6~dev1_all.deb
EOF
[[ $(ls *.deb|wc -l) == 4 ]])
mount -t tmpfs -o size=1m tmpfs "$root/dev"
for d in null zero random urandom; do touch "$root/dev/$d";mount --bind "/dev/$d" "$root/dev/$d";done
mount -t proc proc "$root/proc"
chroot "$root" bash -ec 'dpkg -i /tmp/novira7/*.deb; dpkg --audit >/tmp/audit; cat /tmp/audit;test ! -s /tmp/audit'
if [[ $1 == iso ]];then
    umount "$root/proc"
    umount -R "$root/dev"
    bash tools/customos/guest-custom-repack.sh NOVIRA-0.1-preview7-cinnamon-amd64.iso
else
    python3 custom/branding/stage_labels.py "$root"
    for component in localization lab-removal drivers; do python3 "custom/$component/stage.py" --rootfs "$root";done
    python3 custom/app-center/sync_skel.py --rootfs "$root"
    dpkg-deb -x xvfb*.deb "$root"
    cp qa7.py "$root/tmp/"
    chroot "$root" bash -eu <<'EOF'
locale -a |grep -E 'vi_VN|en_US'
useradd -m -s /bin/bash qa7
Xvfb :78 -screen 0 1280x720x24 -nolisten tcp &
pid=$!
trap 'kill "$pid" || true' EXIT
export DISPLAY=:78 XDG_CURRENT_DESKTOP=X-Cinnamon
for lang in en_US vi_VN en_US;do
    runuser -u qa7 -- env LANG=$lang.UTF-8 LANGUAGE=$lang dbus-run-session -- python3 -B /tmp/qa7.py
done
EOF
fi
)
