# Windows Bridge after Preview 7

## Lab12.2, separate development package

Build from LF sources with `SOURCE_DATE_EPOCH=1797206400 bash build.sh` in the Linux test guest. See [dev23 results](../../docs/compatibility/novira-bridge-next.md) for the artifact digest, per-prefix Wine lock and CLR notice. The Preview kit and ISO staging scripts below remain pinned to lab12.1. Do not substitute this development package or a Wine 11 QA disc for their approved inputs.

## Lab12.1 for installed Preview 7 and 8

Build with SOURCE_DATE_EPOCH=1797206400. The local DEB SHA-256 is 54f160e96bf6f21df263e853a1aec38465ba945bcf81d20badbb05776eaa5701. Use package_preview6.py with 7 or 8. The two ZIPs check different installed package versions. Run the matching script with --verify before using it. The --upgrade path only permits an in-place upgrade of Bridge.

The GTK library picker pairs a verified local VC14 installer with the original application installer hash. DirectX and .NET are recognition-only. No Microsoft runtime is redistributed. The experimental offline Wine 11 comparison is separate from this package. Neither UltraViewer nor Zalo has passed compatibility testing.

## Lab11.2 history

The previous Preview 7 kit pins lab11.2 (DEB SHA-256 644e7872b710c23b596befb6aa3a5a252fe37b94e8f5715dd5313b10cd5c3c1a). Zalo 26.11.12 launch FAILED with Wine 9 on lab11.1. Lab11.2 corrects the icon and flushes the progress window before setup. The launch failure remains open. See [dev23 QA](../../docs/compatibility/novira-dev23.md). For existing installations, `bash preview7.sh --upgrade` requires a single-package APT simulation, explicit confirmation and a backup. Old user shortcuts are retained. Select the Zalo environment in Manage to regenerate shortcuts. Upgrade from lab9.1 has not been tested.

The generic Start and Desktop launcher checks the chosen executable on every run. Native icon extraction reads bounded resources and sends an ICO to a separate offline decoder. If extraction fails the generic executable icon is used. A matching icon does not authenticate the publisher. App data, shortcuts and any icon cache are distinct from the software package.

## Historical lab10

Preview 7 lab10 SHA-256 is dca11f4e251ec6550035f92600a4cba524aead3dbd401f341d074f2dd4de92cf. Use SOURCE_DATE_EPOCH=1797206400 and `python3 package_preview6.py 7`. Keep Windows installers out of the DEB and ISO. [dev23 verification](../../docs/compatibility/novira-dev23.md) tracks Linux tests, the offline VM transaction and pending checks. The ZIP and ISO paths are separate.

Only the development output NOVIRA-0.1-preview8-bridge-cinnamon-amd64.iso invokes stage.sh. Use a fresh builder overlay with a reviewed Wine transaction already applied. Place the pinned DEB in /home/builder/customos-packages after the baseline package integration. A clean DPKG audit and a full runtime retained by Casper are required. Do not reuse the modified tree for a standard image. A successful manifest check cannot establish boot, installation or compatibility.

## Historical lab9.1

Retire the original lab9 ZIPs. The Linux kernel passed a carriage return to Python in the shebang option. The fixed DEB has SHA-256 8cb2ea6f9333f559daef7cf5df933ae86ad0c5732e7b2b707c1daecdf69f98b5. Build from LF sources with SOURCE_DATE_EPOCH=1797206400. After checking the DEB, use `python3 package_preview6.py 6` or `python3 package_preview6.py 7` with the matching manifest. See [Preview 7 QA](../../docs/compatibility/novira-preview7.md) for the scope of the GTK cancellation test and installation limits.

Lab9 looks for a single 7-Zip File Manager or Zalo launcher under known Program Files and per-user AppData locations. Successful installer exit can add a Start entry without another file picker. Multiple matches or missing files retain manual selection. These names do not verify a publisher. Launch still needs confirmation and a matching digest. The Preview 5 helper offers MIME opt-in after installation. It never changes associations from a root maintainer script. Existing opt-in state is preserved.

Lab8 runs Wine initialization inside a separate bubblewrap invocation before mounting the installer. It waits for wineserver64 to finish even if the loader returns 53 during initialization. Both system32 and syswow64 must contain nonempty, local kernel32.dll, ntdll.dll and msiexec.exe files. This checks for partial setup, not authenticity. Other failures stop the launch. An incomplete existing prefix requires confirmation before a Wine update. No automatic retry of the application.

