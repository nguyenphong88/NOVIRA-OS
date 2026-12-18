# Preview 10 R5 · Ứng dụng Windows

## Ảnh thử nội bộ ngày 19/12/2026

`artifacts/customos/NOVIRA-0.1-preview10-r5-cinnamon-amd64.iso` có 5.603.514.368 byte, SHA-256 `b99e4ce83fefacfa96c5870f8a12ace20417d4e0d9b75650419f76a2519dcd8f`. Đã so khớp sau khi chép về máy chủ. Manifest gồm 2.222 gói, khớp cả danh sách gỡ. Xem `artifacts/customos/novira-preview10-r5-meta/` và tệp metadata-verification.json cạnh ISO. Trạng thái trong tệp JSON chỉ phản ánh lúc xuất ảnh.

Trên builder13, chạy lại từ đầu đã qua kiểm tra GTK, hủy mở EXE/MSI, xác minh ảnh và đối chiếu gói. Đã xác minh nguồn PPA tắt và chỉ mục cũ không còn trên ảnh. Chưa xác minh đường nâng cấp bảy gói, lưu lượng mạng hay an toàn phát hành. Máy dựng tắt sau khi xuất. Log máy dựng có cảnh báo ghi MSR khi dừng sau dòng Power down, tiến trình và hai cổng đã đóng.

Không chép tệp trực tiếp lên FAT32 vì riêng squashfs đã 4.897 MiB. Cần công cụ ghi ảnh đĩa và USB thử riêng. Chưa thử cài mã hóa. Log dựng còn cảnh báo cryptsetup không xác định root của lớp overlay và xorriso về nhãn đĩa.

## Phạm vi thử

Mở **Kho ứng dụng → Ứng dụng Windows**. Nút làm mới đọc lại các bản cài của tài khoản hiện tại. Gói giao diện `0.1.9~dev1` dùng danh mục Linux hiện có. Gói `novira-bridge-inventory 0.1~qa1` đọc thông tin của Bridge lab12.21 và trả JSON qua stdout. Chỉ nhận diện phiên bản khi khớp cả môi trường cài đặt và tệp thực thi đã kiểm chứng. Nếu Bridge đang giữ khóa, trang có thể chỉ hiện mã bản cài và trạng thái bận. Biểu tượng dùng chung, chưa có ảnh riêng từng ứng dụng.

R5 chưa cho cập nhật ứng dụng thật. Không dùng trạng thái không xác định để kết luận người dùng đang chạy bản mới nhất. Không thử trên tài khoản Zalo thật. Các bộ cài, tệp mẫu và công cụ kiểm thử không thuộc gói phát hành.

## Bằng chứng NOV-010

Dev36 BIOS WHPX và dev37 UEFI TCG không NIC, 2 vCPU, 4 GiB. Cả hai có LIVE_CHECKS_OK và Casper báo pass, không có tệp sai checksum. Trên dev37, đã mở mục Ứng dụng Windows từ thanh bên, ảnh `artifacts/qa/p10/r5-37-windows.png`.

Dev36 cài trả 0, vda3 EXT4 nhãn NOVIRA, grub.cfg 6.811 byte, machine-id trống trước khi tắt. Đã đăng nhập sau khởi động nguội không gắn ISO. Các kiểm tra `qa-dev24-installed.py --dev36` và `qa-r5-installed-inventory.py` đều đạt với hai thư mục giả quyền 0700. Lỗi riêng **FAILED** khi tạo drive_c 0775 bên trong prefix 0700, phù hợp umask 0002 đo được. Đầu đọc trả 0 thay vì 1 bản cài. Không dùng danh sách trống để kết luận ứng dụng chưa được cài. Bản sửa 52717c1 chưa nằm trong ISO này.

Dev37 cài UEFI trả 0. Vùng EFI ở vda1, mục firmware NOVIRA trỏ đến `\EFI\novira\shimx64.efi`. Vda2 EXT4 nhãn NOVIRA, grub.cfg 6.811 byte, machine-id trống. Đã kiểm tra `Enabled: no` và không tìm thấy chỉ mục PPA cũ. Lọc các dòng finish-install trong syslog thấy archive.ubuntu.com, security.ubuntu.com, packages.linuxmint.com và fcitx5-lotus.pages.dev, không khớp caramos, vietnamlinuxfamily hay caram-os. Máy ảo không có NIC nên không phân giải được máy chủ. Dịch vụ fwupd-refresh cũng báo lỗi. Cần thử riêng khi có mạng và kiểm tra lưu lượng. Sau tắt hẳn đã khởi động đúng ổ dev37 không gắn ISO đến màn hình đăng nhập, ảnh `artifacts/qa/p10/r5-37-disk.png`.

Dev37 đã đăng nhập bằng tài khoản thử. Trước lúc hình nền hiện ra có khung hình đen với taskbar (`r5-37-desktop.png`). Cần đo riêng trên máy thật. Đã mở trang Ứng dụng Windows trên hệ vừa cài (`r5-37-installed-windows.png`). Trước khi cài bản vá, `python3 -IB qa-dev24-installed.py --dev37` trả đủ 47 mục OK, `python3 -IB qa-r5-installed-inventory.py` đạt với hai thư mục giả. Máy thử không chứa dữ liệu người dùng.

Đã dọn lớp dựng tạm builder13 sau khi đối chiếu ảnh và log trên máy chủ, kiểm tra ổ không lỗi và 41 tiêu đề qcow2 không có ổ phụ thuộc. Giữ builder12 và toàn bộ chuỗi nền. Lần dựng thử tiếp theo dùng mã máy mới, không ghi đè ảnh hiện tại.

