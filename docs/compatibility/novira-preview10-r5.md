# Preview 10 R5 · Ứng dụng Windows

## Phạm vi thử

Mở **Kho ứng dụng → Ứng dụng Windows**. Nút làm mới đọc lại các bản cài của tài khoản hiện tại. Gói giao diện `0.1.9~dev1` dùng danh mục Linux hiện có. Gói `novira-bridge-inventory 0.1~qa1` đọc thông tin của Bridge lab12.21 và trả JSON qua stdout. Chỉ nhận diện phiên bản khi khớp cả môi trường cài đặt và tệp thực thi đã kiểm chứng. Nếu Bridge đang giữ khóa, trang có thể chỉ hiện mã bản cài và trạng thái bận. Biểu tượng dùng chung, chưa có ảnh riêng từng ứng dụng.

R5 chưa cho cập nhật ứng dụng thật. Không dùng trạng thái không xác định để kết luận người dùng đang chạy bản mới nhất. Không thử trên tài khoản Zalo thật. Các bộ cài, tệp mẫu và công cụ kiểm thử không thuộc gói phát hành.

## Bằng chứng NOV-010

- Mã giao diện `c20d047`, App Center gốc `2ff73bb`, bộ đọc từ nhánh Bridge `3de0d20`. Chỉ lấy `appcenter_v1.py`, không nhập thay đổi khác từ nhánh Bridge. Bộ đọc phụ thuộc các mô-đun đã có ở lab12.21.
- Trên builder12 Linux, 4 kiểm thử đầu đọc, 20 giao diện và chính sách, 6 manifest và 26 cô lập APT đạt. Bản sao hai DEB và log ở `artifacts/qa/p10/nov010-r5/verified-inputs`. Băm hai gói khớp các giá trị ghim trong `guest-p10.sh`.
- Hai bộ cài tải từ máy chủ Zalo, chữ ký Authenticode hợp lệ, cùng chứng chỉ VNG GROUP JSC có thumbprint `6C794B914539D093D0E656BAB75F6723A3DD0CCA`. SHA-256 khớp manifest [26.11.11](https://github.com/microsoft/winget-pkgs/blob/master/manifests/v/VNGCorp/Zalo/26.11.11/VNGCorp.Zalo.installer.yaml) và [26.11.12](https://github.com/microsoft/winget-pkgs/blob/master/manifests/v/VNGCorp/Zalo/26.11.12/VNGCorp.Zalo.installer.yaml). Tệp thử thành công của bản cũ có tiền tố `nov010-`. Bản tải dở đã loại.
- Đã chạy lại ba kiểm thử bàn giao trên Windows ở nhánh Bridge `169771b`. Các tình huống đổi phiên bản được đề nghị, ngắt giữa chừng, giữ tệp mẫu và phục hồi đều là mô phỏng. Mã này chưa nằm trong lab12.21. [ACW-03](../architecture/novira-bridge-updates.md) vẫn phải thử trên hai bản Zalo thật.

| Phiên bản | SHA-256 bộ cài |
| --- | --- |
| 26.11.11 | `65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f` |
| 26.11.12 | `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8` |

## Dựng lại

Trong lần chạy đầu, tài khoản thử thừa hưởng `SUDO_UID` và bị từ chối. Đã tách môi trường, chạy vòng sự kiện GTK và tạo đúng thư mục riêng 0700 cho bản cài giả. Trên builder12, `gtk-third.log` ghi nhận chọn mục qua thanh bên, danh sách trống, bản cài chưa rõ phiên bản, khóa bận và chuyển nội dung sang tiếng Anh bằng bộ đọc thật. Hai trường hợp thiếu Bridge và lỗi đọc dùng lỗi giả lập. Chạy Xvfb, bỏ qua bước dò gói Linux của phiên người dùng, chưa kiểm tra đầy đủ trên Cinnamon. Không nới quyền của bộ đọc.

1. Chạy `python -B tools/customos/r5-inputs.py artifacts/qa/p10/r5-new` với thư mục đích chưa có và đủ các commit cục bộ. Không lấy tệp từ thư mục làm việc của người khác. Đối chiếu lại SHA-256 sau khi chuyển hai gói nguồn sang máy dựng.
2. Dùng ổ ghi mới dựa trên builder6. Builder10 WHPX và builder11 TCG bị lỗi IO-APIC trước khi vào Linux. Builder12 dùng TCG, đồng hồ ảo và HPET mặc định. Không dùng builder9. Giữ riêng thư mục `~/p10-r5-check`, chép từ `~/p10-r3b-check` thư mục live7b và ba gói novira-device-manager, novira-wine-zalo-lab, mesa-vulkan-drivers i386.
3. Giải nén source.tgz và packages.tar trong thư mục R5. Chạy `bash tools/customos/guest-r5-apps.sh` bằng tài khoản builder. Chép guest-p10.sh, guest-custom-repack.sh, guest-p9-smoke.sh, guest-p10-media.sh và qa-r5-windows.py từ tools/customos vào thư mục R5, giữ LF.
4. Đã tắt builder12 theo quy trình Linux và dùng `p10-builder.ps1 -Run 13 -Whpx` để kiểm tra ổ nền rồi tạo lớp ghi mới. Chỉ trên máy dựng biệt lập, chạy lần lượt các lệnh dưới đây từ thư mục R5 và dừng nếu lệnh nào lỗi. Giữ riêng log lần lỗi. Chạy thử lại phải dùng lớp ghi mới. Script chẩn đoán guest-r5-gtk-retry.sh không tạo smoke.ready.

```bash
set -e
sudo -n unshare --mount --net --propagation private bash guest-p10.sh smoke r5 >smoke.log 2>&1
grep -F R5_GTK_WINDOWS_OK smoke.log
sudo -n unshare --mount --net --propagation private bash guest-p10.sh iso r5 >iso.log 2>&1
sudo -n unshare --mount --net --propagation private bash guest-p10-media.sh r5 >media.log 2>&1
grep -Fx MEDIA_CHECK_OK media.log
```

5. Chỉ xuất bằng export-p10.ps1 sau khi kiểm tra ảnh. Dùng dev36 BIOS và dev37 UEFI không NIC, mỗi máy một ổ trống 64 GiB. Kiểm tra Live trước khi cài, tháo ISO rồi khởi động nguội, chạy qa-dev24-installed.py với đúng số máy. Luôn đối chiếu bằng chứng trên ảnh mới, không dùng kết quả R4 thay thế.
