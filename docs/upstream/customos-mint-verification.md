# Xác minh manifest Linux Mint 22.3 Cinnamon

Ngày: 2026-12-09 (Asia/Saigon). **PASS: chữ ký manifest**. **NOT RUN: checksum ISO tải về, boot, installer**. Bước này không tải ISO.

## Nguồn chính thức

- Trang edition Cinnamon 22.3: https://linuxmint.com/edition.php?id=326
- Quy trình và fingerprint: https://linuxmint.com/verify.php chuyển đến https://linuxmint-installation-guide.readthedocs.io/en/latest/verify.html
- Manifest: https://mirrors.edge.kernel.org/linuxmint/stable/22.3/sha256sum.txt
- Chữ ký: https://mirrors.edge.kernel.org/linuxmint/stable/22.3/sha256sum.txt.gpg
- Public key tải từ HTTPS Ubuntu keyserver bằng full fingerprint: `https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x27DEB15644C6B3CF3BD7D291300F846BA25BAE09`.

Linux Mint công bố fingerprint `27DEB15644C6B3CF3BD7D291300F846BA25BAE09` trong hướng dẫn chính thức. Đã đối chiếu fingerprint key nhập vào keyring riêng với nguồn này; không suy ra tin cậy chỉ từ tên/email trên key.

## Kết quả GPG thực tế

File đã lưu nguyên byte trong `artifacts/mint/`:

- `sha256sum.txt`
- `sha256sum.txt.gpg`
- `linuxmint-iso-signing-key.asc`
- Keyring riêng: `gnupg/`.

GPG trả exit code 0:

```text
GOODSIG 300F846BA25BAE09 Linux Mint ISO Signing Key <root@linuxmint.com>
VALIDSIG 27DEB15644C6B3CF3BD7D291300F846BA25BAE09 2026-01-11 1768138182 0 4 0 1 10 00 27DEB15644C6B3CF3BD7D291300F846BA25BAE09
```

Signature timestamp: 2026-01-11 13:29:42 UTC (20:29:42 Asia/Saigon). GPG báo keyring trust `unknown` vì không đặt ownertrust; hướng dẫn Mint nói cảnh báo này là bình thường. Fingerprint đã được xác thực riêng với tài liệu Mint.

## Hash ISO được manifest đã ký xác thực

```text
a081ab202cfda17f6924128dbd2de8b63518ac0531bcfe3f1a1b88097c459bd4 *linuxmint-22.3-cinnamon-64bit.iso
```

Hash trên là giá trị **mong đợi**. Agent này chưa tải hoặc đo hash một file ISO. Root phải tính SHA256 file ISO hoàn chỉnh trong guest và đối chiếu trước build/remaster; không dùng hash xuất bản như bằng chứng đã tải thành công.

## Tái kiểm tra trên host

GPG có sẵn tại `C:\Program Files\Git\usr\bin\gpg.exe`; không cài phần mềm vào host. MSYS GPG sử dụng đường dẫn `/e/customOS/...` và cần thoát sandbox do lỗi shared-object MSYS của môi trường.

```powershell
& 'C:\Program Files\Git\usr\bin\gpg.exe' --homedir /e/customOS/artifacts/mint/gnupg --batch --status-fd 1 --verify /e/customOS/artifacts/mint/sha256sum.txt.gpg /e/customOS/artifacts/mint/sha256sum.txt
```

Không sửa keyring người dùng, không dùng private key, không chạy ISO hoặc script từ mạng trong bước này.
