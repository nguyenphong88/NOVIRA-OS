<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[Tiếng Việt](README.md) · [Test results in Vietnamese](docs/tinh-trang.md) · [Contributing](CONTRIBUTING_EN.md)

</div>

NOVIRA is a free, open-source Linux distribution for people in Vietnam who are used to Windows. We want everyday tasks like typing in Vietnamese, finding a document or installing an app to feel familiar from the first boot.

**NOVIRA 0.1 Preview 10 R7** is the latest internal test image. It installed and booted from disk in both BIOS and UEFI virtual machines. Hardware testing and security reviews are ongoing. There is no public ISO download yet.

**R8 is in testing on a copy of an R7 installation.** It retains Linux Mint 22.3 and Ubuntu 24.04 LTS. After security updates, a two-core UEFI virtual machine with 4 GiB of RAM booted Linux 7.0 HWE using a virtual clock. The default boot attempt stalled at a black screen. See [results by build](docs/tinh-trang.md) in Vietnamese.

The separate [Field 3 trial](docs/novira-r7-source.md) adds a Zalo PC card to App Center and per-session access to documents and devices.

## Using the desktop

Cinnamon puts Start and search on the bottom panel. Keep the search box, switch to an icon or hide it. Press `Super + E` to open Nemo and check the space left on each drive. The notification panel includes a calendar with optional Vietnamese lunar dates.

Fcitx5 and Lotus handle Vietnamese input. The wallpaper collection is available offline. We are targeting dual-core x86-64 PCs with 4 GB of RAM. For a browser and office applications running together, we recommend four cores, 8 GB and an SSD. These are design targets, not benchmark results.

## Can I run Windows applications?

NOVIRA Windows Bridge asks before opening an EXE or MSI through Wine. Each application gets a separate Wine prefix by default. A prefix is not a security sandbox.

In R7, open **App Center → Windows apps** to see installations recognized by Bridge. [Application status](docs/tinh-trang.md#bridge) distinguishes R7 features from separate trials. Automatic Windows app updates remain unavailable.

**Zalo PC users should take care.** During our [26.11.11 to 26.11.12 upgrade test](docs/architecture/novira-bridge-updates.md), the installer opened the old version’s uninstaller and asked whether to delete user data. We have yet to verify a safe upgrade for real accounts. See the [progress notes](PROGRESS.md) before relying on NOVIRA for everyday work.

## Get involved

See the [contribution guide](CONTRIBUTING_EN.md) to get started. The [roadmap](ROADMAP.md), [open tasks](TASKS.md) and [progress notes](PROGRESS.md) are maintained in Vietnamese.

## Origins and licensing

NOVIRA builds on [CaramOS](https://github.com/VN-Linux-Family/CaramOS) and its [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center) by Vietnam Linux Family. It uses Linux Mint 22.3, Ubuntu 24.04 LTS and Cinnamon. We record [the upstream revisions](docs/upstream/customos-pin.json) used for development.

There is no NOVIRA license fee. Original NOVIRA code and artwork are GPL-3.0-or-later unless otherwise noted. See the [license](LICENSE) and [component credits](LICENSES.md) for the terms that apply to each part.
