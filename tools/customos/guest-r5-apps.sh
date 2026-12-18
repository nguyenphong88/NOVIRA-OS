#!/bin/bash
# Use only reviewed local inputs, with no package installation on the host.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID != 0 && $(cat /sys/block/vda/serial) == NVR29BUILD ]]
cd /home/builder/p10-r5-check
export SOURCE_DATE_EPOCH=1797599523
export CUSTOMOS_UPSTREAM_APP_CENTER=$PWD/packages/caramos-app-center
python3 -B -m unittest discover -s custom/app-center/tests -p 'test_bridge_client.py' -v
python3 -B -m unittest discover -s custom/app-center/tests -p 'test_ui_policy.py'
python3 -B -m unittest discover -s custom/windows-bridge -p test_check_iso.py
python3 -B -m unittest discover -s custom/apt-isolation
echo '7c7e45d428af68c85d465f64ae319c37c68ec682052c27df1a092243e7f510c1  appcenter_v1.py' | sha256sum -c -
scratch=$(mktemp -d "$PWD/apps.XXXXXXXX")
python3 -B custom/app-center/build_ui.py --upstream "$CUSTOMOS_UPSTREAM_APP_CENTER" --output "$scratch/ui"
pkg=$scratch/inventory
install -Dm755 appcenter_v1.py "$pkg/usr/bin/novira-bridge-inventory"
install -d "$pkg/DEBIAN"
cat > "$pkg/DEBIAN/control" <<'DEB'
Package: novira-bridge-inventory
Version: 0.1~qa1
Architecture: all
Maintainer: NOVIRA <novira@localhost>
Depends: python3, novira-windows-bridge (>= 0.1~lab12.21)
Description: Read-only Windows app inventory for NOVIRA App Center
 Reads the current account's Bridge installations without starting Wine.
DEB
dpkg-deb --root-owner-group --build "$pkg" "$scratch/novira-bridge-inventory_0.1~qa1_all.deb"
for deb in "$scratch"/ui/*.deb "$scratch"/*.deb; do
    target=incoming/${deb##*/}
    if [[ -e $target ]]; then cmp "$deb" "$target"; else install -m644 "$deb" "$target"; fi
    sha256sum "$target"
done
