# Đánh giá v0.1 tại Preview 7

Mốc đối chiếu cdf505d. Ước lượng kỹ thuật, không quy đổi thành thời gian còn lại. Trọng số do nhóm triển khai chọn dựa trên công sức và rủi ro. Chấm một phần khi mới có mã, tăng điểm khi có bằng chứng chạy thực, giữ lại điểm cho đến khi kiểm tra lại đúng phiên bản. Mọi điều kiện nghiệm thu bắt buộc vẫn áp dụng riêng. Không cộng điểm cho các tính năng v0.2, v0.3, USB Token thật hoặc Windows Bridge giai đoạn 2 và 3.

| Nhóm | Điểm / trọng số | Bằng chứng và phần còn thiếu |
|---|---:|---|
| Môi trường, lịch sử, baseline | 9 / 10 | Build gốc, Live và đĩa BIOS, pin nguồn. Chưa chốt quyền phân phối toàn bộ tài sản. |
| ISO, cài đặt và khởi động | 8 / 15 | dev5 trên lớp dev6 đạt kiểm tra sau cài và reboot. Preview 7 UEFI Live đạt, chưa cài và boot từ đĩa. Thiếu kiểm tra BIOS, EFI, Back và shutdown. |
| Desktop và nhận diện | 13 / 18 | Plymouth, ảnh nền, menu, Nemo, Settings sáng/tối trên VM. Còn nhãn tài khoản Live, menu và phím tắt, trải nghiệm sau nâng cấp. |
| Tiếng Việt và ngôn ngữ | 6 / 10 | Fcitx5, Lotus và thử hai ngôn ngữ theo tiến trình. Chưa chuyển toàn phiên, thiếu Telex/VNI trên từng framework. |
| Kho và ứng dụng | 5 / 12 | 40 mục Live, recipe. Chưa đủ cài/mở/cập nhật/gỡ ArtCraft, Mister, định dạng, in và metadata ký số. |
| Windows Bridge giai đoạn 1 | 6 / 10 | dev20 lab8 có 7-Zip, lab9.1 thử Hủy, còn kiểm tra lại đúng gói cuối, tích hợp, cài mới và gỡ. |
| Hiệu năng | 1 / 8 | Có mẫu baseline và VM 4 GiB. Chưa đủ hai profile, ZRAM và đo workload đồng nhất trên bản cuối. |
| Cập nhật và phục hồi | 2 / 7 | Chặn một số OTA, còn nguồn gói, catalog ký, Timeshift và thử phục hồi. |
| Riêng tư, giấy phép, QA phát hành | 2 / 10 | Có kiểm tra checksum và đường gửi ticket. Chưa hoàn thành kiểm chứng kết nối, rà soát giấy phép và bộ tiêu chí phát hành. |
| Tổng | 52 / 100 | Chưa nghiệm thu v0.1. |

Nếu loại riêng Bridge khỏi thang điểm, các nhóm còn lại đạt 46/90 (51%). Đây là phép so sánh gần đúng với mục tiêu trước khi đẩy Bridge lên sớm. Không thể suy ra độ sẵn sàng phát hành chỉ từ số bài Live đã đạt.

## Sai lệch và cách xử lý

1. Các bổ sung được chủ dự án duyệt gồm NOVIRA, Bridge sớm, Mister, ảnh 4K và phục hồi. Đường kỹ thuật Cinnamon/Mint, ứng dụng native và APT vẫn giữ nguyên. Tiến độ bị lệch về tạo preview trước khi khép thử nghiệm cài lại và nâng cấp. Không cộng kết quả dev5 hay Preview 5 cho Preview 7.
2. ROADMAP và các dòng TASKS cũ chưa theo kịp dev6 và dev22. Giữ lịch sử, lấy báo cáo gần nhất của đúng ISO làm căn cứ. Xem PROGRESS.md ngày 12/12 và 16/12.
3. Lỗi CRLF lab9 lọt vì kiểm tra checksum và chạy unittest chưa gọi trực tiếp hai launcher. Từ lab9.1 giữ LF, kiểm tra shebang, bắt buộc thử launcher trên Linux.
4. PPA CaramOS còn cấp Fcitx5 và Fastfetch. Cần đối chiếu phiên bản, nguồn ký thay thế và kiểm thử gõ trước khi chuyển. Tắt ticket không chứng minh toàn hệ không có kết nối ra ngoài.
5. Phân biệt sửa sau khi đóng gói với nội dung ISO. Nhãn Home và ba launcher dự phòng tiếng Anh chỉ có ở mã nguồn sau Preview 7.

## Thứ tự tiếp tục

Kiểm thử gói Bridge trên VM, xác minh hai kiến trúc và lối tắt. Tích hợp có điều kiện vào nhánh thử, không kèm EXE, MSI hoặc runtime Microsoft. Cài từ ISO mới vào đĩa ảo trống, kiểm tra quay lại trình cài, reboot, EFI, shutdown, ngôn ngữ và dữ liệu. Sau đó khép ArtCraft/Mister, Lite/Standard và phép đo, Timeshift, nguồn gói và rà soát phát hành. Không phát hành công khai ISO thử.

Bằng chứng [Preview 7](../compatibility/novira-preview7.md), [dev20](../compatibility/novira-dev20.md), [mở rộng](novira-extensions.md), [nghiệm thu cập nhật và khôi phục](update-backup-recovery-requirements.md).
