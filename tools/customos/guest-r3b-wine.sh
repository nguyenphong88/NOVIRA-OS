#!/bin/bash
# Build a tracked, side-by-side WineHQ runtime for the local R3B test only.
set -euo pipefail
[[ $EUID != 0 && $(hostname) == customos-builder && $(cat /sys/block/vda/serial) == NVR29BUILD ]]
[[ $(pwd -P) == /home/builder/p10-r3b-check ]]
export SOURCE_DATE_EPOCH=1797500000
sha256sum -c - <<'SUMS'
a10f5a44f8bc5470310dad60b78f785d6320c25e17911efde52b5712ee1a9259  wine-devel_11.7~noble-1_amd64.deb
a0c11ff581efeb832ce23f00fc134cf805cf492adfebda1c500e1b24221301c4  wine-devel-amd64_11.7~noble-1_amd64.deb
3a42b05e32ec41a1674911a07c63c40eb7dbf1c46f173a800d46e22be0870b56  wine-devel-i386_11.7~noble-1_i386.deb
1a02a4c1ef6020e7c08f37b15d21ac3be70ac80f1fbbffb6a5f2559c46d78cde  novira-windows-bridge_0.1~lab12.20_amd64.deb
SUMS
name=novira-wine-zalo-lab
[[ ! -e $name.deb && ! -e novira-windows-bridge.deb ]]
umask 022
pkg=$(mktemp -d ./wine-package.XXXXXXXX)
prefix="$pkg/opt/novira/wine-11.7"
mkdir -p "$pkg/DEBIAN" "$prefix" "$pkg/usr/share/doc/$name"
for part in wine-devel_11.7~noble-1_amd64.deb wine-devel-amd64_11.7~noble-1_amd64.deb wine-devel-i386_11.7~noble-1_i386.deb; do
    [[ $(dpkg-deb -f "$part" Version) == '11.7~noble-1' ]]
    dpkg-deb -x "$part" "$prefix"
done
[[ -x $prefix/opt/wine-devel/bin/wine && -x $prefix/opt/wine-devel/bin/wineserver ]]
[[ -z $(find "$prefix" -type f -perm /6022 -print -quit) ]]
cp "$prefix/usr/share/doc/wine-devel/copyright" "$pkg/usr/share/doc/$name/"
sha256sum wine-devel*.deb > "$pkg/usr/share/doc/$name/inputs.sha256"
cat > "$pkg/DEBIAN/control" <<EOF
Package: $name
Version: 11.7~noble-1+novira1
Architecture: amd64
Maintainer: NOVIRA Build Agent <novira-agent@localhost>
Depends: wine32:i386, wine64, mesa-vulkan-drivers:i386, fonts-liberation
Installed-Size: $(du -sk "$pkg/opt" | cut -f1)
Description: Private WineHQ Devel runtime for local NOVIRA Bridge trials
 Original packages extracted under /opt/novira without system alternatives.
EOF
dpkg-deb --root-owner-group -Zzstd -z2 -b "$pkg" "$name.deb"
cp novira-windows-bridge_0.1~lab12.20_amd64.deb novira-windows-bridge.deb
sha256sum "$name.deb"
