# NOVIRA Preview 4 — đối chiếu bản vá ngày 13/12/2026

**Chặn phát hành.** Cần cập nhật hệ nền trên máy thử có điểm khôi phục, đối chiếu lại sau khởi động và hoàn tất [các bước kiểm tra bảo mật](novira-release-review.md).

Sàng lọc ngoại tuyến theo [USN OVAL của Canonical](https://documentation.ubuntu.com/security/security-updates/oval/), tạo ngày 11/12/2026 lúc 09:11:34. Đây là phép so sánh ngưỡng phiên bản theo tên gói nhị phân. Chưa xác nhận điều kiện áp dụng từng thông báo, nguồn thực tế của từng gói, bản vá do Mint đưa vào hoặc các vấn đề chưa có bản vá. Số liệu không thể quy đổi thành số CVE.

| Phạm vi | Tổng gói | Dưới mốc Noble | Dưới mốc ESM Apps | Có ngưỡng nhưng không thấp hơn | Thiếu quy tắc DPKG phù hợp |
|---|---:|---:|---:|---:|---:|
| Live | 2.077 | 393 | 39 | 89 | 1.556 |
| Dev14 đã cài | 1.971 | 392 | 39 | 89 | 1.451 |

Hai kênh không trùng gói trong lần đo này. Hai danh sách đều có 153 nhóm nguồn Noble và 16 nhóm ESM Apps cần xem xét. Tên nguồn và kênh lấy từ chú thích quy tắc Ubuntu. Xác nhận nguồn cài bằng DPKG và APT trước khi thay đổi. Không tự bật Ubuntu Pro. Kiểm tra cách cung cấp bản vá hoặc thay thế các gói thiếu kênh cập nhật phù hợp. Live có thêm `libparted-fs-resize0t64:amd64` trong nhóm cần đối chiếu.

## Thứ tự xử lý

1. Xác minh chuỗi tin cậy của kho và trình cập nhật, trước hết là [APT](https://ubuntu.com/security/notices/USN-8996-1). Xem lại toàn bộ giao dịch cập nhật do APT đề xuất trong VM. Đối chiếu cả sudo và systemd theo [bằng chứng dev14](novira-release-review.md).
2. Rà soát 33 gói nhị phân có ít nhất một thông báo mức High trên cả hai bản. Mười nhãn nguồn gồm accountsservice, apt, brotli, dbus, glibc, inetutils, kmod, openssl, rsync, webkit2gtk. Theo mức cao nhất của thông báo cho mỗi gói, còn 365 Medium và 33 Low trên dev14, 366 Medium và 33 Low trên Live. Mức này không mô tả khả năng khai thác trên máy cụ thể.
3. Kiểm tra riêng kernel, Mint, PPA và phần mềm ngoài DPKG. Mỗi ảnh có `linux-image-6.14.0-37-generic` và `linux-image-generic-hwe-24.04`. Trong chín ngưỡng của nhánh suy ra linux-hwe-6.14, mốc ABI cao nhất là 37 theo [USN-7921-1 ngày 10/12/2025](https://ubuntu.com/security/notices/USN-7921-1). Mốc này không bảo đảm nhánh cũ vẫn được bảo trì. Cần đối chiếu [vòng đời HWE](https://ubuntu.com/kernel/lifecycle), phiên bản ứng viên của gói meta trong kho tin cậy, kernel đang chạy và kernel Live sau khi dựng lại. Các phép kiểm tra uname, Livepatch và logic tổ hợp OVAL nằm ngoài bộ so sánh gói. Kernel vẫn được ghi vào nhóm thiếu quy tắc DPKG.

## Tái lập

Chạy tại gốc dự án trong môi trường có python-debian 1.1.1. Công cụ chỉ đọc tệp đầu vào và xuất JSON ra stdout. Không gửi danh sách gói đi.

```text
python tools/customos/test_qa_usn.py
python tools/customos/qa-usn.py artifacts/qa/noble-p4.usn.xml.bz2 artifacts/qa/dev14-installed.txt
python tools/customos/qa-usn.py artifacts/qa/noble-p4.usn.xml.bz2 artifacts/customos/novira-preview4-meta/filesystem.manifest
```

Bốn kiểm thử dữ liệu giả đạt. Trên hai danh sách thực, các cặp phiên bản và thông báo, danh sách chưa đối chiếu cùng 301 tham chiếu bỏ qua trong phép so sánh DPKG khớp kết quả trước. Không có thay đổi trên VM hay ISO trong bước này.

| Đầu vào | SHA-256 |
|---|---|
| USN Noble | `0555d21a7964e6351a0ec67735f704ecbbe2942399df5e4868448065c9fa3a18` |
| dev14-installed.txt | `5ac4d777b8dc4d67269ddf23479bad142808a5cec03672606ebc384b6ae5455d` |
| filesystem.manifest | `f5f2beb83c08d4f20248acc178e87fa62399a370096d8a01f2d8eea29fcb7105` |