On this amd64/i386 build a libseccomp filter denies shmget inside bubblewrap. Wine can then fall back to ordinary X11 image transfers without sharing the host IPC namespace. This may affect applications that require SysV shared memory. Test compatibility and resource use in the guest. X11 remains shared.

Open **Quản lý…** to select an existing environment. Entries show the original installer basename and the first twelve characters of its SHA-256. This is a list of prefixes with a local drive_c, including incomplete installations. Older entries may have only the digest. A local .name file beside the prefix records the basename after approval. It contains no source directory. Nothing is uploaded.

**Mở…** checks the chosen EXE in drive_c, asks for confirmation and rechecks the digest before launch. **Thêm vào Start…** creates a launcher without executing the file. **Gỡ hoặc sửa…** opens Wine's own uninstaller for the selected prefix after confirmation. Availability of repair and removal depends on what the Windows installer registered. Back up first. The vendor uninstaller may remove files. Bridge never automatically deletes the prefix or the shortcut.

The launcher requires the LightDM account's private, regular `~/.Xauthority`, an owner-only prefix, and account-owned directories from home through the prefix with no group or other write access. It refuses unsafe paths without changing existing permissions. An unavailable Wine or bubblewrap executable stops the launch. The snapshot uses Linux no-follow and nonblocking open flags, then identifies and hashes the same bytes that it copies. These checks do not protect against a concurrent malicious process running under the same Linux account. Earlier VM evidence does not validate lab3.

Build with bash build.sh on Linux. Install only on an offline disposable child disk. Enable i386 in that guest first. Simulate the transaction against the actual installed status and verify packages before applying. The builder simulation used the Preview 3 rootfs status and Noble main, universe, restricted and multiverse including updates and security. It needs 138 upgrades including libc6 and systemd, 110 new packages and no removals. Never apply directly to the installed reference or host.

From Start, open **NOVIRA Windows Bridge** and select **Mở tệp…** for a one-time launch. Select **Nhấp đúp EXE/MSI** to opt in to opening local files from Nemo. Reopen this dialog and choose **Khôi phục** before removal. Only a normal desktop user may run the launcher. Equivalent lab commands are `novira-bridge-associations enable` and `novira-bridge-associations restore`. The helper needs a restorable handler for all six MIME types. It leaves subsequent user overrides alone. Verify cancellation, malformed inputs, trusted EXE and MSI, then reboot and restore. No post-install script changes associations.

After a successful Wine process exit, the launcher offers to create a Start entry for a user-selected installed EXE under the corresponding prefix's drive_c folder. Skip this for portable applications. The desktop entry stores a hexadecimal prefix ID, encoded path and SHA-256 digest. The launcher asks before executing and rejects a changed EXE. Dependencies and other files in the prefix are not verified. Removing a shortcut leaves the prefix untouched. Lab3 has no shortcut cleanup or application uninstaller. Record any orphaned shortcuts when testing removal.

This prototype reads PE machine flags and checks only the compound-file header for MSI. It does not verify publisher, classify EXE installers or support multi-file installers. Confirmation binds to a temporary copy. Prefixes are keyed by exact file hash, so a new version gets a different prefix. The launcher requests isolated namespaces and no network via bwrap. X11 remains shared and the desktop session is sensitive. Use only trusted samples in an isolated VM. Do not disable AppArmor or host restrictions if namespaces fail. Verify Wine child lifetime, actual X11 access and MSI handling before integration.

In the lab4 picker select Visual C++, then the original application installer, then the local Microsoft v14 installer. Only the runtime runs after confirmation, using the application installer hash for prefix selection. Reopen that exact application installer afterwards. Choosing a different version creates a different prefix. Do not double click the redistributable itself to configure an application.

The [Microsoft v14 downloads](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist?view=msvc-170) for x86 and x64 were checked on 2026-12-13 with valid Microsoft Corporation Authenticode signatures and product version 14.52.37025.0. Both bootstrappers have x86 PE headers. Only the two recorded SHA-256 values in bridge.py identify accepted versions. New downloads may differ and require review. No automatic download, silent license acceptance or redistribution. Compatibility and successful installation are unverified. DirectX extras are not included. Wine disables mscoree and mshtml. Do not infer .NET Framework support from Wine DLLs.

Run `python3 -B -m unittest discover -s custom/windows-bridge -v` from the repository root. Tests cover argument construction, basic identification, snapshot contents, path policy, refusal as root and mocked association rollback. Linux-only fixtures cover symlinks and FIFOs. Desktop confirmation, namespace setup and application execution require the separate guest tests.
