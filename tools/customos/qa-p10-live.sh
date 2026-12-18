#!/bin/bash
# Run as the unprivileged Live account, from the serial console. No system changes.
set -eu
serial=$(cat /sys/block/vda/serial)
case "$serial" in
    NVR30INSTALL) test -d /sys/firmware/efi; bridge=0.1~lab12.13 ;;
    NVR31INSTALL) test ! -d /sys/firmware/efi; bridge=0.1~lab12.16 ;;
    NVR32INSTALL) test -d /sys/firmware/efi; bridge=0.1~lab12.16 ;;
    NVR33INSTALL)
        test ! -d /sys/firmware/efi
        bridge=0.1~lab12.20
        test "$(dpkg-query -W -f='${Version}' novira-wine-zalo-lab)" = 11.7~noble-1+novira1
        /opt/novira/wine-11.7/opt/wine-devel/bin/wine --version | grep '^wine-11\.7'
        test -s /usr/lib/novira-windows-bridge/zalo_net.py
        ;;
    NVR34INSTALL|NVR35INSTALL|NVR36INSTALL|NVR37INSTALL)
        if [[ $serial == NVR34INSTALL || $serial == NVR36INSTALL ]]; then test ! -d /sys/firmware/efi; else test -d /sys/firmware/efi; fi
        if [[ $serial == NVR36INSTALL || $serial == NVR37INSTALL ]]; then
            test "$(dpkg-query -W -f='${Version}' novira-bridge-inventory)" = '0.1~qa1'
            test "$(dpkg-query -W -f='${Version}' customos-app-center-ui)" = '0.1.9~dev1'
            python3 -IB -c 'from caramos_app_center.ui.bridge_client import inventory; assert inventory() == []'
            # Check only published indexes, as in the installed-session test.
            # Keep find errors separate from an empty result.
            old_index=$(find /var/lib/apt/lists -maxdepth 1 -iname '*vietnamlinuxfamily_caram-os*' -print -quit)
            test -z "$old_index"
        fi
        bridge=0.1~lab12.21
        test -x /usr/lib/novira/start-greeter
        test -x /usr/bin/novira-update-check
        grep -Fx 'Enabled: no' /etc/apt/sources.list.d/caramos-ppa.sources
        /opt/novira/wine-11.7/opt/wine-devel/bin/wine --version | grep '^wine-11\.7'
        ;;
    *) exit 1 ;;
esac
test "$(id -un)" = novira
test "$(hostname)" = novira
test -e /run/.casper-boot
test -f /rofs/etc/machine-id
test ! -s /rofs/etc/machine-id
test "$(wc -c < /etc/machine-id)" = 33
test "$(findmnt -n -o FSTYPE /)" = overlay
test "$(findmnt -n -o FSTYPE /cdrom)" = iso9660
test "$(findmnt -n -o FSTYPE /rofs)" = squashfs
test "$(ls /sys/class/net)" = lo
pgrep -x -u "$(id -u)" cinnamon
unit=$(systemctl show -p FragmentPath --value cdrom.mount)
echo "CDROM=$unit"
test "$unit" = /run/systemd/generator/cdrom.mount
test "$(systemctl show -p LazyUnmount --value cdrom.mount)" = yes
test -L /usr/lib/systemd/system/poweroff.target.wants/novira-live-poweroff.service
systemctl show -p LoadState novira-live-poweroff.service | grep -Fx LoadState=loaded
test ! -e /run/novira-live-poweroff
test -f /usr/share/fonts/truetype/be-vietnam-pro/OFL.txt
test -x /usr/bin/novira-device-manager
grep -F 'noviraCalculate(pattern_raw)' /usr/share/cinnamon/applets/Cinnamenu@json/5.8/applet.js
grep -F 'GRUB_DISTRIBUTOR="NOVIRA"' /etc/default/grub /etc/default/grub.d/50_linuxmint.cfg
test "$(dpkg-query -W -f='${Version}' novira-windows-bridge)" = "$bridge"
if [[ $serial != NVR30INSTALL ]];then
    grep -Fx 'UseOnTheSpot=True' "$HOME/.config/fcitx5/conf/xim.conf"
    test -s /usr/lib/i386-linux-gnu/libvulkan_lvp.so
    grep -F 'const logicalHeight = panelHeight' /usr/share/cinnamon/applets/grouped-window-list@cinnamon.org/appGroup.js
fi
test "$(grep -c '=novira-windows-bridge\.desktop$' "$HOME/.config/mimeapps.list")" = 6
test -s /usr/lib/novira-windows-bridge/office_bundle.py
test ! -e /usr/bin/caramos-lab
cat /proc/cmdline
systemctl show -p ActiveState,SubState,Result casper-md5check.service
echo "$serial LIVE_CHECKS_OK"
