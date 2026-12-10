#!/bin/bash
# Offline integration into the isolated copied rootfs, never the baseline.
set -euo pipefail
if [[ ${1:-} == --help ]]; then
    echo 'sudo bash guest-custom-integrate.sh (project builder only; packages require SHA256SUMS)'
    exit 0
fi
[[ $EUID == 0 ]]
checkout=/home/builder/src/CustomOS
stage=$checkout/build/customos
root=$stage/squashfs
packages=/home/builder/customos-packages
[[ $(realpath -e "$root") == /home/builder/src/CustomOS/build/customos/squashfs ]]
[[ -s $root/var/lib/dpkg/status && -f $packages/SHA256SUMS ]]
[[ ! -e $stage/INTEGRATED && ! -e $root/tmp/customos-stage-packages ]]
cd "$packages"
sha256sum -c SHA256SUMS
mapfile -t names < <(sed -n 's/^[a-f0-9]\{64\}  \(customos-[a-z0-9_.~+-]*\.deb\)$/\1/p' SHA256SUMS)
[[ ${#names[@]} == 8 && $(wc -l < SHA256SUMS) == 8 ]]
mkdir "$root/tmp/customos-stage-packages"
cp -- SHA256SUMS "${names[@]}" "$root/tmp/customos-stage-packages/"
mounts=()
cleanup() {
    local index
    for ((index=${#mounts[@]}-1;index>=0;index--)); do umount "${mounts[index]}"; done
}
trap cleanup EXIT
for path in dev proc; do
    ! mountpoint -q "$root/$path"
done
mount --bind /dev "$root/dev"; mounts+=("$root/dev")
mount -t proc proc "$root/proc"; mounts+=("$root/proc")
chroot "$root" /usr/bin/env DEBIAN_FRONTEND=noninteractive /bin/sh -c \
    'cd /tmp/customos-stage-packages && sha256sum -c SHA256SUMS && dpkg -i ./*.deb && dpkg --audit'
# These two packages belong only to Live. Policy/data/desktop/UI remain installed.
policy=$stage/custom/casper/filesystem.manifest-remove
cp -- "$policy" "$stage/manifest-remove.before-customos"
for name in customos-installer customos-branding-ubiquity; do
    grep -qxF "$name" "$policy" || printf '%s\n' "$name" >> "$policy"
done
python3 "$checkout/custom/build-metadata/manifest.py" --rootfs "$root" --casper "$stage/custom/casper"
for name in SHA256SUMS "${names[@]}"; do rm -- "$root/tmp/customos-stage-packages/$name"; done
rmdir "$root/tmp/customos-stage-packages"
printf '%s\n' 'Offline development packages integrated; not release accepted' > "$stage/INTEGRATED"
echo INTEGRATION_COMPLETE
