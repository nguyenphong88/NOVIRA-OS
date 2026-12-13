# NOVIRA Desktop và Bridge ngày 13/12/2026

## Phạm vi

Dev16 là đĩa ghi riêng từ dev13, cài từ Preview 3. UEFI, QEMU TCG, 2 vCPU, RAM 4096 MiB, không card mạng. Dữ liệu thử của tài khoản qa. Không dùng kết quả này để duyệt Preview 4, đĩa P5, phần cứng thật hoặc tính an toàn của ứng dụng lạ. Bằng chứng nằm trong artifacts/qa và không đưa lên GitHub.

| Kiểm tra | Kết quả và bằng chứng |
|---|---|
| Nâng Bridge lab1 lên lab3 | DPKG xác nhận cài đặt. CD chỉ đọc BRIDGE3, đối chiếu SHA-256 gói và hai bộ cài 7-Zip 26.06 x64. |
| App Center khi đăng nhập | Có lúc không phản hồi, sau đó hiện danh mục. Xem dev16-desktop4.png và dev16-files3.png. Kiểm lại trên bản mới. |
| Liên kết EXE và MSI | Bật bằng novira-bridge-associations enable. GIO trả novira-windows-bridge.desktop. Hộp cài đặt GTK bật/tắt chưa thử. |
| Nhấp đúp EXE | Lần QMP chỉ chọn biểu tượng. Hai lần nhấn chuột bằng XTest trong phiên X11 của VM mở hộp xác nhận từ Nemo. PID 4392, dev16-exe3.png. Esc hủy, không có prefix EXE mới hoặc tiến trình wine khi kiểm tra. Không cài EXE trong lần này. |
| Nhấp đúp MSI | XTest trên biểu tượng MSI trong Nemo mở xác nhận PID 4419. Thử đầu bị chặn đúng do thư mục cũ cho phép nhóm ghi. Xem dev16-msi-confirm.png và dev16-msi-result.png. |
| Chạy lại MSI | Chỉ trên dev16, sau khi xác thực chủ sở hữu và đường dẫn thật, đổi quyền hai thư mục ~/.local/share/novira và bridge bên trong từ 0775 thành 0700. Prefix con vốn là 0700. Không thay quyền tự động trong Bridge. PID 4471 mở msiexec.exe /i /tmp/setup.msi, cửa sổ bảo trì dev16-msi3.png. 7-Zip đã có sẵn. Chủ động hủy và kết thúc trình cài, 7zFM.exe vẫn hiện diện. |
| Hủy trong Wine | Lỗi lab3 hiện nguyên lệnh khi nhận mã 66 sau khi hủy. lab6 đã thay thông báo và thêm kiểm thử. Chưa thử lại trên VM. Không coi mọi mã 66 là người dùng hủy. |
| Khôi phục | Sau novira-bridge-associations restore, GIO trả caramos-app-center-windows.desktop cho cả hai tệp. Không còn tệp sao lưu mime.json. DPKG audit không báo lỗi. |

Wine 9.0~repack-4build3 trên i386 và amd64 đều có các DLL tích hợp trong dev16-wine.json. Chỉ kiểm kê tệp. Chưa xác nhận DirectX chạy được hoặc tương thích trình điều khiển. mscoree bị vô hiệu hóa trong Bridge. Không có xác nhận .NET Framework. Tùy chọn Visual C++ từ lab4 chưa thử cài. Chưa duyệt đưa Wine hoặc bộ cài Microsoft vào ISO. Chưa xác nhận Zalo PC, HTKK, iTaxViewer, tạo lối tắt, cập nhật hoặc gỡ cài đặt từ lab6.

## Kiểm thử Desktop tiếp theo

Dev17 đã tạo từ đĩa dev14 Preview 4 và sao chép UEFI vars, chưa khởi động. Giữ nguyên đĩa cha. Đĩa CD kiểm thử được tạo bằng python -B tools/customos/qa-preview4-media.py --p5-lab. Không ghi CD này ra USB để khởi động.

```powershell
./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview4-cinnamon-amd64.iso -DiskName customos-dev17-install.qcow2 -SerialSocket -VirtualClock -ReviewMedia customos-packages-p5.iso -ReviewSHA256 0d016793da39c2e62af071e2886a71b669bb0c31fa5ebd0c13ddc47ed0220193
```

Kiểm tra quota trước khi chạy. Trong VM xác nhận đúng nhãn NOVIRA_P5_LAB, gắn CD chỉ đọc và kiểm tra SHA256SUMS. Xác minh phiên bản cũ và mô phỏng giao dịch ngoại tuyến. Chỉ nâng customos-desktop-defaults và customos-branding-runtime. Không cài gói dành riêng cho Live hoặc Ubiquity. Chạy installed.py --p5-lab trên VM, kiểm tra DPKG và reboot. Khi lỗi, giữ log và quay về đĩa cha bằng đĩa con mới.

Thử cả người dùng đã có cấu hình lẫn tài khoản QA mới. Cần ảnh đăng nhập, Start, tìm kiếm cục bộ, ghim và bỏ ghim, Super+E, R, D, I, L, Shift+S kết hợp Super, Ctrl+Shift+Esc, Alt+Tab, Super+mũi tên, F2, sáng/tối và chuyển bộ gõ. Kiểm tra tìm kiếm không tiết lộ mục bị ẩn và giữ thiết lập riêng. Đo phản hồi App Center. Không dùng kết quả nâng cấp thay cho kiểm thử cài mới từ ISO.
