#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Run as builder, from a clean NOVIRA checkout with the unchanged sibling CaramOS tree.
set -euo pipefail
[[ $EUID != 0 && $# == 1 && $1 = /* && ! -e $1 ]]
out=$1
base=$(realpath ../CaramOS)
export CUSTOMOS_BRANDING_ROOTFS=$base/build/squashfs
export CUSTOMOS_BRANDING_ISOTREE=$base/build/custom
export CUSTOMOS_TEST_SCHEMAS=$CUSTOMOS_BRANDING_ROOTFS/usr/share/glib-2.0/schemas
export CUSTOMOS_TEST_DCONF=/usr/bin/dconf
export CUSTOMOS_UPSTREAM_APP_CENTER=$base/packages/caramos-app-center
export CUSTOMOS_BRANDING_UPSTREAM=$PWD
export PYTHONPATH=$CUSTOMOS_BRANDING_ROOTFS/usr/lib/python3/dist-packages
[[ -d $CUSTOMOS_TEST_SCHEMAS && -d $CUSTOMOS_BRANDING_ISOTREE && -d $CUSTOMOS_UPSTREAM_APP_CENTER ]]
mkdir "$out"
git rev-parse HEAD > "$out/commit"
git archive HEAD custom/branding | tar -x -C "$out"
python3 custom/branding/build_plymouth.py --output "$out/plymouth"
for area in branding desktop app-center; do
    python3 -m unittest discover -v -s custom/$area/tests
done
(cd "$out/custom/branding" && DEB_BUILD_OPTIONS=nocheck dpkg-buildpackage -b -us -uc)
python3 custom/desktop/build.py --output "$out/desktop"
python3 custom/branding/build_runtime.py --rootfs "$CUSTOMOS_BRANDING_ROOTFS" --output "$out/runtime"
python3 custom/branding/build_runtime.py --rootfs "$CUSTOMOS_BRANDING_ROOTFS" --live --output "$out/live"
python3 custom/app-center/build_ui.py --upstream "$CUSTOMOS_UPSTREAM_APP_CENTER" --output "$out/ui"
cd "$out"
packages=( */*.deb )
[[ ${#packages[@]} == 7 ]]
for pkg in "${packages[@]}"; do dpkg-deb -f "$pkg" Package Version Architecture; done
sha256sum "${packages[@]}" > SHA256SUMS
sha256sum -c SHA256SUMS
