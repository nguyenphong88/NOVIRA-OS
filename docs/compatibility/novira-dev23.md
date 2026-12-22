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

## Snapshot after lab10

APT completed rc=0 with warnings on unreachable remote fallback sources. Local packages configured, dpkg --audit empty. Wine, wine32:i386 and wine64 all 9.0~repack-4build3. Two restores returned both default handlers to the original ones. After package triggers a repeat enable and GIO verification succeeded. Test media NOVIRA_BRIDGE was unmounted in the guest and replaced with customos-packages-lab11.iso SHA-256 5f9c998d18f47cd18f821cc77f8d68be572a672918c90a5a19f6eb8ff4c8d4fd. Never distribute this QA CD.

## Lab11

Field feedback for lab9.1 came from a physical machine. Zalo downloaded and installed, Wine configuration visible, shortcut present in Start, app failed to open. Treat as FAILED. dev11 and dev13 had also not established launch. Current experiment selects the single versioned main program when unambiguous, tries software rendering for Zalo, waits on wineserver in its private namespace, uses no display for initialization only, and keeps user confirmation. No sign-in, network access or real data in QA.

Linux unit tests 40/40. Lab11 DEB SHA-256 43dfc52a29f4457e00ebc9879f41d2cc3c4336e9f4a55df690d9a3946c1c9223. Verified CD, dry run and upgrade from lab10 in Live. Bridge uses a new 3200 MiB tmpfs for test prefixes because the remaining Live root overlay was 2.1 GiB. GIO MSI confirmation followed by Cancel, zero prefix files and no wineserver. Nemo double click on ZaloSetup-26.11.12.exe (dddef07c11683561c6abe19c07bbc6202214136325d6b4b39311587a16a15eb8), confirmed x86 prompt. Native preparation window observed, both kernel32 and msiexec files created. Evidence dev23-msi11.png, dev23-zalo11-confirm.png, dev23-zalo11-init2.png.

## Scaling

Nine host appearance tests passed. In dev23, temporary per-process override with the actual generated cs_novira.py, 1280×800. The new GTK switch toggled both Muffin flags. D-Bus GetCurrentState returned 1 and 2 beforehand, then 0.75117, 1, 1.25, 1.49533, 1.75824 and 2. Switch off restored the empty feature list. Evidence dev23-appearance3.png and dev23-appearance8.png. No physical monitor, actual scale application or multi-monitor rollback test yet.

## Lab11.1

On TCG the decoder returned 137. Just loading Pillow and codecs used 5.842 s user CPU and 0.814 s system CPU, exceeding the 3 CPU seconds for parsing. Load trusted codecs before metering the untrusted icon. Keep 256 MiB cap and 3 CPU seconds for decoding. The isolated substitute module returned a 214-byte PNG for 7-Zip. The running lab11 installer still uses its original build.

Live VM Linux 40/40 tests before DEB, ace8aa806ee5050785a8c52cb8bf074a3cb2d7fdf540e510bd2064e15c31c716, local ZIP NOVIRA-Bridge-lab11.1-Preview7.zip SHA-256 7031dc644142d2ef08e63ba607232135e06f9e7308ee8f21123906de9c4a18d2. Script --verify passed with the DEB. APT simulation lab11 to lab11.1 indicated one upgrade, zero added and zero removed. --upgrade itself requires a real installed Preview 7. No on-disk upgrade test from lab9.1.

## 2026-12-16 • Zalo launch FAILED and lab11.2

Preview 7 offline Live, 2 vCPU, 8 GiB. Lab11 produced matching Desktop and Start entries for Zalo-26.11.12/Zalo.exe. After upgrading to lab11.1, gio launch of the Start entry with confirmation and --disable-gpu yielded Wine 9 virtual_setup_exception stack overflow, CrBrowserMain Zl after 6m51 and an unmapped 420x644 window. No usable UI. No login attempted. This reproduces the symptom without proving the cause on the original test laptop. Local filtered evidence in artifacts/qa/dev23-results.log.

The group size for the 256px DIB was 8232 instead of 270376 bytes. Lab11.2 accepts this truncated length only for a matching checked layout. The new module with the unchanged installed decoder extracted a 256px PNG from the installed Zalo.exe. tools/customos/qa-zalo-shortcut.py used a temporary destination and substituted Desktop directory, compared both entries and validated the executable Desktop file, name and PNG reference. Exit 0, 14809 bytes, PNG SHA-256 0857c8226a4a35e7caa8fcc0874200a02d18fa6e41b20443f731eb07f1c15b7d.

Linux tests 41/41 before final pin, Windows 36 passed and 5 skipped after pin. Preview 7 kit --verify passed in Live. ZIP SHA-256 3242bd1db65e663f0830fdbfd390923e273751b046ac86e6d69c82f761f40a1f. Lab11.2 full setup, GTK dismissal, installed OS upgrade and launch NOT RUN. No default ISO integration.
