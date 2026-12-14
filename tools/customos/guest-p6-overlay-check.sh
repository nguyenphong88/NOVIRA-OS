#!/bin/bash
# Disposable package upgrade rehearsal. Only on the isolated NOVIRA builder.
set -euo pipefail
export LC_ALL=C
[[ $(hostname) == customos-builder && $EUID == 0 ]]
[[ $(readlink /proc/self/ns/mnt) != "$(readlink /proc/1/ns/mnt)" ]]
[[ $(readlink /proc/self/ns/net) != "$(readlink /proc/1/ns/net)" ]]
[[ $(findmnt -no PROPAGATION /) == private ]]
base=/home/builder/src/CustomOS/build/customos/squashfs
[[ $(realpath -e "$base") == "$base" ]]
src=/home/builder/p6-3d0dbc5/out
scratch=$(mktemp -d /var/tmp/novira-p6.XXXXXXXX)
echo "Transient mount point $scratch"
trap 'rmdir "$scratch"' EXIT
(
    # All writes land in a temporary memory filesystem. Mounts disappear
    # when the private namespace exits, including on a failed assertion.
    mount -t tmpfs -o size=512m,mode=0700 tmpfs "$scratch"
    trap 'cd / && umount -R "$scratch"' EXIT
    cd "$scratch"
    mkdir upper work view
    mount -t overlay overlay -o "lowerdir=$base,upperdir=$scratch/upper,workdir=$scratch/work" view
    mkdir view/tmp/novira-test
    cp "$src/catalog/customos-app-catalog_0.1.3~dev1_all.deb" \
       "$src/desktop/customos-desktop-defaults_0.1.8~dev1_all.deb" \
       "$src/ui/customos-app-center-ui_0.1.5~dev1_all.deb" view/tmp/novira-test/
    (cd view/tmp/novira-test && sha256sum -c - <<'EOF'
bbdd565bf67430ff0d9c0a36d6ec756234ac3a817c45e33590b6ac785f774b1d  customos-app-catalog_0.1.3~dev1_all.deb
8a80e3a6217d27747422edc3f39c61c534be33e95e489a372c0132d32b70966c  customos-desktop-defaults_0.1.8~dev1_all.deb
453d64f950a24898d9d44dd0a5a7631c96a012c128d21eaf93109304c33c18d0  customos-app-center-ui_0.1.5~dev1_all.deb
EOF
    )
    mount -t tmpfs -o size=1m tmpfs view/dev
    for device in null zero random urandom; do
        touch "view/dev/$device"
        mount --bind "/dev/$device" "view/dev/$device"
    done
    chroot view /bin/bash -eu <<'EOF'
version() { dpkg-query -W -f='${db:Status-Status} ${Version}' "$1"; }
[[ $(version customos-desktop-defaults) == 'installed 0.1.7~dev1' ]]
[[ $(version customos-app-catalog) == 'installed 0.1.2~dev1' ]]
[[ $(version customos-app-center-ui) == 'installed 0.1.4~dev2' ]]
dpkg -i /tmp/novira-test/*.deb
[[ $(version customos-desktop-defaults) == 'installed 0.1.8~dev1' ]]
[[ $(version customos-app-catalog) == 'installed 0.1.3~dev1' ]]
[[ $(version customos-app-center-ui) == 'installed 0.1.5~dev1' ]]
dpkg --audit >/tmp/audit
cat /tmp/audit
test ! -s /tmp/audit
for f in /usr/share/applications/caramos-{lab,audit,help,update-center,restore-look}.desktop /usr/share/cinnamon-background-properties/caramos.xml; do
    test ! -e "$f" && test -f "$f.novira-hidden" || exit 1
done
test -s /usr/share/applications/mintupdate.desktop
export HOME=/tmp/novira-test
[[ $(gsettings get org.nemo.preferences click-policy) == "'double'" ]]
[[ $(gsettings get org.nemo.preferences enable-delete) == false ]]
[[ $(gsettings get org.nemo.preferences confirm-trash) == true ]]
[[ $(gsettings get org.nemo.preferences swap-trash-delete) == false ]]
python3 -B - <<'PY'
import xml.etree.ElementTree as ET
from pathlib import Path
from caramos_app_center.customos_policy import load_packaged_catalog, browse_catalog
items = ET.parse('/usr/share/cinnamon-background-properties/novira.xml').getroot()
assert len(items) == 8 and all(Path(item.findtext('filename')).is_file() for item in items)
apps = browse_catalog(load_packaged_catalog()).apps
assert len(apps) == 44 and not {'teams', 'zalo-full'}.intersection(apps)
print('8 local images, 44 visible applications, Nemo defaults verified')
PY
EOF
    cd /
)
test -f "$base/usr/share/cinnamon-background-properties/caramos.xml"
test ! -e "$base/usr/share/cinnamon-background-properties/novira.xml"
echo 'Lower tree still exposes Preview 5 wallpaper metadata'
