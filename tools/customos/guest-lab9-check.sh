#!/bin/bash
# Non-installing lab9 UI test against the P6 filesystem. No Wine execution.
set -euo pipefail
[[ $(hostname) == customos-builder && $EUID == 0 && $(findmnt -no PROPAGATION /) == private ]]
for ns in mnt net;do [[ $(readlink /proc/self/ns/$ns) != "$(readlink /proc/1/ns/$ns)" ]];done
cd /home/builder/p7-check
sha256sum -c - <<'EOF'
8cb2ea6f9333f559daef7cf5df933ae86ad0c5732e7b2b707c1daecdf69f98b5  custom/windows-bridge/novira-windows-bridge.deb
bd5b6bf4a7e982bf55d2b018fdd4647d24809e57d1a14e37f609ece259919848  customos-packages-lab9.iso
64b8de16a29518331ed49f16f2f1effcc6c1c1c80e6fb72989a73aeb58c83cf8  customos-packages-wine9.iso
EOF
s=$(mktemp -d /tmp/lab9.XXXXXXXX)
trap 'rmdir "$s"' EXIT
(
mount -t tmpfs -o size=2G,mode=0700 tmpfs "$s"
trap 'umount -R -l "$s"' EXIT
mkdir "$s"/{upper,work,view,lab,wine}
mount -t overlay overlay -o "lowerdir=/home/builder/src/CustomOS/build/customos/squashfs,upperdir=$s/upper,workdir=$s/work" "$s/view"
r=$s/view
if [[ ${1:-} == plan ]]; then
    echo 'cdac2d81f99fab922f4bb40bc142da7025481d1a2ccc0b43bab6eb15782905b8  customos-packages-bridge32.iso' |sha256sum -c -
    mount -o loop,ro,nosuid,nodev,noexec customos-packages-bridge32.iso "$r/mnt"
    cp custom/windows-bridge/novira-windows-bridge.deb "$r/tmp/"
    chroot "$r" bash -eu <<'INNER'
dpkg --add-architecture i386
shopt -s extglob
apt-get -s --no-remove --no-install-recommends install /tmp/novira-windows-bridge.deb /mnt/!(novira-windows-bridge).deb
INNER
    exit
fi
mount -o loop,ro,nosuid,nodev,noexec customos-packages-lab9.iso "$s/lab"
mount -o loop,ro,nosuid,nodev,noexec customos-packages-wine9.iso "$s/wine"
(cd "$s/lab"; sha256sum -c SHA256SUMS)
dpkg-deb -x custom/windows-bridge/novira-windows-bridge.deb "$r"
dpkg-deb -x "$s"/wine/wine_*.deb "$r"
dpkg-deb -x xvfb*.deb "$r"
cp "$s"/lab/7z* "$r/tmp/"
mount -t tmpfs -o size=1m tmpfs "$r/dev"
for d in null zero random urandom;do touch "$r/dev/$d";mount --bind "/dev/$d" "$r/dev/$d";done
mount -t proc proc "$r/proc"
chroot "$r" bash -eu <<'EOF'
update-desktop-database
update-alternatives --install /usr/bin/wine wine /usr/bin/wine-stable 70
useradd -m -s /bin/bash qa7
export DISPLAY=:78 XDG_CURRENT_DESKTOP=X-Cinnamon LANG=vi_VN.UTF-8
Xvfb :78 -screen 0 1280x720x24 -nolisten tcp &
pid=$!
trap 'kill "$pid" || true;wait "$pid" || true' EXIT
runuser -u qa7 -- dbus-run-session -- bash -eu <<'INNER'
umask 077
touch "$HOME/.Xauthority"
novira-bridge-associations enable
python3 -B - <<'PY'
import gi,sys,runpy,glob,hashlib
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,GLib,Gio
for name in sorted(glob.glob('/tmp/7z*')):
    file=Gio.File.new_for_path(name)
    handler=file.query_default_handler(None).get_id()
    print(name, handler,flush=True)
    assert handler=='novira-windows-bridge.desktop'
    expected=hashlib.sha256(open(name,'rb').read()).hexdigest()
    checked=[]
    def cancel():
        for w in Gtk.Window.list_toplevels():
            if isinstance(w,Gtk.MessageDialog) and w.get_visible():
                text=w.get_property('secondary-text')
                print(text[:108],flush=True)
                checked.append(expected in text and '7z2606' in text)
                w.response(Gtk.ResponseType.CANCEL)
                return False
        return True
    GLib.timeout_add(200,cancel)
    sys.argv=['novira-windows-bridge',name]
    try:runpy.run_path('/usr/bin/novira-windows-bridge',run_name='__main__')
    except SystemExit as e:assert not e.code
    assert checked==[True]
PY
novira-bridge-associations restore
echo LAB9_CANCEL_OK
INNER
EOF
)
