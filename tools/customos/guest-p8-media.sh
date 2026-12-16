#!/bin/bash
# Verify exact packaged content without modifying either media or the build tree.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
cd /home/builder/src/CustomOS
iso=NOVIRA-0.1-preview8-cinnamon-amd64.iso
[[ -s "$iso.sha256" && -s "$iso" ]]
tmp=$(mktemp -d /tmp/novira-media.XXXXXXXX)
trap 'rmdir "$tmp"' EXIT
(
mount -t tmpfs -o size=8m,mode=0700 tmpfs "$tmp"
trap 'umount -R "$tmp"' EXIT
mkdir "$tmp"/{media,root}
mount -o loop,ro,nosuid,nodev,noexec "$iso" "$tmp/media"
mount -o loop,ro,nosuid,nodev,noexec "$tmp/media/casper/filesystem.squashfs" "$tmp/root"
echo "7d48ab7a674fcaf1a7628b79eb43c26a9f264194861c588dd5e5ea96d0c75d3a  $tmp/media/casper/filesystem.manifest"|sha256sum -c -
(
cd "$tmp/root"
test -s usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py
test -s usr/share/doc/novira/help.html
test ! -e usr/share/caramos-ota/lab
test ! -e usr/bin/caramos-lab
grep -Fx 'exec /usr/bin/driver-manager' usr/bin/caramos-driver-check
grep -Fx 'Hidden=true' etc/xdg/autostart/caramos-driver-check.desktop
grep -Fx 'Exec=driver-manager' usr/share/applications/mintdrivers.desktop
grep -Fx 'Exec=/usr/bin/xdg-open file:///usr/share/doc/novira/help.html' usr/share/applications/mintwelcome.desktop
for f in customos-installer novira-appearance;do grep -Fx 'NoDisplay=true' "usr/share/applications/$f.desktop";done
if grep -E 'urlopen|vietnamlinuxfamily.net' usr/share/caramos-ota/driver-check/caramos_driver_check/helpdesk.py;then exit 1;fi
if grep -E '^(Name|Comment|Keywords)(\[vi\])?=.*(CaramOS|CustomOS)' usr/share/applications/*.desktop;then exit 1;fi
grep -F 'LANG=vi_VN.UTF-8' etc/locale.conf
cmp boot/initrd.img-6.14.0-37-generic "$tmp/media/casper/initrd.lz"
grep -F 'x11-randr-fractional-scaling' usr/share/cinnamon/cinnamon-settings/modules/cs_novira.py
grep -Fx 'Hidden=true' usr/share/applications/caramos-windows-transfer.desktop
grep -Fx 'Exec=novira-windows-transfer' usr/share/applications/novira-windows-transfer.desktop
# Mounted noexec, check the packaged mode without running the program.
[[ $(stat -c '%a:%u:%g' usr/bin/novira-windows-transfer) == 755:0:0 ]]
logo=usr/share/customos/branding/runtime/logo.png
cmp "$logo" usr/share/pixmaps/mintubiquity.png
cmp "$logo" usr/share/icons/hicolor/256x256/apps/novira-system.png
grep -F 'novira-system' usr/share/linuxmint/mintreport/mintreport.ui
grep -F "ReleaseInfo(name='NOVIRA'" usr/lib/ubiquity/ubiquity/misc.py
if grep -En '^[[:space:]]*[^#[:space:]].*CaramOS' usr/lib/ubiquity/ubiquity/misc.py usr/lib/ubiquity/plugins/ubi-partman.py;then exit 1;fi
(cd usr/share/novira/landscapes && sha256sum -c /home/builder/p8-check/custom/desktop/landscapes.sha256)
echo MEDIA_CHECK_OK
)
)
