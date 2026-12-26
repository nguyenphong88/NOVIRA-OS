<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[Tiếng Việt](README.md) · [Test results in Vietnamese](docs/tinh-trang.md) · [Contributing](CONTRIBUTING_EN.md)

</div>

NOVIRA is a free, open-source Linux distribution for people in Vietnam who are used to Windows. We want everyday tasks like typing in Vietnamese, finding a document or installing an app to feel familiar from the first boot.

**We’re testing NOVIRA 0.1 Preview 10 R8 Field 5 internally.** It runs Cinnamon on Linux Mint 22.3 and Ubuntu 24.04 LTS. Our [latest tests](docs/tinh-trang.md#sau-khi-cài-field-5) cover how Bridge and App Center identify Windows apps, handle a canceled uninstall and retain test data after removal. There’s no public ISO download yet.

**Sharing files with Windows.** In an [isolated test network](docs/tinh-trang.md#mạng-văn-phòng), a Windows SMB client read and wrote files on NOVIRA. After we stopped sharing, both existing and new connections lost access. These tools are still being tested separately.

Bridge B4.6 in Field 5 includes the **Files6.ole2** changes. On a physical machine running Field 4 with that patch, we could drag several files from the desktop into Zalo in succession. The drop area sometimes took a moment to appear. Please include both the NOVIRA and Bridge versions when reporting an issue.

[Results by build](docs/tinh-trang.md) · [Roadmap](ROADMAP.md) · [Documentation](docs/README.md) (in Vietnamese)

## Using the desktop

Cinnamon puts Start and search on the bottom panel. Keep the search box, switch to an icon or hide it. Press `Super + E` to open Nemo and check the space left on each drive. The notification panel includes a calendar with optional Vietnamese lunar dates.

Fcitx5 and Lotus handle Vietnamese input. The wallpaper collection is available offline. We are targeting dual-core x86-64 PCs with 4 GB of RAM. For a browser and office applications running together, we recommend four cores, 8 GB and an SSD. These are design targets, not benchmark results.

## Can I run Windows applications?

NOVIRA Windows Bridge asks before opening an EXE or MSI through Wine. Each application gets a separate Wine prefix by default. A prefix is not a security sandbox.

Open **App Center → Windows apps** to see the list. HWiNFO and 7-Zip may appear under a generic name, and an entry may remain after you uninstall an app. See [application status](docs/tinh-trang.md#bridge) for details. Automatic Windows app updates remain unavailable.

**Zalo PC users should take care.** During our [26.11.11 to 26.11.12 upgrade test](docs/architecture/novira-bridge-updates.md), the installer opened the old version’s uninstaller and asked whether to delete user data. We have yet to verify a safe upgrade for real accounts. See the [progress notes](PROGRESS.md) before relying on NOVIRA for everyday work.

## Get involved

See the [contribution guide](CONTRIBUTING_EN.md) to get started. The [roadmap](ROADMAP.md), [open tasks](TASKS.md) and [progress notes](PROGRESS.md) are maintained in Vietnamese.

## Origins and licensing

NOVIRA builds on [CaramOS](https://github.com/VN-Linux-Family/CaramOS) and its [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center) by Vietnam Linux Family. It uses Linux Mint 22.3, Ubuntu 24.04 LTS and Cinnamon. We record [the upstream revisions](docs/upstream/customos-pin.json) used for development.

There is no NOVIRA license fee. Original NOVIRA code and artwork are GPL-3.0-or-later unless otherwise noted. See the [license](LICENSE) and [component credits](LICENSES.md) for the terms that apply to each part.
