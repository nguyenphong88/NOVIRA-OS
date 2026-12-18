#!/bin/bash
# Verify exact packaged content without modifying either media or the build tree.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
cd /home/builder/src/CustomOS
revision=${1:-r2}
[[ $revision == r2 || $revision == r3 || $revision == r3b || $revision == r4 || $revision == r5 ]]
iso=NOVIRA-0.1-preview10-$revision-cinnamon-amd64.iso
[[ -s "$iso.sha256" && -s "$iso" ]]
tmp=$(mktemp -d /tmp/novira-media.XXXXXXXX)
trap 'rmdir "$tmp"' EXIT
(
mount -t tmpfs -o size=8m,mode=0700 tmpfs "$tmp"
trap 'umount -R "$tmp"' EXIT
mkdir "$tmp"/{media,root}
mount -o loop,ro,nosuid,nodev,noexec "$iso" "$tmp/media"
mount -o loop,ro,nosuid,nodev,noexec "$tmp/media/casper/filesystem.squashfs" "$tmp/root"
src=/home/builder/p10-check
if [[ $revision != r2 ]]; then
    src=/home/builder/p10-$revision-check
    python3 "$src/custom/localization/stage.py" --verify-wordcraft --rootfs "$tmp/root"
    python3 "$src/custom/desktop/stage_panel_scale.py" --verify "$tmp/root"
fi
sha256sum -c "$iso.sha256"
cmp "$src/meta/filesystem.manifest" "$tmp/media/casper/filesystem.manifest"
cmp "$src/meta/filesystem.manifest-remove" "$tmp/media/casper/filesystem.manifest-remove"
variant=preview10
if [[ $revision != r2 ]];then variant=preview10$revision;fi
python3 "$src/custom/windows-bridge/check_iso.py" "$tmp/media/casper" "$variant"
mkdir "$tmp/deb"
dpkg-deb -x "$src/novira-windows-bridge.deb" "$tmp/deb"
(
cd "$tmp/root"
if [[ $revision == r5 ]]; then
    python3 -B "$src/custom/apt-isolation/cache.py" verify "$tmp/root"
    [[ $(stat -c '%a:%u:%g' usr/bin/novira-bridge-inventory) == 755:0:0 ]]
    echo '7c7e45d428af68c85d465f64ae319c37c68ec682052c27df1a092243e7f510c1  usr/bin/novira-bridge-inventory' | sha256sum -c -
    for component in bridge_client.py novira_windows.py; do
        cmp "$src/custom/app-center/src/$component" "usr/lib/python3/dist-packages/caramos_app_center/ui/$component"
    done
    grep -F 'return WindowsApps()' usr/lib/python3/dist-packages/caramos_app_center/ui/window.py
    test ! -e tmp/novira-r5-gtk.py
fi
if [[ $revision == r4 || $revision == r5 ]]; then
    python3 -B "$src/custom/apt-isolation/stage.py" verify "$tmp/root"
    python3 -B "$src/custom/apt-isolation/check.py" "$tmp/root"
    python3 -B "$src/custom/desktop/sync_nemo.py" --verify-explorer --rootfs "$tmp/root"
    grep -Fx 'greeter-session=novira' etc/lightdm/lightdm.conf.d/98-novira-login.conf
    grep -Fx 'Exec=/usr/lib/novira/start-greeter' usr/share/xgreeters/novira.desktop
    for f in usr/lib/novira/{novira-slick,start-greeter} usr/bin/novira-update-check; do
        [[ $(stat -c '%a:%u:%g' "$f") == 755:0:0 ]]
    done
    echo 'fb2579e4ca48bc5e59aa5e6ddaafbba8734edd8df3f5c35cb755f06243dbe66b  usr/lib/novira/novira-slick' | sha256sum -c -
fi
if [[ $revision == r3b || $revision == r4 || $revision == r5 ]]; then
    for part in zalo_net.py zalo_proxy.py; do
        cmp "usr/lib/novira-windows-bridge/$part" "$tmp/deb/usr/lib/novira-windows-bridge/$part"
    done
    test -s usr/share/doc/novira-wine-zalo-lab/copyright
    test -s opt/novira/wine-11.7/opt/wine-devel/bin/wine
    test ! -e opt/wine-devel
    test -z "$(find opt/novira/wine-11.7 -type f \( ! -user root -o -perm /6022 \) -print -quit)"
    test -z "$(find . -iname 'ZaloSetup*.exe' -print -quit)"
    md5sum -c --quiet var/lib/dpkg/info/novira-wine-zalo-lab.md5sums
fi
if [[ $revision != r2 ]];then
    grep -Fx 'exec 1>&2' usr/lib/ubiquity/target-config/50caramos_root_label
    for f in bridge_policy.py bridge_updates.py; do
        cmp "usr/lib/novira-windows-bridge/$f" "$tmp/deb/usr/lib/novira-windows-bridge/$f"
    done
    for arch in i386 x86_64; do test -s "usr/lib/$arch-linux-gnu/libvulkan_lvp.so"; done
    test -s usr/share/doc/mesa-vulkan-drivers/copyright
fi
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
(cd usr/share/novira/landscapes && sha256sum -c "$src/custom/desktop/landscapes.sha256")
test ! -e usr/sbin/policy-rc.d
test ! -e home/noviraqa
test ! -e tmp/novira10
[[ -z $(find tmp var/tmp -mindepth 1 -print -quit) ]]
[[ $(stat -c %a usr/share/applications/novira-windows-transfer.desktop) == 644 ]]
for path in usr/bin/novira-windows-bridge usr/bin/novira-bridge-associations usr/lib/novira-windows-bridge/{native_icon,runtime_catalog,office_bundle}.py usr/share/applications/novira-{windows-bridge,bridge-settings}.desktop;do
    cmp "$path" "$tmp/deb/$path"
    [[ $(stat -c %u:%g "$path") == 0:0 && -z $(find "$path" -perm /022) ]]
done
for path in usr/share usr/share/applications;do [[ -z $(find "$path" -maxdepth 0 -perm /022) ]];done
for path in usr/lib/wine/wine usr/lib/wine/wine64 usr/lib/wine/wineserver64;do test -s "$path";done
test -f etc/skel/.local/state/novira/mime.json
[[ $(grep -c '=novira-windows-bridge\.desktop$' etc/skel/.config/mimeapps.list) == 6 ]]
for path in extension.js stylesheet.css metadata.json;do
    cmp "usr/share/cinnamon/extensions/notification-center@novira/$path" "$src/custom/desktop/data/notification-center@novira/$path"
done
cmp usr/share/nemo-python/extensions/novira_drives.py "$src/custom/desktop/novira_drives.py"
grep -F 'notification-center@novira' usr/share/customos/desktop/00-customos-desktop
grep -Fx novira etc/hostname
grep -F /run/novira-live-poweroff usr/sbin/casper-stop
test -s usr/lib/systemd/system-generators/novira-live-medium
test -s usr/lib/systemd/system/novira-live-poweroff.service
test -s usr/bin/novira-device-manager
echo "df84f3c9690d0624f9c39a8fbdfa389771191ed1d00abf1b9c3f8da9877d9432  $src/novira-device-manager_0.1~lab1_all.deb" | sha256sum -c -
dpkg-deb -x "$src/novira-device-manager_0.1~lab1_all.deb" "$tmp/device"
for f in device_manager.py device_inventory.py; do
    # build_device_manager.py uses read_text/write_text on Linux (universal newlines).
    cmp "usr/lib/novira-device-manager/$f" "$tmp/device/usr/lib/novira-device-manager/$f"
    sed 's/\r$//' "$src/custom/drivers/$f" | cmp - "usr/lib/novira-device-manager/$f"
done
python3 "$src/custom/build-metadata/image_state.py" --verify "$tmp/root"
lsinitramfs "$tmp/media/casper/initrd.lz" > "$src/initrd.list"
if grep -E '(^|/)(machine-id|random-seed|ssh_host_.*key)$' "$src/initrd.list";then exit 1;fi
echo MEDIA_CHECK_OK
)
)
