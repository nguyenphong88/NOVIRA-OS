# NOVIRA OS

**A project by Dong Duong Tech.**

NOVIRA là bản phân phối Linux miễn phí, mã nguồn mở hướng tới người dùng Windows tại Việt Nam: Cinnamon, trải nghiệm lấy cảm hứng Windows 10, Fcitx5 + Lotus, Nemo và App Center. Máy mục tiêu: CPU x86-64 hai nhân, RAM 4 GB trở lên.

**Đang phát triển; chưa phát hành v0.1 ổn định.** Source công khai không chứng minh mọi kiểm thử ISO đã đạt. Xem [PROGRESS.md](PROGRESS.md) và [ROADMAP.md](ROADMAP.md) để biết kết quả thực tế. Windows Bridge chưa được nghiệm thu.

## Nguồn fork và tác giả

NOVIRA kế thừa [CaramOS của Vietnam Linux Family](https://github.com/VN-Linux-Family/CaramOS), giữ lịch sử Git và thông báo tác quyền. Pin upstream/submodule nằm trong [customos-pin.json](docs/upstream/customos-pin.json). [README CaramOS gốc](docs/upstream/README-CaramOS.md) được giữ lại để tham khảo.

- Linux Mint / Ubuntu LTS: hệ thống nền.
- Linux Mint Cinnamon / Muffin / Nemo: desktop, cửa sổ và tệp.
- Fcitx5 và Lotus: bộ gõ tiếng Việt.
- [CaramOS App Center](https://github.com/VN-Linux-Family/CaramOS-app-center): submodule App Center.
- Cinnamon-Delight (DrMcC0y), Tela Circle (vinceliuice), Bibata (ful1e5), các font/theme và thư viện: giữ license và attribution riêng.
- ArtCraft và Mister Download Manager: tích hợp từ upstream chính thức sau audit/kiểm thử, giữ giấy phép riêng.

## Giấy phép và miễn phí sử dụng

Source kế thừa CaramOS giữ [GNU GPL v3](LICENSE). Phần mã và artwork nguyên bản mới của NOVIRA được cấp **GPL-3.0-or-later**, trừ thông báo khác trong file. Mọi người có thể dùng, nghiên cứu, sửa đổi và phân phối theo giấy phép áp dụng, không cần mua license NOVIRA.

License gốc không đổi giấy phép của dependency, ứng dụng, font, ảnh, logo hay nhãn hiệu bên thứ ba. Xem [LICENSES.md](LICENSES.md); giữ thông báo tác quyền và cung cấp source tương ứng khi license yêu cầu. Không dùng asset Microsoft làm nhận diện NOVIRA.

## Phát triển

Clone kèm submodule: `git clone --recurse-submodules https://github.com/nguyenphong88/NOVIRA-OS.git`.
Đọc [AGENTS.md](AGENTS.md), [PROJECT.md](PROJECT.md), [TASKS.md](TASKS.md), [PROGRESS.md](PROGRESS.md) và [DECISIONS.md](DECISIONS.md).
Builder/installer QA chạy trong Linux guest cô lập, không gắn ổ vật lý. Package/path `customos-*` đang được giữ cho tương thích; tên NOVIRA quản lý tại [brand.json](custom/branding/brand.json).

Workflow phát hành/upload kế thừa CaramOS bị chặn trong repo NOVIRA. Chưa có ISO/binary release công khai. ISO, VM, khóa, credential và log riêng không thuộc source repo.
Wallpaper mặc định đóng gói local, không cần server CaramOS; live wallpaper sẽ là lựa chọn qua App Center trong tương lai.
