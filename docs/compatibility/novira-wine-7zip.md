# Thử EXE và MSI trên NOVIRA Preview 3

Ngày 13/12/2026. Kiểm tra riêng Wine, chưa tích hợp Windows Bridge vào ISO. Dùng [Preview 3](novira-preview3.md) đã cài và reboot, VM UEFI dev10 ngoại tuyến, QEMU TCG 2 vCPU, 4 GiB, ổ ghi riêng dựa trên dev9. Không khởi động lại dev9 khi còn dùng lớp ghi này.

## Môi trường và cách lặp lại

1. Dùng [7-Zip 26.06 x64](https://www.7-zip.org/download.html) vì cùng phiên bản có [hai dạng gói chính thức](https://github.com/ip7z/7zip/releases/tag/26.06). SHA-256 của hai tệp và năm gói Ubuntu nằm trong [qa-wine-media.py](../../tools/customos/qa-wine-media.py). Dùng chỉ mục amd64 Noble universe đối chiếu InRelease bằng gpgv. Bản Packages đã kiểm tra có SHA-256 687ffc969e7700137677b9cfe2f614ee2d638052a91a7c9bf31f3f6a3040a99a.
2. Dựng CD thử cục bộ từ artifacts/qa/windows9, gắn chỉ đọc vào dev10, mount tại /mnt với ro,nodev,nosuid,noexec. Kiểm tra SHA256SUMS trong khách. APT mô phỏng với --no-download báo lỗi truy xuất. Bỏ cờ này trong VM không có NIC, dùng apt-get -s --no-install-recommends --no-remove install /mnt/*.deb. Cài sau khi thấy đúng 5 gói local-deb, không nâng cấp hoặc gỡ. Wine 9.0~repack-4build3 amd64.
3. Chỉ trong VM đã xác minh, tạo /run/novira-wine-lab do root sở hữu chứa dev10. Trong phiên đồ họa của qa (UID 1000), dùng [qa-wine7z.sh](../../tools/customos/qa-wine7z.sh) với đối số exe hoặc msi, lần lượt install, check, gui rồi uninstall sau khi đóng cửa sổ. Prefix riêng, không coi đó là sandbox. Không chạy Wine bằng root.

## Kết quả

| Kiểm tra | EXE /S | MSI qua msiexec /qn |
|---|---|---|
| Cài, chạy 7z.exe 26.06 x64 | PASS | PASS |
| Tạo, kiểm tra, giải nén sample.7z, so từng byte Tài liệu.txt (44 byte) | PASS | PASS |
| 7zFM tiếng Việt | PASS | PASS khi mở lại. Lần đầu trả 0 nhưng chưa thấy cửa sổ trong lúc màn hình chờ hoạt động. Chưa xác định nguyên nhân. |
| Dung lượng prefix theo du -sh trước gỡ | 697 MiB | 700 MiB |
| Gỡ, kiểm tra thư mục chương trình biến mất và dữ liệu còn nguyên | PASS | PASS |
| RSS tiến trình 7zFM, %CPU trung bình theo ps, thời gian đã chạy | 40000 KiB, 8,1%, 126 s | 40164 KiB, 17,4%, 60 s |

Số đo từng tiến trình dưới giả lập, thời điểm khác nhau, không dùng so sánh hiệu năng hay đánh giá RAM nhàn rỗi. Bằng chứng cục bộ tại artifacts/qa gồm dev10-roundtrip.log, dev10-7z-exe.png, dev10-7z-msi-retry.png, dev10-exe-gui.log và dev10-msi-gui.log.

Sau gỡ, SHA-256 của cả bốn tệp gốc và giải nén ở hai prefix đều là bb0bae74958df23b32c6c586a392978b46bee3e23c3013c2786d5e0a3eacd1d3 (dev10-removed.log). Không xóa prefix.

## Giới hạn

- Cả hai prefix báo thiếu syswow64/rundll32.exe (c0000135). Chỉ thử x64. [Zalo PC](https://zalo.me/pc) chuyển đến ZaloSetup-26.11.12.exe, đọc đầu PE thấy Machine 0x014c (x86), chưa chạy. Cần thử bộ phụ thuộc 32-bit riêng.
- [Cổng thuế](https://dichvucong.gdt.gov.vn/tthc/trogiup/views) dẫn đến Fshare cho HTKK và iTaxViewer. Chưa xác minh gói, chưa chạy. MISA SME chưa thử.
- xdg-mime xác định application/vnd.microsoft.portable-executable và application/x-msi đều mở caramos-app-center-windows.desktop. [Trình hiện tại](novira-windows-bridge-audit.md) chỉ gợi ý. Chưa kiểm thử nhấp đúp, shortcut, cập nhật, gõ Lotus trong Wine, in hay mở lại sau reboot.
