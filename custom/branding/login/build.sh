#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
if [[ ${1:-} == --help || $# != 4 ]]; then
    echo 'Usage: bash build.sh SOURCE.tar.gz UBUNTU_DEBS OFFLINE_SQUASHFS NEW_OUTPUT'
    [[ ${1:-} == --help ]] || exit 64
    exit 0
fi
[[ $EUID != 0 ]]
here=$(dirname "$(realpath "$0")")
archive=$(realpath -e "$1")
packages=$(realpath -e "$2")
root=$(realpath -e "$3")
[[ $root != / && ! -e $4 ]]
mkdir "$4"
output=$(realpath -e "$4")
[[ $output$root != *[[:space:]]* ]]
cd "$output"
python3 -IB "$here/prepare.py" "$archive" src
mkdir deps
while read -r package sha filename; do
    deb="$packages/$package.deb"
    [[ $(sha256sum "$deb" | cut -d' ' -f1) == "$sha" ]]
    dpkg-deb -x "$deb" deps
done < "$here/ubuntu-noble.sha256"
deps=$output/deps/usr
cd src
lib=$deps/lib/x86_64-linux-gnu
rl=$root/usr/lib/x86_64-linux-gnu
export LD_LIBRARY_PATH=$lib:$lib/vala-0.56:$deps/lib/vala-0.56
V=$deps/bin/valac-0.56
cat >config.h <<'END'
#define GETTEXT_PACKAGE "slick-greeter"
#define LOCALEDIR "/usr/share/locale"
#define PKGDATADIR "/usr/share/slick-greeter"
#define VERSION "2.2.6"
END
sources=()
for file in *.vala; do [[ $file == logo-generator.vala ]] || sources+=("$file"); done
$V --vapidir=$deps/share/vala-0.56/vapi --vapidir=$deps/share/vala/vapi -D HAVE_GTK_3_20_0 --target-glib=2.32 -C --pkg gtk+-3.0 --pkg gdk-x11-3.0 --pkg libcanberra --pkg liblightdm-gobject-1 --pkg pixman-1 --pkg posix --pkg gio-unix-2.0 --pkg x11 *.vapi "${sources[@]}" > build-val.log 2>&1 || { head -25 build-val.log;exit 1; }
inc=$deps/include
gcc -w -O1 -include config.h -I$inc -I$inc/{gtk-3.0,glib-2.0,cairo,pango-1.0,atk-1.0,harfbuzz,gdk-pixbuf-2.0,lightdm-gobject-1,pixman-1,freetype2} -I$lib/glib-2.0/include -I$inc/x86_64-linux-gnu -fPIE -pie -Wl,-z,relro,-z,now -o novira-slick *.c -Wl,-rpath-link,$rl $rl/lib{atk-1.0.so.0,gtk-3.so.0,gdk-3.so.0,gdk_pixbuf-2.0.so.0,cairo.so.2,cairo-gobject.so.2,pango-1.0.so.0,pangocairo-1.0.so.0,lightdm-gobject-1.so.0,canberra.so.0,pixman-1.so.0,gio-2.0.so.0,glib-2.0.so.0,gobject-2.0.so.0,X11.so.6,Xext.so.6} -lm >build-gcc.log 2>&1 || { head -18 build-gcc.log;exit 2; }
strip novira-slick
sha256sum novira-slick

python3 -IB "$here/package.py" novira-slick "$(sha256sum novira-slick | cut -d' ' -f1)" "$output/novira-login_0.1~qa1_amd64.deb"
sha256sum "$output"/*.deb
