# Bridge lab10 và Preview 7

Ngày 16/12/2026. Không dùng máy hoặc dữ liệu thật. Các vật phẩm bên dưới ở artifacts, không phát hành.

- DEB 0.1~lab10, mã SHA-256 dca11f4e251ec6550035f92600a4cba524aead3dbd401f341d074f2dd4de92cf. Hai bản dựng trên Linux với SOURCE_DATE_EPOCH=1797206400 trùng khớp. 29 kiểm thử Linux đạt. Bốn bài kiểm tra manifest bổ sung đạt trên host. Máy dựng không hỗ trợ thử lớp cách ly theo cấu hình hiện tại.
- NOVIRA-Bridge-lab10-Preview7.zip có SHA-256 488f723317e1a848d82b92e74e2e7a557cfbb84bab9afccd79950c2ca2d6be89. Mở lại ZIP và đối chiếu nội dung. Trong Live kiểm tra thiếu gói bị chặn, để gói đúng cạnh script thì --verify trả 0 và cài vào Live bị chặn. Chưa cài bằng ZIP trên hệ đã cài vào đĩa.
- dev23 dùng Live UEFI Preview 7, SHA-256 3d878d98e57fd860d683398abbc7e92bd75102f36cd7d5d784e5a06dd9bdc222. Hai vCPU QEMU TCG 8 GiB, đĩa ảo 64 GiB trống, chỉ có lo, không đánh giá hiệu năng 4 GiB. CD thử chứa hai bộ cài 7-Zip 26.06 x64 từ danh sách kiểm tra trong qa-wine-media.py. Không kèm trong ZIP.
- Mẫu bwrap chạy true trả 0. Cửa sổ GTK từ DEB giải nén mở và đóng bằng nút Đóng, rc=0, dev23-lab10-main.png. Việc này chưa chạy Wine.
- Lần đầu APT --no-download báo Unable to fetch some archives. Bỏ cờ chỉ trong VM không có NIC. Mô phỏng thành công, 249/249 checksum CD, loại DEB cũ, dùng 248 gói + lab10. Tất cả dòng Inst có local-deb, 138 nâng cấp gồm libc6 và systemd, 111 gói mới, 0 gỡ. SHA-256 kế hoạch d09c5a5327b4e99e7a455f0cab535adcea5fc52152e7eb38ce8ed7c72cceff12 trùng lần hai. Cần phê duyệt riêng kế hoạch kỹ thuật cho cây dựng sau khi đối chiếu bản gói. Không chuyển kế hoạch của Live sang máy người dùng.
- Đã giải nén 249 gói vào RAM. Trong lúc cấu hình locales, kiểm tra bằng GIO từ tài khoản thường ghi nhận cả hai tệp mở qua caramos-app-center-windows.desktop trước khi bật. Sau hai lần enable, cả hai đều trả novira-windows-bridge.desktop. Cần lặp lại sau khi cập nhật cache và cấu hình xong toàn bộ.
- [Rà soát ứng dụng](novira-p7-apps.md) chạy song song trên cùng VM. Không gán kết quả này cho máy thật hoặc ISO mới.

## Còn lại

Chờ đối chiếu kết quả APT, DPKG và trạng thái liên kết cuối. Cần xác nhận mở từ Nemo, hủy không thực thi, cài x64, mở lại từ Start, gỡ, bảo toàn dữ liệu và kiểm tra ứng dụng x86. Zalo, HTKK, iTaxViewer, .NET, DirectX và VC++ chưa được nghiệm thu trên bản này. Không cấp quyền chạy nếu người dùng chưa xác nhận.
