<div align="center">

<img src="docs/novira.svg" alt="NOVIRA OS logo" width="112" height="112">

# NOVIRA OS

A project by Dong Duong Tech

[Tiếng Việt](README.md) · [Test results in Vietnamese](docs/tinh-trang.md) · [Contributing](CONTRIBUTING_EN.md)

</div>

NOVIRA is a free, open-source Linux distribution for people in Vietnam who are used to Windows. We want everyday tasks like typing in Vietnamese, finding a document or installing an app to feel familiar from the first boot.

**NOVIRA 0.1 Preview 10 R8 Field 9.1 is in internal testing.** There is no public ISO download yet. We installed the system and booted from disk on two virtual machines with two CPU cores and 4 GiB of RAM each, one using BIOS and the other UEFI. Physical hardware testing is still pending.

## Coming from Windows?

- Press `Win + E` to open **Tệp** (Files). Nemo is the file manager, the equivalent of File Explorer. Press `Win + D` to see the desktop or `Win + I` for system settings.
- To install several fonts for your account, right-click their folder in Files, choose **Cài phông chữ từ thư mục…**, review the list and select **Cài tất cả**.
- Open **App Center → Gợi ý → Văn phòng NOVIRA** to install individual office apps offline. In Sheets, Vietnamese text now appears while you type. Enter occasionally leaves the selection in the same cell. Check the cell before typing the next value.
- Windows Bridge B4.10 can run selected Windows installers. NOVIRA does not include Zalo PC, HTKK or iTaxViewer. Online updates for NOVIRA are still in development.

[Windows equivalents in Vietnamese](docs/tu-windows-sang-novira.md) · [Getting started](docs/huong-dan-su-dung.md) · [Field 9.1 results](docs/tinh-trang.md#r8-field-91) · [Roadmap](ROADMAP.md) · [Documentation](docs/README.md)

## Using the desktop

![NOVIRA desktop with the App Center and Files shortcuts on the left, search beside Start and the V input switch near the clock](docs/images/field6-man-hinh.png)

*Screenshot from an R8 Field 6 UEFI virtual machine. F6QA and TEST6 are discs attached for this test.*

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
