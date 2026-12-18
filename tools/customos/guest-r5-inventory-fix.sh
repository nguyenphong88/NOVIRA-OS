#!/bin/bash
# Build the optional R5 inventory update without modifying the ISO or its inputs.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID != 0 && $(cat /sys/block/vda/serial) == NVR29BUILD ]]
cd /home/builder/p10-r5-check
export SOURCE_DATE_EPOCH=1797599523
# codex/novira-bridge 52717c1aaa47e31851e1d528a059ee9b975ab347
echo '4c96d4cf68328ba7e26f97e26ec5ee84f7fced3bc041af77af6e85677662805a  appcenter_v1-qa2.py' | sha256sum -c -
base=incoming/novira-bridge-inventory_0.1~qa1_all.deb
echo "37eb49a203c688eeb7424b15b8d584eb1f9795029c0019e78ba39f8e6f24f453  $base" | sha256sum -c -
output=novira-bridge-inventory_0.1~qa2_all.deb
scratch=$(mktemp -d "$PWD/qa2.XXXXXXXX")
pkg=$scratch/inventory
install -d "$pkg"
dpkg-deb --control "$base" "$pkg/DEBIAN"
grep -Fx 'Version: 0.1~qa1' "$pkg/DEBIAN/control"
sed -i 's/^Version: 0.1~qa1$/Version: 0.1~qa2/' "$pkg/DEBIAN/control"
install -Dm755 appcenter_v1-qa2.py "$pkg/usr/bin/novira-bridge-inventory"
dpkg-deb --root-owner-group --build "$pkg" "$scratch/$output"
if [[ -e $output ]]; then cmp "$scratch/$output" "$output"; else ln "$scratch/$output" "$output"; fi
dpkg-deb -I "$output"
dpkg-deb -c "$output"
sha256sum "$output"
