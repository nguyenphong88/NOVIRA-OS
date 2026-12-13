#!/bin/bash
# Run from a fresh source archive in the isolated Debian builder, outside remaster trees.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID != 0 && $# == 2 ]]
out=$(realpath -m "$1")
uhd=$(realpath -e "$2")
[[ ! -e $out && $out == "$HOME/"* && -d $uhd ]]
base=$HOME/src/CaramOS
export CUSTOMOS_BRANDING_ROOTFS=$base/build/squashfs
export CUSTOMOS_BRANDING_ISOTREE=$base/build/custom
export CUSTOMOS_BRANDING_UPSTREAM=$PWD
export CUSTOMOS_TEST_SCHEMAS=$CUSTOMOS_BRANDING_ROOTFS/usr/share/glib-2.0/schemas
export CUSTOMOS_TEST_DCONF=/usr/bin/dconf
export PYTHONPATH=$CUSTOMOS_BRANDING_ROOTFS/usr/lib/python3/dist-packages
export NOVIRA_TEST_UHD_DIR=$uhd
unset NOVIRA_UHD_DIR
mkdir "$out"
(cd custom/windows-bridge && python3 -B -m unittest -v test_bridge && bash build.sh)
cp custom/windows-bridge/novira-windows-bridge.deb "$out/"
python3 -B -m unittest discover -v -s custom/desktop/tests
python3 -B -m unittest discover -v -s custom/branding/tests -p test_runtime.py
export NOVIRA_UHD_DIR=$uhd
(cd "$uhd" && sha256sum -c "$OLDPWD/custom/desktop/landscapes.sha256")
python3 -B custom/desktop/build.py --output "$out/desktop"
python3 -B custom/branding/build_runtime.py --rootfs "$CUSTOMOS_BRANDING_ROOTFS" --output "$out/runtime"
cd "$out"
debs=(desktop/*.deb runtime/*.deb novira-windows-bridge.deb)
[[ ${#debs[@]} == 3 ]]
for pkg in "${debs[@]}"; do dpkg-deb -f "$pkg" Package Version Architecture; done
sha256sum "${debs[@]}" > SHA256SUMS
sha256sum -c SHA256SUMS
tar -cf ../p5-delta.tar SHA256SUMS "${debs[@]}"
sha256sum ../p5-delta.tar
