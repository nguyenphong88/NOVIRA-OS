#!/bin/bash
# Copy the verified baseline to a separate native Linux custom build tree.
set -euo pipefail
if [[ ${1:-} == --help ]]; then
    echo 'sudo bash guest-custom-stage.sh /home/builder/src/CustomOS'
    exit 0
fi
[[ $EUID == 0 ]] || { echo 'Run only as root inside the project Linux build guest' >&2; exit 1; }
source_root=/home/builder/src/CaramOS
checkout=$(realpath -e "${1:?CustomOS native checkout required}")
[[ $checkout == /home/builder/src/CustomOS ]] || { echo 'Unexpected custom checkout' >&2; exit 1; }
[[ $(git -c safe.directory="$source_root" -C "$source_root" rev-parse HEAD) == 0da43babd28467a667dfd05e55ad8fff3ac862c6 ]]
[[ -z $(git -c safe.directory="$source_root" -C "$source_root" status --porcelain --untracked-files=no --ignore-submodules=all) ]]
[[ -d $source_root/build/squashfs/var/lib/dpkg && -d $source_root/build/custom/casper ]]
target=$checkout/build/customos
[[ ! -e $target ]] || { echo 'Existing stage preserved; inspect before reusing' >&2; exit 1; }
[[ $(df --output=avail -B1 "$checkout" | tail -1) -gt 20000000000 ]] || { echo 'Less than20GB free' >&2; exit 1; }
mkdir -p "$target/squashfs" "$target/custom"
# Preserve symlinks, permissions, hardlinks and numeric ownership, never copy host checkout.
rsync -aH --numeric-ids --exclude='/proc/*' --exclude='/sys/*' --exclude='/dev/*' --exclude='/run/*' \
    "$source_root/build/squashfs/" "$target/squashfs/"
rsync -aH --numeric-ids --exclude='/casper/filesystem.squashfs' \
    "$source_root/build/custom/" "$target/custom/"
cmp "$source_root/build/squashfs/var/lib/dpkg/status" "$target/squashfs/var/lib/dpkg/status"
cmp "$source_root/build/custom/casper/filesystem.manifest-remove" "$target/custom/casper/filesystem.manifest-remove"
printf '%s\n' 'STAGED: baseline unchanged; no CustomOS package installed yet'
