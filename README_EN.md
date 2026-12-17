<div align="center">

<img src="docs/novira.svg" alt="" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[Tiếng Việt](README.md) · [Test results in Vietnamese](docs/preview-9.md) · [Contributing](CONTRIBUTING_EN.md)

</div>

NOVIRA is a free, open-source Linux distribution for people in Vietnam who are used to Windows. We want everyday tasks like typing in Vietnamese, finding a document or installing an app to feel familiar from the first boot.

**Version 0.1 is in development.** [Preview 10 R2](docs/compatibility/novira-preview10.md) is being tested. This repository contains source code and documentation. There is no public ISO download yet.

## Using the desktop

Cinnamon puts Start and search on the bottom panel. Keep the search box, switch to an icon or hide it. Press `Super + E` to open Nemo and check the space left on each drive. The notification panel includes a calendar with optional Vietnamese lunar dates.

Fcitx5 and Lotus handle Vietnamese input. The wallpaper collection is available offline. We are targeting dual-core x86-64 PCs with 4 GB of RAM. For a browser and office applications running together, we recommend four cores, 8 GB and an SSD. These are design targets, not benchmark results.

## Can I run Windows applications?

NOVIRA Windows Bridge asks before opening an EXE or MSI through Wine. Each application gets a separate Wine prefix by default. A prefix is not a security sandbox.

On an installed Preview 9 virtual machine, we installed and reopened 7-Zip from both the EXE and the MSI. We have yet to verify everyday workflows in Zalo PC, HTKK, iTaxViewer, UltraViewer and MISA SME. The [test report](docs/preview-9.md) describes what we tried and what remains open.

## Get involved

See the [contribution guide](CONTRIBUTING_EN.md) to get started. The [roadmap](ROADMAP.md), [open tasks](TASKS.md) and [progress notes](PROGRESS.md) are maintained in Vietnamese.

## Origins and licensing

NOVIRA builds on [CaramOS](https://github.com/VN-Linux-Family/CaramOS) and its [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center) by Vietnam Linux Family. It uses Linux Mint 22.3, Ubuntu 24.04 LTS and Cinnamon. We record [the upstream revisions](docs/upstream/customos-pin.json) used for development.

There is no NOVIRA license fee. Original NOVIRA code and artwork are GPL-3.0-or-later unless otherwise noted. See the [license](LICENSE) and [component credits](LICENSES.md) for the terms that apply to each part.
