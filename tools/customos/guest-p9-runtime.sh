#!/bin/bash
# Disposable OverlayFS upper kept on the builder so a failed repack never repeats APT.
set -euo pipefail
export LC_ALL=C
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net pid; do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]]; done
cd /home/builder/p9-check
base=/home/builder/src/CustomOS/build/customos
[[ -f $base/INTEGRATED && $(realpath -e "$base") == "$base" ]]
[[ $1 == plan || $1 == apply ]]
[[ ! -e runtime && ! -e runtime.ready ]]
exec 9>runtime.lock
flock -n 9
sha256sum -c - <<'EOF'
cdac2d81f99fab922f4bb40bc142da7025481d1a2ccc0b43bab6eb15782905b8  ../p7-check/customos-packages-bridge32.iso
dfd409b46395d73ff200383d4a5311b9b987b29ea9dd8190863c4f87d70a8df9  customos-packages-gl32.iso
779f1dbe327699333108cddeab5f84d73c65b55c52fb413f682c050d59f96e51  customos-packages-egl32.iso
cfe52ced32f90477e7d4d99e6cd780cf7e99a4bb9217a6a8fa85500e64ede2ea  custom/windows-bridge/novira-windows-bridge.deb
EOF
if [[ $1 == plan ]]; then
    area=$(mktemp -d "$PWD/simulate.XXXXXXXX")
else
    [[ ${2:-} =~ ^[a-f0-9]{64}$ && $(df -Pk .|awk 'END{print $4}') -gt 14500000 ]]
    area=$PWD/runtime
    mkdir -m700 "$area"
fi
r=$area/view
mkdir "$r" "$area/upper" "$area/work"
mount -t overlay overlay -o "lowerdir=$base/squashfs,upperdir=$area/upper,workdir=$area/work" "$r"
trap 'umount -R "$r"' EXIT
mount -t tmpfs -o size=1G tmpfs "$r/tmp"
mount -t tmpfs -o size=64M tmpfs "$r/run"
mount -t tmpfs -o size=4M tmpfs "$r/dev"
for d in null zero random urandom; do touch "$r/dev/$d";mount --bind "/dev/$d" "$r/dev/$d";done
mkdir "$r/dev/pts"
mount -t devpts -o newinstance devpts "$r/dev/pts"
mount -t proc proc "$r/proc"
for kind in bridge32 gl32 egl32;do
    file=customos-packages-$kind.iso
    if [[ $kind == bridge32 ]];then file=../p7-check/$file;fi
    dest=$r/tmp/$kind
    mkdir "$dest"
    mount -o loop,ro,nodev,nosuid,noexec "$file" "$dest"
    (cd "$dest"; sha256sum -c --strict SHA256SUMS > "$area/$kind.check")
done
[[ $(grep -c ': OK$' "$area/bridge32.check") == 249 && $(grep -c ': OK$' "$area/gl32.check") == 40 && $(grep -c ': OK$' "$area/egl32.check") == 3 ]]
install -m644 custom/windows-bridge/novira-windows-bridge.deb "$r/tmp/"
[[ ! -e $r/usr/sbin/policy-rc.d && ! -L $r/usr/sbin/policy-rc.d ]]
printf '#!/bin/sh\nexit 101\n' > "$r/usr/sbin/policy-rc.d"
chmod 755 "$r/usr/sbin/policy-rc.d"
cat > "$r/tmp/transaction" <<'INNER'
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
dpkg --add-architecture i386
files=(/tmp/novira-windows-bridge.deb)
for f in /tmp/{bridge32,gl32,egl32}/*.deb;do
    if [[ ${f##*/} != novira-windows-bridge.deb ]];then files+=("$f");fi
done
[[ ${#files[@]} == 292 ]]
args=(--no-remove --no-install-recommends -o Dir::Etc::sourceparts=- -o Dir::Etc::sourcelist=/dev/null install "${files[@]}")
apt-get -s "${args[@]}" > /tmp/apt.plan
grep -E 'upgraded,|^Inst (wine|novira-windows|libwine|libvulkan1:i386|libgl1:i386)' /tmp/apt.plan
sha256sum /tmp/apt.plan
[[ $(grep -c '^Inst ' /tmp/apt.plan) == 292 && $(grep -c '^Inst .*local-deb' /tmp/apt.plan) == 292 ]]
if [[ $1 == apply ]];then
    echo "$2  /tmp/apt.plan" | sha256sum -c -
    apt-get -y -o Dpkg::Options::=--force-confold "${args[@]}"
    dpkg --audit >/tmp/check
    cat /tmp/check
    test ! -s /tmp/check
    dpkg-query -W novira-windows-bridge wine wine32:i386 wine64 libgl1:i386 libegl1:i386 libvulkan1:i386
    test -x /usr/bin/wine
fi
INNER
rc=0
chroot "$r" /bin/bash /tmp/transaction "$@" || rc=$?
if [[ -f $r/tmp/apt.plan ]];then cp "$r/tmp/apt.plan" "$area/apt.plan";fi
rm -- "$r/usr/sbin/policy-rc.d"
[[ $rc == 0 ]] || exit "$rc"
umount -R "$r"
trap - EXIT
echo "$area"
if [[ $1 == apply ]];then echo "$2" >runtime.ready;fi
