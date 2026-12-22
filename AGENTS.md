# NOVIRA OS · Hướng dẫn làm việc trong kho mã

> Release security requirements (2026-12-13). Before release audit the exact final ISO, installed system, upstream and bundled apps for known vulnerabilities, privacy risks and unexpected outgoing data. Follow docs/security/novira-release-review.md. No real personal data in tests. An inventory alone is never security acceptance.

> Approved visual identity: cleaned revision4 (b129e0d) is the official NOVIRA identity. Integrate its exact geometric drum, clockwise rotation, two counter-clockwise cyan rims, detached A middle, shared silver/cyan lettering sweep and lower silk background only. Period7.2s/25fps; no point/star glint or rear ribbon tips. This supersedes earlier drum-only/stationary-halo/4.8s instructions. Approved appearance does not imply Plymouth/VM/ISO acceptance. We need an early local preview ISO for physical trial; preserve VM install/reboot gates and accurately label remaining v0.1 limitations. ISO public publication remains separately unauthorized.

> NOVIRA project requirements (2026-12-11): official product name is NOVIRA, credit `A project by Dong Duong Tech`. Read [NOVIRA requirements](docs/architecture/novira-requirements.md) alongside PROJECT.md. Preserve upstream notices and historical CustomOS names; do not mass-rename package/OS/EFI identities. The Windows-10-inspired Cinnamon desktop is a mandatory v0.1 acceptance gate, not replaced by boot branding or Windows Bridge. Complete the exact dev5 install/reboot/GPT regression and investigate its shutdown read errors before the next ISO integration. Then develop the desktop and NOVIRA assets together, validate on 2 vCPU/4 GiB VM, and repeat ISO install/reboot.

> Publication exception (2026-12-11): after this work, source may be uploaded to the designated NOVIRA GitHub account, creating a public project repository if absent. This narrowly supersedes older no-push/public-repository rules for that source destination only. Root coordinates authentication, repository choice and publication after a scoped public-source audit. Do not publish ISOs, VM disks, ignored artifacts, credentials, signing keys or other secrets; do not message/push to upstream. Preserve upstream/component licenses and attribution; do not blanket-relicense third-party code/assets. Unclear material rights must be resolved or excluded from the actual published history. Disable/guard inherited release/upload/scheduled workflows before publication so a source push cannot publish artifacts or operate upstream services. See docs/security/public-source-audit.md.

- Read `novira_materials/README_Codex.md`: supplied raster/AI drum concepts are not historically verified Ngoc Lu vectors. Reconstruct separate SVG drum/halo/wordmark/credit/background from documented usable references. Only the drum rotates clockwise, linearly and seamlessly from one geometric master; preserve all sources. Provide static fallback, never delay boot to finish animation, and VM-test before release ISO integration.
- Default wallpaper collection must be small, packaged locally and usable offline. Audit and isolate upstream wallpaper download endpoints/timers/default selectors; preserve personal wallpaper choices and do not delete personal files. Future live wallpapers are optional App Center work, not a v0.1 daemon or cloud dependency.
- Minimal App Center expansion is now ArtCraft plus the explicitly requested Mister Download Manager, subject to official source/license/package checks; this supersedes older ArtCraft-only wording, without permitting bulk catalog expansion.
- NOVIRA Windows Bridge is authorized for real staged implementation as independent `novira-windows-bridge.deb`, after stabilizing the current base. Audit existing EXE/MSI recognition first. Native GTK, explicit execution confirmation, no root Wine, per-app prefixes, no sandbox claims for Wine, signed/schema-validated allowlisted profiles and data-preserving uninstall are required. Phase 2/3 must not delay the first stable ISO; integration needs actual Phase 1 validation. USB Token safety constraints remain unchanged.

> CustomOS rules (2026-12-09): the NOVIRA project brief and PROJECT.md take precedence over inherited publishing/migration conventions. Read PROGRESS.md, TASKS.md and DECISIONS.md before continuing. Baseline source pin is in docs/upstream/customos-pin.json. No deep customization before an unchanged baseline builds successfully. Do not push, publish, send upstream messages, install host components, change host partitions/bootloader/BIOS, or attach physical disks. Root belongs only in the isolated Linux build/test guest. Never mark an unexecuted check PASS. Preserve upstream notices/history and log every divergence. Artifacts/VM disks/keys stay ignored. Agents need exclusive named file scope; the release coordinator handles integration and shared records. Checkpoint at milestones; quota cannot be monitored unless an actual API supplies it.

## Tổng quan dự án

### Quota checks disabled by request (2026-12-16)

Do not query quota, schedule usage checks or stop based on old quota records. Only resume quota checks at the user's explicit request. Continue saving Git checkpoints at milestones.

### CustomOS update, backup and recovery rules (2026-12-09 addendum)

Read [the original project addendum](docs/architecture/update-backup-recovery-addendum.md) and [its requirement/test ledger](docs/architecture/update-backup-recovery-requirements.md). These extend the original brief; they do not replace Cinnamon, dual-core x86-64 / 4 GB, Windows-like desktop, Vietnamese input, minimal App Center or the unchanged-source baseline gate.

