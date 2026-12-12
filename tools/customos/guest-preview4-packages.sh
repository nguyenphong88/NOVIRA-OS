#!/bin/bash
# Build and check the post-Preview 3 packages outside the remaster tree.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID != 0 && $# == 2 ]]
out=$(realpath -m "$1")
uhd=$(realpath -e "$2")
[[ ! -e $out && $out == "$HOME/"* ]]
base=$HOME/src/CaramOS
export CUSTOMOS_BRANDING_ROOTFS=$base/build/squashfs
export CUSTOMOS_BRANDING_ISOTREE=$base/build/custom
export CUSTOMOS_TEST_SCHEMAS=$CUSTOMOS_BRANDING_ROOTFS/usr/share/glib-2.0/schemas
export CUSTOMOS_TEST_DCONF=/usr/bin/dconf
export CUSTOMOS_UPSTREAM_APP_CENTER=$base/packages/caramos-app-center
export CUSTOMOS_BRANDING_UPSTREAM=$PWD
export PYTHONPATH=$CUSTOMOS_BRANDING_ROOTFS/usr/lib/python3/dist-packages
[[ -d $CUSTOMOS_TEST_SCHEMAS && -d $CUSTOMOS_BRANDING_ISOTREE && -d $CUSTOMOS_UPSTREAM_APP_CENTER ]]
mkdir "$out"
unset NOVIRA_UHD_DIR
export NOVIRA_TEST_UHD_DIR=$uhd
for area in desktop app-center branding; do
    python3 -m unittest discover -v -s custom/$area/tests
done
export NOVIRA_UHD_DIR=$uhd
(cd "$uhd" && sha256sum -c "$OLDPWD/custom/desktop/landscapes.sha256")
mkdir "$out/brand"
cp -a custom/branding "$out/brand/source"
(cd "$out/brand/source" && DEB_BUILD_OPTIONS=nocheck dpkg-buildpackage -b -us -uc)
test ! -e "$out/brand/source/debian/customos-branding/usr/share/gnome-background-properties/novira.xml"
python3 custom/app-center/build.py --catalog "$CUSTOMOS_UPSTREAM_APP_CENTER/usr/share/caramos-app-center/catalog.json" --output "$out/catalog"
python3 custom/app-center/build_ui.py --upstream "$CUSTOMOS_UPSTREAM_APP_CENTER" --output "$out/ui"
python3 custom/desktop/build.py --output "$out/desktop"
python3 custom/branding/build_runtime.py --rootfs "$CUSTOMOS_BRANDING_ROOTFS" --output "$out/runtime"
cd "$out"
packages=( */*.deb )
[[ ${#packages[@]} == 6 ]]
for pkg in "${packages[@]}"; do dpkg-deb -f "$pkg" Package Version Architecture; done
sha256sum "${packages[@]}" > SHA256SUMS
sha256sum -c SHA256SUMS
