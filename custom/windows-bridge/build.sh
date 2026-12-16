#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
for f in bridge.py associations.py; do
    [[ $(head -n1 "$f") == '#!/usr/bin/python3 -I' ]] || { echo "Invalid launcher header: $f" >&2; exit 1; }
done
install -Dm755 bridge.py "$d/usr/bin/novira-windows-bridge"
install -Dm755 associations.py "$d/usr/bin/novira-bridge-associations"
install -Dm644 native_icon.py "$d/usr/lib/novira-windows-bridge/native_icon.py"
install -Dm644 runtime_catalog.py "$d/usr/lib/novira-windows-bridge/runtime_catalog.py"
mkdir -p "$d/DEBIAN" "$d/usr/share/applications"
cat > "$d/DEBIAN/control" <<'EOF'
Package: novira-windows-bridge
Version: 0.1~lab12.1
Architecture: amd64
Maintainer: NOVIRA <novira@localhost>
Depends: python3, python3-gi, python3-pil, gir1.2-gtk-3.0, bubblewrap, libseccomp2, wine, wine64, wine32:i386, xdg-utils, xdg-user-dirs
Description: NOVIRA experimental Windows application launcher
EOF
cat > "$d/usr/share/applications/novira-bridge-settings.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=NOVIRA Windows Bridge
Comment=Open Windows files and manage EXE/MSI associations
Comment[vi]=Mở ứng dụng Windows và quản lý nhấp đúp EXE/MSI
Exec=/usr/bin/novira-windows-bridge
Icon=application-x-executable
Terminal=false
Categories=Utility;
Keywords=Windows;EXE;MSI;Wine;
EOF
cat > "$d/usr/share/applications/novira-windows-bridge.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=NOVIRA Windows Bridge
Exec=/usr/bin/novira-windows-bridge %f
Icon=application-x-executable
Terminal=false
NoDisplay=true
MimeType=application/x-msdownload;application/x-ms-dos-executable;application/vnd.microsoft.portable-executable;application/x-dosexec;application/x-msi;application/x-ms-installer;
EOF
dpkg-deb --root-owner-group --build "$d" novira-windows-bridge.deb
