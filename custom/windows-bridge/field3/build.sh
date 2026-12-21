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
install -Dm644 runtime_fetch.py "$d/usr/lib/novira-windows-bridge/runtime_fetch.py"
install -Dm644 office_runtime.py "$d/usr/lib/novira-windows-bridge/office_runtime.py"
install -Dm644 itax_pager.py "$d/usr/lib/novira-windows-bridge/itax_pager.py"
install -Dm644 itax_print.py "$d/usr/lib/novira-windows-bridge/itax_print.py"
install -Dm644 office_bundle.py "$d/usr/lib/novira-windows-bridge/office_bundle.py"
install -Dm644 bridge_policy.py "$d/usr/lib/novira-windows-bridge/bridge_policy.py"
install -Dm644 bridge_updates.py "$d/usr/lib/novira-windows-bridge/bridge_updates.py"
install -Dm644 zalo_net.py "$d/usr/lib/novira-windows-bridge/zalo_net.py"
install -Dm644 zalo_focus.py "$d/usr/lib/novira-windows-bridge/zalo_focus.py"
install -Dm644 zalo_proxy.py "$d/usr/lib/novira-windows-bridge/zalo_proxy.py"
install -Dm644 zalo_files.py "$d/usr/lib/novira-windows-bridge/zalo_files.py"
mkdir -p "$d/DEBIAN" "$d/usr/share/applications"
cat > "$d/DEBIAN/control" <<'EOF'
Package: novira-windows-bridge
Version: 0.1~lab12.32+r7.2+novira.font1.tz1.cpu1.field3
Architecture: amd64
Maintainer: NOVIRA <novira@localhost>
Depends: python3, python3-gi, python3-pil, gir1.2-gtk-3.0, bubblewrap, libseccomp2, wine, wine64, wine32:i386, xdg-utils, xdg-user-dirs, iproute2, ca-certificates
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
cat > "$d/usr/share/applications/novira-zalo-files.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Zalo Files
Name[vi]=Tệp Zalo
Comment=Choose files to share with Zalo
Comment[vi]=Chọn tệp để gửi hoặc lấy tệp đã nhận
Exec=/usr/bin/novira-windows-bridge --zalo-files
Icon=folder-documents
Terminal=false
Categories=Utility;
Actions=Draft;Audio;

[Desktop Action Draft]
Name=Compose Vietnamese
Name[vi]=Soạn tiếng Việt
Exec=/usr/bin/novira-windows-bridge --zalo-draft

[Desktop Action Audio]
Name=Open Zalo with audio…
Name[vi]=Mở Zalo với âm thanh…
Exec=/usr/bin/novira-windows-bridge --zalo-audio
EOF
dpkg-deb --root-owner-group --build "$d" novira-windows-bridge.deb
