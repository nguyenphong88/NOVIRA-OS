#!/bin/bash
# Local Preview 5 trial. Run as the desktop user, never as root.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
unset APT_CONFIG DPKG_ROOT DPKG_ADMINDIR
cd -- "$(dirname -- "$0")"
deb=novira-windows-bridge.deb
stop() { echo "$1" >&2; exit 1; }
verify() {
    [[ -f $deb && ! -L $deb ]] || stop "Không tìm thấy gói."
    echo "54f160e96bf6f21df263e853a1aec38465ba945bcf81d20badbb05776eaa5701  $deb" | sha256sum -c -
}
verify
[[ ${1:-} == --verify ]] && exit 0
[[ $EUID != 0 && -t 0 ]] || stop "Mở Terminal bằng tài khoản thường, không chạy sudo bash."
[[ $(dpkg --print-architecture) == amd64 && $(findmnt -no FSTYPE /) != overlay ]] || stop "Cần hệ amd64 đã cài trên đĩa."
for pair in customos-desktop-defaults=0.1.7~dev1 customos-branding-runtime=0.1.10~dev1; do
    [[ $(dpkg-query -W -f='${db:Status-Status}=${Version}' "${pair%=*}") == "installed=${pair#*=}" ]] || stop "Không đúng phiên bản gói Preview 5."
done
[[ -z $(dpkg --audit) ]] || stop "DPKG đang có gói cần xử lý."
[[ $(df -Pk / | awk 'END{print $4}') -gt 6291456 ]] || stop "Cần hơn 6 GiB trống trên phân vùng hệ thống để thử."
if [[ ${1:-} == --upgrade ]]; then
    [[ $(dpkg-query -W -f='${db:Status-Status}' novira-windows-bridge) == installed ]] || stop "Chưa cài Bridge."
    plan=$(LC_ALL=C apt-get -s --no-remove --no-install-recommends install "./$deb")
    printf '%s\n' "$plan"
    [[ $(grep -c '^Inst ' <<<"$plan") == 1 && $plan == *'Inst novira-windows-bridge '* &&
       $plan == *'1 upgraded, 0 newly installed, 0 to remove'* ]] || stop "Dừng vì đây không phải nâng riêng Bridge."
    read -r -p "Đóng các ứng dụng Windows. Đã sao lưu và muốn nâng riêng Bridge? Gõ CAI để tiếp tục: " answer
    [[ $answer == CAI ]] || exit 0
    verify
    sudo dpkg -i "./$deb"
    [[ $(dpkg-query -W -f='${db:Status-Status}=${Version}' novira-windows-bridge) == installed=0.1~lab12.1 ]]
    exit
fi
[[ $# == 0 ]] || stop "Chỉ dùng --verify, --upgrade hoặc không thêm tham số."
echo "Bản thử nghiệm. Chỉ tiếp tục trên máy thử đã sao lưu. APT cần mạng và có thể nâng cấp thư viện hệ thống."
echo "Không thay kho phần mềm. Cần bật kiến trúc i386 cho Wine32 nếu chưa có."
read -r -p "Gõ NOVIRA để chuẩn bị APT, hoặc Enter để dừng: " answer
[[ $answer == NOVIRA ]] || exit 0
if ! dpkg --print-foreign-architectures | grep -Fxq i386; then
    sudo dpkg --add-architecture i386
    echo "Đã bật i386. Nếu dừng trước khi cài gói i386, xem hướng dẫn hoàn tác."
fi
sudo apt-get -o APT::Update::Error-Mode=any update
apt-cache policy wine wine64 wine32:i386
args=(--no-remove --no-install-recommends install "./$deb" wine wine64 wine32:i386)
LC_ALL=C apt-get -s "${args[@]}"
read -r -p "Kiểm tra danh sách trên. Gõ CAI để tiếp tục hoặc Enter để dừng: " answer
[[ $answer == CAI ]] || exit 0
verify
sudo apt-get "${args[@]}"
dpkg-query -W novira-windows-bridge wine wine64 wine32:i386
[[ $(dpkg-query -W -f='${db:Status-Status}=${Version}' novira-windows-bridge) == installed=0.1~lab12.1 ]] || stop "Chưa cài đúng Bridge lab12.1."
echo "Trong Start → NOVIRA Windows Bridge → Nhấp đúp EXE/MSI, bạn có thể đổi lại liên kết."
if [[ -n ${DISPLAY:-} ]]; then
    /usr/bin/novira-bridge-associations --offer || echo "Đã cài Bridge. Kiểm tra liên kết trong Start."
fi
