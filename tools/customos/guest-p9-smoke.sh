#!/bin/bash
# Run only in the short-lived, non-repacked smoke layer. Never run a Windows payload here.
set -euo pipefail
r=/home/builder/src/CustomOS/build/customos/squashfs
[[ $1 == "$r" && $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no FSTYPE "$r") == overlay ]]
for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
sha256sum -c - <<'EOF'
bd5b6bf4a7e982bf55d2b018fdd4647d24809e57d1a14e37f609ece259919848  ../p7-check/customos-packages-lab9.iso
2011271eabcc2eb460e99995c5ef26e46633e87d04f570e305b62f178f7b452c  ../p7-check/xvfb_2%3a21.1.12-1ubuntu1.9_amd64.deb
EOF
mount -o loop,ro,nosuid,nodev,noexec ../p7-check/customos-packages-lab9.iso "$r/mnt"
cp "$r/mnt"/7z2606-x64.{exe,msi} "$r/tmp/"
umount "$r/mnt"
dpkg-deb -x ../p7-check/xvfb_*.deb "$r"
if [[ $PWD == /home/builder/p10-r5-check ]]; then
    [[ ! -e "$r/tmp/novira-r5-gtk.py" && ! -L "$r/tmp/novira-r5-gtk.py" ]]
    install -m644 qa-r5-windows.py "$r/tmp/novira-r5-gtk.py"
    export NOVIRA_R5_GTK=1
else
    unset NOVIRA_R5_GTK
fi
mount -t tmpfs -o size=2m tmpfs "$r/dev"
for d in null zero random urandom;do touch "$r/dev/$d";mount --bind "/dev/$d" "$r/dev/$d";done
mount -t proc proc "$r/proc"
chroot "$r" bash -eu <<'CHROOT'
cd /tmp
sha256sum -c - <<'SUMS'
9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec  7z2606-x64.exe
6dc822569e777d9a3ecd5ffcbc22b55600af87e6c5d9810a64e8566cf5a4af9f  7z2606-x64.msi
SUMS
useradd -m -s /bin/bash noviraqa
export DISPLAY=:79 XDG_CURRENT_DESKTOP=X-Cinnamon LANG=vi_VN.UTF-8
update-desktop-database
Xvfb :79 -screen 0 1280x720x24 -nolisten tcp &
pid=$!
trap 'kill "$pid" || true;wait "$pid" || true' EXIT
# Model the desktop user's login environment, not the builder's sudo session.
timeout 360s runuser -u noviraqa -- env -i HOME=/home/noviraqa USER=noviraqa LOGNAME=noviraqa \
    PATH=/usr/local/bin:/usr/bin:/bin LANG="$LANG" DISPLAY="$DISPLAY" XDG_CURRENT_DESKTOP=X-Cinnamon \
    NOVIRA_R5_GTK="${NOVIRA_R5_GTK:-0}" dbus-run-session -- bash -eu <<'USER'
umask 077
touch "$HOME/.Xauthority"
if [[ ${NOVIRA_R5_GTK:-} == 1 ]]; then
    LANGUAGE=vi_VN GSK_RENDERER=cairo python3 -IB /tmp/novira-r5-gtk.py
fi
test -x /usr/bin/wine
test -x /usr/lib/wine/wine64
test -x /usr/lib/wine/wine
test -r /usr/share/nemo-python/extensions/novira_drives.py
test -r /usr/share/cinnamon/extensions/notification-center@novira/extension.js
gsettings get org.cinnamon enabled-extensions | grep -F notification-center@novira
python3 -IB - <<'PY'
import gi,hashlib,runpy,sys
from pathlib import Path
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,GLib,Gio
for f in sorted(Path('/tmp').glob('7z2606-x64.*')):
    handler=Gio.File.new_for_path(str(f)).query_default_handler(None).get_id()
    print(f.suffix, handler,flush=True)
    assert handler=='novira-windows-bridge.desktop'
    expected=hashlib.sha256(f.read_bytes()).hexdigest()
    checked=[]
    def cancel():
        for w in Gtk.Window.list_toplevels():
            if isinstance(w,Gtk.MessageDialog) and w.get_visible():
                text=w.get_property('secondary-text')
                checked.append(expected in text and f.name in text and
                               w.get_response_for_widget(w.get_default_widget())==Gtk.ResponseType.CANCEL)
                w.response(Gtk.ResponseType.CANCEL)
                return False
        return True
    GLib.timeout_add(250,cancel)
    sys.argv=['novira-windows-bridge',str(f)]
    try:runpy.run_path('/usr/bin/novira-windows-bridge',run_name='__main__')
    except SystemExit as e:assert not e.code
    assert checked==[True],checked
    print(f.suffix, 'GTK_CANCEL_OK',flush=True)
PY
novira-bridge-associations restore
novira-bridge-associations enable
echo PREVIEW9_HANDLERS_OK
USER
CHROOT
