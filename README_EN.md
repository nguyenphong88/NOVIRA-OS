<div align="center">

<img src="docs/novira.svg" alt="NOVIRA OS logo" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[Tiếng Việt](README.md) · [Test results in Vietnamese](docs/tinh-trang.md) · [Contributing](CONTRIBUTING_EN.md)

</div>

NOVIRA is a free, open-source Linux distribution for people in Vietnam who are used to Windows. We want everyday tasks like typing in Vietnamese, finding a document or installing an app to feel familiar from the first boot.

**Field 11.3.1 is an internal preview.** There is no public ISO download. We installed NOVIRA and booted from disk on two virtual machines with two CPU cores and 4 GiB of RAM each, one using BIOS and the other UEFI. Hardware compatibility remains unconfirmed. [Explore the desktop](https://nguyenphong88.github.io/NOVIRA-OS/#hinh-anh).

> **Withdrawn installers.** Do not install Field 10 or Field 11a or enroll their bundled keys. If you already enrolled a key, contact the project privately. Do not send keys or reset your firmware.

## Coming from Windows?

[Explore 112 NOVIRA Office tasks in Vietnamese](docs/novira-office.md) · [Search by app and support level](https://nguyenphong88.github.io/NOVIRA-OS/office.html)

The guide covers optional apps in the Field 11.4.2 test catalog. This build has not been approved or released. Screenshots below show Field 11.3.1.

- Press `Win + E` to open **Tệp** (Files). Nemo is the file manager, the equivalent of File Explorer. Press `Win + D` to see the desktop or `Win + I` for system settings.
- To install several fonts for your account, right-click their folder in Files, choose **Cài phông chữ từ thư mục…**, review the list and select **Cài tất cả**.
- Open **App Center → Gợi ý → Văn phòng NOVIRA** to install individual office apps offline. In Sheets, try typing `awn` with Vietnamese Telex enabled. Check for “ăn” and confirm the selected cell after pressing Enter. Save and reopen a test copy.
- Use Start to shut down if `Alt + F4` on the desktop does not respond after first sign-in.
- Windows Bridge lets you try selected Windows installers through Wine. NOVIRA does not include Zalo PC, HTKK or iTaxViewer. Back up test profiles before updating Zalo. Calls, network printers and online system updates still need verification.

[Windows equivalents in Vietnamese](docs/tu-windows-sang-novira.md) · [Getting started](docs/huong-dan-su-dung.md) · [Field 11.3.1 results](docs/tinh-trang.md#r8-field-1131) · [Roadmap](ROADMAP.md) · [Documentation](docs/README.md)

## Using the desktop

![NOVIRA desktop with Files, App Center, search and the Vietnamese input indicator](docs/images/field1131-desktop.png)

*Field 11.3.1 running in a live virtual machine. We installed four office apps from App Center into temporary memory for this session and opened sample documents.*

[Start](docs/images/field1131-menu.png) · [App Center](docs/images/field1131-store.png) · [Writer](docs/images/field1131-writer.png) · [Sheets](docs/images/field1131-sheets.png) · [Slides](docs/images/field1131-slides.png) · [PDF](docs/images/field1131-pdf.png)

Press `Win + S` to search for an app or `Win + E` to open the Nemo file manager. On Linux, the Windows key is also called Super. On the right, click **A** to switch to Vietnamese input (**V**), or click the clock to open the calendar and enable lunar dates.

Fcitx5 and Lotus handle Vietnamese input. The wallpaper collection is available offline. We are targeting dual-core x86-64 PCs with 4 GB of RAM. For a browser and office applications running together, we recommend four cores, 8 GB and an SSD. These are design targets, not benchmark results.

## Can I run Windows applications?

NOVIRA Windows Bridge asks before opening an EXE or MSI through Wine. Each application gets a separate Wine prefix by default. A prefix is not a security sandbox.

Open **App Center → Windows apps** to see applications installed through Bridge. App Center displays the name registered in Wine when available. Zalo PC has a separate download card. Check [application status](docs/tinh-trang.md#bridge) before trying an installer.

**Zalo PC users should take care.** During our [26.11.11 to 26.11.12 upgrade test](docs/architecture/novira-bridge-updates.md), the installer opened the old version’s uninstaller and asked whether to delete user data. We have yet to verify a safe upgrade for real accounts. See the [progress notes](PROGRESS.md) before relying on NOVIRA for everyday work.

## Get involved

See the [contribution guide](CONTRIBUTING_EN.md) to get started. The [roadmap](ROADMAP.md), [open tasks](TASKS.md) and [progress notes](PROGRESS.md) are maintained in Vietnamese.

## Origins and licensing

NOVIRA builds on [CaramOS](https://github.com/VN-Linux-Family/CaramOS) and its [App Center](https://github.com/VN-Linux-Family/CaramOS-app-center) by Vietnam Linux Family. It uses Linux Mint 22.3, Ubuntu 24.04 LTS and Cinnamon. We record [the upstream revisions](docs/upstream/customos-pin.json) used for development.

There is no NOVIRA license fee. Original NOVIRA code and artwork are GPL-3.0-or-later unless otherwise noted. See the [license](LICENSE) and [component credits](LICENSES.md) for the terms that apply to each part.