- Audit actual upstream OTA/App Center/installer source before choosing mechanisms. Reuse working modules and independent CustomOS packages; retain APT/DPKG and a migration ledger. Separate Mint/Ubuntu security packages, CustomOS system packages and application/App Center updates. Isolate OTA identity, endpoints, timers, package names, release channels and signing keys; remove unnecessary upstream telemetry and collect no user data by default.
- Update order: preflight → verify packages → verified system snapshot → install → migration → health validation → reboot if required. Preflight covers free space, laptop AC/battery, package state/dependencies, repository trust, snapshot availability and version compatibility. High-risk updates must stop if a verified restore point cannot be created. Use locks, transaction logs, dry-run and resumable, idempotent/guarded migrations. Never call APT repair a full rollback, mark success before health checks, overwrite personal state silently, or automatically retry a rolled-back failing release.
- Keep catalog data separate from the App Center executable, signed and schema/version validated with an offline last-known-good cache. Allowlist existing installation backends; remote catalog metadata must never contain arbitrary executable commands/scripts. Hiding/removing an entry must not uninstall an installed application. v0.1 adds ArtCraft only; no bulk expansion or catalog administration server.
- v0.1: finish ISO, isolate upstream updates, prepare packages/signed repository architecture, separate catalog, integrate ArtCraft and audit/integrate Timeshift with VM update/restore tests. Prefer EXT4 + Timeshift RSYNC only if actual installer support is verified. No personal documents in system snapshots by default; same-disk snapshots are not disk-failure backups.
- v0.2: complete Update Center, Development/Beta/Stable channels and release pipeline, personal encrypted backups (Restic preferred) and Recovery USB. v0.3+: full Recovery Center, Reset This PC, full images, optional recovery partition and Btrfs rollback research. Design future interfaces now without delaying baseline.
- Destructive restore requires explicit source, target, capacity, overwrite scope and confirmation. Only named disposable virtual disks may be used for destructive automated tests. Do not format/repartition/write real disks automatically. Do not save unnecessary plaintext passwords, PINs, tokens or secrets, or send backups to cloud without the user's selection. Accounting/database backups need application consistency; Wine-prefix backup applies only when that module exists.
- All new acceptance tests start NOT RUN. Preserve original release criteria and record failures/blockers with evidence. Static audit, VM testing and physical hardware testing are different claims.

NOVIRA OS dùng Cinnamon trên Linux Mint 22.3 và Ubuntu 24.04 LTS. Xem [lộ trình](ROADMAP.md), [việc đang làm](TASKS.md) và [tiến độ thử nghiệm](PROGRESS.md). Phần dưới mô tả cả công cụ dựng hệ nền được kế thừa. Các tên gói và đường dẫn cũ không phải tên thương mại của NOVIRA.

## Cấu trúc dự án

```
./
├── build.sh              # Script build chính (điểm khởi đầu)
├── Makefile              # Các target build
├── scripts/              # Các module build
│   ├── config.sh         # Version, mirror, cấu hình output
│   ├── utils.sh          # Log, kiểm tra root, cài deps, tải ISO
│   ├── extract.sh        # Mount ISO + rsync + unsquashfs
│   ├── customize.sh      # Chroot + packages + overlay + hooks
│   ├── repack.sh         # mksquashfs + xorriso → ISO
│   ├── boot_config.sh    # Boot menu + Plymouth branding
│   ├── overlay.sh        # Copy includes.chroot vào rootfs
│   ├── chroot_shell.sh   # Debug chroot
│   └── debug_iso.sh      # Kiểm tra boot splash/Plymouth
├── packages/
│   ├── caramos-ota/      # Gói OTA: migration, Update Center, Control Center
│   └── caramos-app-center/  # Git submodule VN-Linux-Family/CaramOS-app-center (App Center)
├── config/
│   ├── packages.txt      # Packages cần thêm (flameshot, vlc...)
│   ├── hooks/live/       # Hooks chạy bên trong chroot
│   │   └── NNNN-ten.hook.chroot  # Đặt tên theo thứ tự ưu tiên (0100, 0200...)
│   └── includes.chroot/  # Overlay files copy vào rootfs
│       ├── etc/          # dconf, lightdm, skel, locale, hostname
│       └── usr/share/    # applications, backgrounds, icons, themes
├── docker-compose.yml    # Cấu hình Docker builder
├── Dockerfile            # Ubuntu 24.04 base cho containerized build
└── assets/              # Logo, banner images
```

## Lệnh build

### Build Local (Chỉ Ubuntu/Mint/Debian)

- `make build` — Build dev đầy đủ (nén lz4, nhanh)
- `make release` — Build release (nén xz, ISO nhỏ hơn)
- `make prepare` — Giải nén ISO ra build/ để sửa/test nhanh
- `make quick` — Prepare nếu cần → overlay → repack (lặp nhanh)
- `make overlay` — Chỉ copy includes.chroot vào rootfs
- `make customize-only` — Chạy packages + overlay + hooks
- `make repack` — Repack squashfs + ISO từ work tree có sẵn
- `make iso-only` — Tạo lại ISO chỉ từ build/custom
- `make shell` — Vào chroot build/squashfs để debug thủ công
- `make boot-only` — Chỉ áp dụng boot config + Plymouth branding
- `make clean` — Xóa toàn bộ build/cache/output (giữ source ISO)

