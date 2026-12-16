#!/bin/bash
# Verify exact packaged content without modifying either media or the build tree.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
cd /home/builder/src/CustomOS
iso=NOVIRA-0.1-preview7-cinnamon-amd64.iso
[[ -s "$iso.sha256" && -s "$iso" ]]
tmp=$(mktemp -d /tmp/novira-media.XXXXXXXX)
trap 'rmdir "$tmp"' EXIT
(
mount -t tmpfs -o size=8m,mode=0700 tmpfs "$tmp"
trap 'umount -R "$tmp"' EXIT
mkdir "$tmp"/{media,root}
mount -o loop,ro,nosuid,nodev,noexec "$iso" "$tmp/media"
mount -o loop,ro,nosuid,nodev,noexec "$tmp/media/casper/filesystem.squashfs" "$tmp/root"
echo "4392543df7c2e771b648c537f62178e20d8f059ffa64aeb243a06040471ef7df  $tmp/media/casper/filesystem.manifest"|sha256sum -c -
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
echo MEDIA_CHECK_OK
)
)
