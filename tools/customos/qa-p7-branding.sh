#!/bin/bash
# Exercise staged transformations without writing any installed files.
set -euo pipefail
[[ $(id -u) != 0 && $(hostname) == caram ]]
grep -qw boot=casper /proc/cmdline
d=$(mktemp -d)
echo "$d"
mkdir -p "$d"/{installer,branding,root/usr/share/icons/hicolor/256x256/apps}
cp /tmp/customos-qa/{brand.json,stage_labels.py,stage_report.py} "$d/branding/"
cp /tmp/customos-qa/novira_labels.py "$d/installer/"
cd /
cp --parents usr/lib/ubiquity/{ubiquity/misc.py,plugins/ubi-partman.py} var/lib/dpkg/info/ubiquity.templates var/cache/debconf/templates.dat usr/share/customos/branding/runtime/logo.png usr/share/pixmaps/mintubiquity.png usr/share/caramos-ota/windows-transfer/caramos_transfer/app.py usr/lib/linuxmint/mintreport/app.py usr/share/linuxmint/mintreport/mintreport.ui usr/share/linuxmint/mintreport/reports/{060*,070*,071*,080*,100*}/MintReportInfo.py "$d/root"
cd "$d/root"
for i in 1 2;do
    python3 "$d/branding/stage_labels.py" "$PWD"
    python3 "$d/branding/stage_report.py" "$PWD"
    python3 "$d/installer/novira_labels.py" "$PWD"
    python3 /tmp/customos-qa/stage.py --rootfs "$PWD"
    find . -type f -print0 | sort -z | xargs -0 sha256sum >"$d/sums$i"
done
cmp "$d/sums1" "$d/sums2"
cmp usr/share/customos/branding/runtime/logo.png usr/share/pixmaps/mintubiquity.png
cmp usr/share/customos/branding/runtime/logo.png usr/share/icons/hicolor/256x256/apps/novira-system.png
for f in var/lib/dpkg/info/ubiquity.templates var/cache/debconf/templates.dat; do
    [[ $(grep -c NOVIRA "$f") -ge 104 && $(grep -c CaramOS "$f") == 0 ]]
done
grep -F 'ReleaseInfo(name=' usr/lib/ubiquity/ubiquity/misc.py |tail -1
grep 'novira-system' usr/share/linuxmint/mintreport/mintreport.ui
echo QA_COPIES_OK
