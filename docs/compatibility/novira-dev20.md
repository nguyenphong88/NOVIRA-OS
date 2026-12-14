# Windows Bridge · dev20 · 14/12/2026

QEMU TCG, UEFI 2 vCPU 4 GiB, không NIC. Đĩa con dev13 từ Preview 3, Wine 9.0~repack-4build3 amd64 và i386. Tài khoản thử bridgeqa UID 1001, không có nhóm sudo, đăng nhập LightDM riêng. Màn hình đen kéo dài lúc đăng nhập. Sau khi đổi Virtual-1 sang 1024×768 đã thấy Cinnamon. Chưa xác định nguyên nhân. Ảnh QA cục bộ nằm trong artifacts/qa.

## Từ lab1 tới lab7

Đối chiếu đĩa chỉ đọc, chạy APT mô phỏng, DPKG nâng đúng một gói. Không có prefix cũ trong tài khoản mới. Bật liên kết bằng novira-bridge-associations enable. GIO nhận application/vnd.microsoft.portable-executable và application/x-msi. Nhấp đúp 7z2606-x64.exe trong Nemo rồi Esc, tiến trình thoát, chưa tạo prefix hoặc chạy wineserver64. Xem dev20-exe-confirm.png.

MSI mở hộp xác nhận rồi lỗi 53. Log ghi wineboot timeout, thiếu syswow64/kernel32.dll. Mở lại vẫn lỗi. Chẩn đoán với Wine64 vào wizard rồi gặp X_ShmPutImage BadValue, tiến trình trả 0 nhưng không có 7zFM.exe. Hai kiểm tra này FAILED. Giữ dữ liệu thử riêng trong lab7-prefixes. Có thể tái hiện máy giả lập khởi tạo chậm, chưa đo trên máy thật.

## Lab8

Gói ebdaf746eab2da56add7e7a64486b5d751f8d3f564d45116434270ecf6fa80f3. Đĩa QA chỉ đọc customos-packages-lab8.iso có SHA-256 a3ee9fb51eb8f9b8d4d241845327ba80293e87b9f252e6efcab803bf66afaa8f. Không phân phối đĩa QA. Linux 19/19 kiểm thử, Windows 16 đạt, 3 bỏ qua. Mô phỏng nâng một gói, không gỡ. DPKG nâng từ lab7, audit trống.

| Ca thử | Quan sát |
|---|---|
| MSI 7-Zip x64 26.06 từ Nemo | dev20-lab8-msi2.png xác nhận. Khởi tạo thư mục mới, dev20-lab8-wizard.png mở wizard. Thiếu ảnh WixUI và có mô tả mẫu trong dev20-lab8-setup.png. |
| Cài mới MSI | dev20-lab8-installed.png tới Finish, xác nhận Program Files/7-Zip/7zFM.exe 1.001.472 byte. |
| Lối tắt | Chọn tệp qua GTK. dev20-added.png, desktop-file-validate thành công. Chạy qua gio launch, xác nhận dev20-confirm7.png, thấy trình quản lý 7-Zip tiếng Việt dev20-zip-open.png. Chưa bấm trực tiếp mục Start. |

Không kết luận ứng dụng tương thích đầy đủ. Chưa kiểm tra nhập Lotus, dữ liệu thật, cập nhật, in, hồ sơ có chữ ký hoặc phần cứng thật. Không đưa bộ cài Microsoft vào ISO. X11 dùng chung, chế độ thử ngoại tuyến. Bộ lọc shmget có thể ảnh hưởng ứng dụng cần SysV IPC. Giao diện Wine vẫn hiện trong lúc chuẩn bị. Không suy ra trạng thái cài chỉ từ mã tiến trình.

## EXE, gỡ ứng dụng và liên kết

Nhấp đúp EXE trong Nemo, xác nhận x64, cài mới 7-Zip 26.06 trong môi trường riêng. Xem dev20-execonfirm8.png, dev20-exe-wizard.png, dev20-exe-finish.png. Cả hai 7zFM.exe có SHA-256 a12710799d5cb9b3076b86dd0f92d4a503b7062bc3efac62b7f4cb8a74e05931. Mỗi drive_c khoảng 1,3 GiB. Đã chạy bản MSI qua lối tắt. Chưa mở riêng bản EXE sau cài.

Quản lý → chọn EXE 9b697f65ecc2 → Gỡ hoặc sửa → xác nhận → Remove → Uninstall. dev20-removed.png, p4-dev20-retain.log. 7zFM.exe trong môi trường EXE đã mất, hai tệp QA-only.txt vẫn đúng SHA-256, bản MSI không đổi. Lỗi UX dev20-last.png, Wine uninstaller đóng với mã 1 sau khi đã gỡ, Bridge hiện cảnh báo chung và danh sách chưa làm mới. Không suy diễn thành công hoặc thất bại chỉ từ mã 1. Cần xử lý riêng trạng thái sau khi đóng trình quản lý. Danh sách Bridge là danh sách môi trường còn dữ liệu.

CLI restore trả hai MIME về caramos-app-center-windows.desktop và bỏ bản sao mime.json. Sau khi đóng không có tiến trình Bridge, Wine hoặc bwrap của UID 1001. Chưa thử bật tắt qua GTK, VC14, ứng dụng x86 thực tế hoặc bản cài từ ISO mới. Chưa đạt điều kiện tích hợp ISO.
