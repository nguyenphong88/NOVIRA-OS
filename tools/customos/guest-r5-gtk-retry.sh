#!/bin/bash
# Diagnostic only. Reuse a failed smoke layer as a read-only lower directory.
# No smoke.ready is written here. The complete smoke run remains mandatory.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(cat /sys/block/vda/serial) == NVR29BUILD ]]
for ns in mnt net; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
cd /home/builder/p10-r5-check
exec 9>/home/builder/p10-check/runtime.lock
flock -n 9
[[ $1 =~ ^stage\.[[:alnum:]]{8}$ && $(realpath -e "$1/squashfs") == "$PWD/$1/squashfs" ]]
[[ -f $1/squashfs/tmp/novira-r5-gtk.py && ! -e smoke.ready ]]
scratch=$(mktemp -d "$PWD/gtk.XXXXXXXX")
r=/home/builder/src/CustomOS/build/customos/squashfs
mkdir "$scratch"/{upper,work,view}
mount -t overlay overlay -o "lowerdir=$PWD/$1/squashfs:/home/builder/p9-check/runtime/upper:$r,upperdir=$scratch/upper,workdir=$scratch/work" "$scratch/view"
mount --bind "$scratch/view" "$r"
[[ $(findmnt -no FSTYPE "$r") == overlay ]]
install -m644 qa-r5-windows.py "$r/tmp/novira-r5-gtk.py"
mount -t tmpfs -o size=2m tmpfs "$r/dev"
for d in null zero random urandom; do touch "$r/dev/$d"; mount --bind "/dev/$d" "$r/dev/$d"; done
mount -t proc proc "$r/proc"
chroot "$r" bash -eu <<'CHROOT'
cd /tmp
Xvfb :79 -screen 0 1280x720x24 -nolisten tcp &
pid=$!
trap 'kill "$pid" || true;wait "$pid" || true' EXIT
timeout 240s runuser -u noviraqa -- env -i HOME=/home/noviraqa USER=noviraqa LOGNAME=noviraqa \
    PATH=/usr/local/bin:/usr/bin:/bin LANG=vi_VN.UTF-8 LANGUAGE=vi_VN DISPLAY=:79 GSK_RENDERER=cairo \
    XDG_CURRENT_DESKTOP=X-Cinnamon dbus-run-session -- python3 -IB /tmp/novira-r5-gtk.py
CHROOT