### Build Docker (Mọi hệ điều hành)

- `make docker-build` — Build dev trong Docker container
- `make docker-release` — Build release trong Docker container
- `make docker-clean` — Clean build qua Docker

### Debug

- `make debug-iso` — Kiểm tra trạng thái boot menu/Plymouth
- `make debug-iso ISO=ten_file.iso` — Kiểm tra ISO cụ thể

### Tham số

- `make build ISO=linuxmint-22.3-cinnamon-64bit.iso` — Build từ ISO có sẵn

## Quy trình build

```
1. extract.sh     Mount source ISO → rsync filesystem → unsquashfs
   → build/squashfs/ (base chỉ đọc)
   → build/custom/ (work tree)

2. customize.sh   chroot vào build/custom/
   → Cài packages từ config/packages.txt
   → Copy overlay từ config/includes.chroot/
   → Chạy các script hooks trong config/hooks/live/

3. repack.sh      mksquashfs build/custom/ → build/CaramOS.sfs
   → xorriso → CaramOS-VERSION-cinnamon-amd64.iso
```

## Quy ước

### Hook Files

- Vị trí: `config/hooks/live/`
- Đặt tên: `NNNN-ten.hook.chroot` (prefix 4 số thứ tự)
- Thứ tự thực thi: Tăng dần theo số (0100, 0200, 0900...)
- Ví dụ: `0100-caramos-setup.hook.chroot`

### Bash Scripts

- Dùng `set -e` để xử lý lỗi
- Tất cả scripts trong `scripts/` đều có thể chạy độc lập với `--help`

### Dựng và kiểm thử NOVIRA

- Tên hiển thị và nhận diện lấy từ [brand.json](custom/branding/brand.json). Quy ước ghi phiên bản trong [tài liệu phát hành](docs/release-version-tracking.md).
- Các mục tiêu Makefile ở trên thuộc bộ dựng hệ nền. Xem [bước đóng gói riêng của NOVIRA](tools/customos/guest-custom-repack.sh) và kiểm tra đầu vào trước khi chạy.
- Chỉ dựng ảnh trong Linux cô lập. Dùng đĩa ảo dành riêng cho kiểm thử, không gắn ổ vật lý. Không ghi đè bản đã thử hoặc dùng kết quả của một ISO cho ISO khác.
- Không kích hoạt quy trình phát hành, đồng bộ hay tải lên của dự án gốc. Mọi thay đổi về quyền phát hành vẫn phải tuân theo quy định đầu tệp.

### App Center (submodule)

- `packages/caramos-app-center` là git submodule của repo riêng `VN-Linux-Family/CaramOS-app-center`, có version riêng và phát hành bằng GitHub Release, không qua PPA (`make -C packages/caramos-app-center release VERSION=x`, rồi push tag; workflow ký `latest.json` bằng chìa App Center).
- Clone: `git clone --recurse-submodules ...` hoặc `git submodule update --init`. Build ISO dựng gói từ submodule (`scripts/ota_bootstrap.sh`).
- Thử thay đổi App Center trong môi trường riêng. Chỉ thay con trỏ đã xác minh và không đẩy lên dự án gốc.
- `caramos-ota` (`caramos_ota/app_center.py`) cài và cập nhật App Center từ GitHub Release trong lần kiểm tra OTA hằng ngày, sau khi kiểm tra chữ ký bằng chìa `usr/share/caramos-ota/keys/caramos-app-center-release.gpg`.

### Git Workflow

- Định dạng commit: prefix `[build]`, `[config]`, `[assets]`, `[docs]`
- AGENTS.md: Commit lên Git để team share context
- Không cần .claudeignore — project không phải TypeScript/Node.js

## Đóng góp

Để xem hướng dẫn chi tiết về đóng góp (kiến trúc, thêm packages, tạo hooks, sửa overlay, quy trình test), xem [CONTRIBUTING.md](CONTRIBUTING.md).

Bảng tra nhanh:

| Task                      | Vị trí                                   | Hành động                              |
| ------------------------- | ---------------------------------------- | -------------------------------------- |
| Thêm package              | `config/packages.txt`                    | Sửa file, sau đó `make customize-only` |
| Tạo hook mới              | `config/hooks/live/NNNN-ten.hook.chroot` | Xem các hook có sẵn để lấy template    |
| Sửa config hệ thống       | `config/includes.chroot/etc/`            | Sửa, sau đó `make overlay`             |
| Sửa theme/icons           | `config/includes.chroot/usr/share/`      | Sửa, sau đó `make overlay`             |
| Test toàn bộ sau thay đổi | —                                        | `make quick && test in VM`             |
| Debug trong chroot        | —                                        | `make shell`                           |
