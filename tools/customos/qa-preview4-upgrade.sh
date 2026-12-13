#!/bin/bash
# Lab only. dev12 has a clean, read-only dev9 backing image. Never install Ubiquity here.
set -euo pipefail
export LC_ALL=C
[[ $EUID == 0 && $(hostname) == customos-qa && $(cat /run/novira-p4) == dev12 ]]
[[ $(findmnt -no SOURCE /) == /dev/vda2 && $(ls /sys/class/net) == lo ]]
[[ $(lsblk -no LABEL /dev/sr0) == NOVIRA_P4 && $(findmnt -no SOURCE /mnt) == /dev/sr0 ]]
[[ $(stat -c %u /run/novira-p4) == 0 ]]
cd /mnt
exec 9>/run/novira-p4.lock
flock -n 9
sha256sum -c --strict SHA256SUMS
packages=(/mnt/customos-{app-catalog,app-center-ui,branding,branding-runtime,desktop-defaults}_*.deb)
[[ ${#packages[@]} == 5 && -z $(dpkg --audit) ]]
[[ $(df -Pk / | awk 'END{print $4}') -gt 2000000 ]]
for file in "${packages[@]}"; do
    name=$(dpkg-deb -f "$file" Package)
    [[ $(dpkg-query -W -f='${db:Status-Status}' "$name") == installed ]]
    dpkg --compare-versions "$(dpkg-deb -f "$file" Version)" gt "$(dpkg-query -W -f='${Version}' "$name")"
done
dpkg --no-act --install "${packages[@]}"
echo PLAN_OK
[[ $1 == apply ]] || exit 0
dpkg --install "${packages[@]}"
[[ -z $(dpkg --audit) ]]
(cd /usr/share/novira/landscapes && sha256sum --strict -c /mnt/landscapes.sha256)
echo '76dd080ebefce078ef5e1b6e4c6a13fe78322ee437fb4d948fbe2279540de50f  /usr/share/caramos-app-center/catalog.json' | sha256sum -c -
test ! -e /usr/share/gnome-background-properties/novira.xml
test -s /usr/share/gnome-background-properties/novira-vietnam.xml
echo UPGRADE_OK
