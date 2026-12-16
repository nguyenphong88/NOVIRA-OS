#!/bin/bash
# Isolated builder only. Runtime must already be present from the approved APT transaction.
set -euo pipefail
root=/home/builder/src/CustomOS/build/customos/squashfs
deb=/home/builder/customos-packages/novira-windows-bridge.deb
[[ $EUID == 0 && $(realpath -e "$root") == "$root" && -f $root/../INTEGRATED ]]
[[ $(realpath -e "$root/tmp") == "$root/tmp" && $(realpath -e "$deb") == "$deb" ]]
stage=$(mktemp -d "$root/tmp/novira-bridge.XXXXXXXX")
trap 'rm -f -- "$stage/bridge.deb"; rmdir -- "$stage"' EXIT
install -m644 "$deb" "$stage/bridge.deb"
echo "ace8aa806ee5050785a8c52cb8bf074a3cb2d7fdf540e510bd2064e15c31c716  $stage/bridge.deb" | sha256sum -c -
chroot "$root" /usr/bin/env LC_ALL=C DEBIAN_FRONTEND=noninteractive /bin/bash -eu -c '
    for p in wine wine64 wine32:i386 bubblewrap libseccomp2 python3 python3-gi python3-pil gir1.2-gtk-3.0 xdg-utils xdg-user-dirs;do
        dpkg-query -W -f="\${Status}\\n" "$p" | grep -Fx "install ok installed" || exit 1
    done
    dpkg --no-act -i "$1"
    dpkg -i "$1"
    audit=$(dpkg --audit)
    [[ -z $audit ]]
    test -x /usr/bin/novira-windows-bridge
    test -x /usr/bin/novira-bridge-associations
    test -f /usr/lib/novira-windows-bridge/native_icon.py
    update-desktop-database /usr/share/applications
' bash "${stage#"$root"}/bridge.deb"
