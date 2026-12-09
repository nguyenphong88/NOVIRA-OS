# Xác minh Ubuntu cloud image cho VM build

Ngày: 2026-12-09 (Asia/Saigon). Đây là xác minh toàn vẹn/xuất xứ image build VM, không phải kiểm thử boot hoặc baseline CaramOS.

## Nguồn tin cậy

Tài liệu Ubuntu chính thức công bố fingerprint UEC Image Automatic Signing Key và quy trình checksum:

https://ubuntu.com/docs/public-images/public-images-how-to/verify-image-checksum/

Fingerprint đối chiếu: `D2EB44626FDDC30B513D5BB71A5D6C4C7DB87C81`.

Public key tải qua HTTPS từ:

`https://keyserver.ubuntu.com/pks/lookup?op=get&search=0xD2EB44626FDDC30B513D5BB71A5D6C4C7DB87C81`

## Kết quả thực tế

- Image: `artifacts/vm/ubuntu-24.04-server-cloudimg-amd64.img`.
- Manifest: `artifacts/vm/SHA256SUMS`; chữ ký: `artifacts/vm/SHA256SUMS.gpg`.
- SHA256 đã tính từ image: `04e8f2461a16a44e78a370284471f29616cdd9baf1893df25807b71f985b6c94`.
- Giá trị khớp đúng dòng tên image trong manifest đã xác thực.
- GPG trả `GOODSIG 1A5D6C4C7DB87C81 UEC Image Automatic Signing Key <cdimage@ubuntu.com>` và `VALIDSIG D2EB44626FDDC30B513D5BB71A5D6C4C7DB87C81`.
- Signature timestamp từ GPG: 2026-10-17 UTC. Không suy ra image là bản mới nhất chỉ từ tên file.
- **PASS**: chữ ký manifest và checksum image tại thời điểm kiểm tra. Không có kiểm thử guest, installer hay benchmark trong bước này.

## Công cụ và tái kiểm tra

Dùng GPG sẵn có của Git for Windows: `C:\Program Files\Git\usr\bin\gpg.exe`. Keyring cách ly ở `artifacts/vm/gnupg`; không sửa keyring người dùng hay cài package lên host.

MSYS GPG yêu cầu đường dẫn `/e/customOS/...`; đường dẫn Windows backslash bị hiểu sai. Trong sandbox GPG gặp lỗi tạo MSYS shared object; chạy giới hạn ngoài sandbox đã xác minh thành công.

```powershell
& 'C:\Program Files\Git\usr\bin\gpg.exe' --homedir /e/customOS/artifacts/vm/gnupg --batch --status-fd 1 --verify /e/customOS/artifacts/vm/SHA256SUMS.gpg /e/customOS/artifacts/vm/SHA256SUMS
Get-FileHash -Algorithm SHA256 -LiteralPath E:\customOS\artifacts\vm\ubuntu-24.04-server-cloudimg-amd64.img
```

GPG báo mức tin cậy keyring `unknown` vì không đặt ownertrust; fingerprint được kiểm tra riêng với tài liệu Ubuntu chính thức. Không dùng `--trust-model always`, không nhập private key.