- Mã giao diện `c20d047`, App Center gốc `2ff73bb`, bộ đọc từ nhánh Bridge `3de0d20`. Chỉ lấy `appcenter_v1.py`, không nhập thay đổi khác từ nhánh Bridge. Bộ đọc phụ thuộc các mô-đun đã có ở lab12.21.
- Trên builder12 Linux, 4 kiểm thử đầu đọc, 20 giao diện và chính sách, 6 manifest và 26 cô lập APT đạt. Bản sao hai DEB và log ở `artifacts/qa/p10/nov010-r5/verified-inputs`. Băm hai gói khớp các giá trị ghim trong `guest-p10.sh`.
- Hai bộ cài tải từ máy chủ Zalo, chữ ký Authenticode hợp lệ, cùng chứng chỉ VNG GROUP JSC có thumbprint `6C794B914539D093D0E656BAB75F6723A3DD0CCA`. SHA-256 khớp manifest [26.11.11](https://github.com/microsoft/winget-pkgs/blob/master/manifests/v/VNGCorp/Zalo/26.11.11/VNGCorp.Zalo.installer.yaml) và [26.11.12](https://github.com/microsoft/winget-pkgs/blob/master/manifests/v/VNGCorp/Zalo/26.11.12/VNGCorp.Zalo.installer.yaml). Tệp thử thành công của bản cũ có tiền tố `nov010-`. Bản tải dở đã loại.
- Đã chạy lại ba kiểm thử bàn giao trên Windows ở nhánh Bridge `169771b`. Các tình huống đổi phiên bản được đề nghị, ngắt giữa chừng, giữ tệp mẫu và phục hồi đều là mô phỏng. Mã này chưa nằm trong lab12.21. [ACW-03](../architecture/novira-bridge-updates.md) **FAILED** trên bản sao ở dev26 vì bộ cài thật 26.11.12 tự gọi gỡ 26.11.11. Không chạy cập nhật trên dữ liệu cá nhân.
- Đã thử riêng mã nguồn App Center cho lần đóng gói sau. Bộ đọc giữ phiên bản đã cài nhưng bỏ thông báo mới nhất và có bản mới khi chưa có quy trình xác thực cập nhật. Cả 5 bài `test_bridge_client.py` đạt trong thư mục tạm trên dev37 Live. Windows đạt 4, bỏ qua bài đường ống POSIX. Mã mới này chưa nằm trong R5 hoặc DEB qa2.

| Phiên bản | SHA-256 bộ cài |
| --- | --- |
| 26.11.11 | `65ccc7667d2da32a8eaea8cb26b793573455bed9e61e893cf699a52236831c9f` |
| 26.11.12 | `dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8` |

## Bản vá riêng cho R5

Trong `artifacts/customos/novira-preview10-r5-fix/`, mở `novira-bridge-inventory_0.1~qa2_all.deb` bằng trình cài gói trên máy đã cài R5. Đóng rồi mở lại Kho ứng dụng, chọn **Ứng dụng Windows → Làm mới**. Gói này thay đúng một tệp đọc danh sách. Không cài lại Bridge, không chạy Wine, không đổi quyền thư mục hay dữ liệu của người dùng. Không tự sửa quyền các thư mục bị bỏ qua.

- SHA-256 của DEB là `e2347e12c45689139c011d0c483753c306a738f3407bae5c6b34ce1cad74e6ed`. Kiểm tra bằng `sha256sum -c SHA256SUMS` trong thư mục bản vá. DEB thử cục bộ chưa ký. Khi cần quay lại bản trong ISO, dùng `sudo dpkg -i rollback/novira-bridge-inventory_0.1~qa1_all.deb`. Hạ phiên bản sẽ đưa lỗi cũ trở lại.
- Để dựng bản vá, chép [mã qa2](../../custom/app-center/inventory/appcenter_v1.py) từ bản nguồn hiện tại, giữ LF, đặt tên `appcenter_v1-qa2.py` cạnh `incoming/` trên máy dựng. Tệp khớp bản `52717c1` của Bridge. Chạy `bash tools/customos/guest-r5-inventory-fix.sh` từ bộ công cụ hiện tại. Builder14 đã dựng hai lần cùng mã băm, tắt sau khi xuất. Vẫn có cảnh báo MSR sau Power down.
- Dev36 và dev37 đã nâng từ qa1 lên qa2 bằng dpkg. Tệp cài khớp SHA-256 `4c96d4cf68328ba7e26f97e26ec5ee84f7fced3bc041af77af6e85677662805a`. `python3 -IB qa-r5-installed-inventory.py --qa2` nhận hai bản cài mẫu, phân biệt khóa bận, nhận drive_c 0775 trong prefix 0700 và bỏ qua drive_c 0777 hoặc prefix 0755. `dpkg --audit` không báo lỗi. Dev37 đã hạ về qa1, khớp băm tệp ban đầu 7c7e45d4, thử lại bài gốc đạt. Chưa thử cài bằng giao diện hay nâng cấp Zalo trên R5.
- Nhóm Bridge đã nhận diện Zalo, HTKK và CRM trên dev26 với lab12.25. Không suy rộng kết quả đó sang R5, nơi lab12.21 chưa có dấu nhận diện CRM. Hai bản Zalo dùng mã lối tắt cũ khác nhau. Cần kiểm tra cả đích mở và ghim sau nâng cấp, ngoài so sánh dữ liệu trên bản sao.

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
