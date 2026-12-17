# Branding activation and boot-media adapter

**Latest runtime0.1.2**: no forced daemon Theme is written. The pinned rootfs has
neither original plymouthd.conf nor plymouthd.defaults; the actual plymouthd binary
contains the `/usr/share/plymouth/themes/default.plymouth` fallback, which points
through the alternatives link. Both initrd population and runtime therefore use
the selected alternative. Build refuses a future source template containing a
daemon defaults file or explicit Theme until reviewed.0.1.0/0.1.1 are superseded;
Live0.1.0 and desktop0.1.1 remain unchanged. Root must verify the actual rebuilt
initrd and boot; the package tests do not establish splash runtime success.

Runtime0.1.1 fixes an actual initrd gate: Ubuntu's Plymouth initramfs hook selects
`update-alternatives --query default.plymouth` Value rather than only the daemon
Theme setting. A small isolated-Python postinst registers the CustomOS alternative
below existing priorities, records prior auto/manual choice in root-owned state,
and selects it only from the reviewed CaramOS selection. Foreign choices remain.
Prerm removes only our registration, restoring prior auto/manual ownership only
when the current choice is still ours. Admin changes after activation stay intact.
No maintainer script regenerates initramfs or restarts anything. Actual initrd/boot
validation remains required after root integrates0.1.1 and reruns update-initramfs.

This supplements the existing data/slideshow packages. Source prepared and Linux
package tests executed; actual ISO/installed runtime acceptance belongs to root.

`customos-desktop-defaults`0.1.1 now sets both Cinnamon and GNOME background keys,
including the GNOME dark URI. Root's actual Live experiment proved that this
Cinnamon build renders the GNOME background preference: setting the Cinnamon
key alone left the old wallpaper. SVG works; no user migration/reset is needed.
User values retain their normal priority. No personal history or settings erased.

`build_runtime.py --rootfs VERIFIED_ROOTFS --output NEW_DIRECTORY` creates
`customos-branding-runtime`. Python Pillow is a build dependency only; the tested
builder reused the verified rootfs's Python3.12/Pillow and native libraries
read-only, with bytecode writes disabled. No build dependency was installed.

The persistent runtime package:

- Diverts actual Cinnamenu4.0/5.8 schemas, changing the separate menu-icon defaults
  to the central original raster logo. Global Cinnamon icon keys alone do not
  control Cinnamenu. Existing personal icon JSON files are untouched.
- Diverts the reviewed Slick Greeter configuration. Runtime 0.1.9 centers the
  login panel, disables the grid and hides the hostname. The UHD build uses
  the same pinned Ha Long image as desktop-defaults. Without NOVIRA_UHD_DIR
  the build selects the packaged static background. Ship matching packages.
  Do not enable LightDM automatic login or edit PAM from the branding package.
  See [login options](../../docs/compatibility/novira-login.md).
- Adds original central-palette raster assets, a native two-step Plymouth theme
  and checked daemon config without a forced Theme. Original theme and
  alternative registration remain available. Runtime0.1.1 adds the reversible
  alternatives policy above. **Regenerate initramfs after integration**;
  this package performs no hidden initramfs update, reboot or session restart.
- Adapts only Driver Check presentation modules. Hardware analysis, installation
  helper, Polkit and technical app IDs remain. Presentation strings use the
  central product name; explicit VNLF help/provider attribution remains upstream.
- Changes human NAME/PRETTY_NAME/DISTRIB_DESCRIPTION and adds CUSTOMOS_VERSION.
  ID, ID_LIKE, VERSION_ID, codenames, CARAMOS_BASE and upstream URLs stay intact.
- Adds `/etc/default/grub.d/90-customos-branding.cfg` with shell-quoted central
  GRUB_DISTRIBUTOR. Actual grub-mkconfig sources this after the inherited hardcoded
  CaramOS value. Run update-grub as part of the controlled build/install workflow.
  This is a normal conffile: remove can retain it; purge removes it. Admin edits
  receive normal DPKG conffile handling. Do not call remove a complete rollback.

`build_runtime.py --live ...` builds separate `customos-branding-live`, which
diverts the vendor `/usr/share/applications/ubiquity.desktop`: names/icon derive
from the central brand and Exec uses `/usr/bin/customos-installer`, not the old
sudo shell command. Casper normally copies that vendor entry to the Live desktop.
Root must include this package in the Live-only removal policy alongside the
guarded installer and slideshow adapter; keep the persistent runtime package.

All adapted source bytes are recorded in package inputs.json. Preinst verifies
their exact current/retained hashes before any diversion, refuses foreign
diversions or occupied backups, and retains the originals. Remove/purge restores
retained files; arbitrary root writers are outside this package boundary. No
baseline/staged rootfs or host was modified by this agent's package build/tests.

`apply_boot.py --iso-tree STAGED_ISO_TREE --assets RUNTIME_ASSET_DIRECTORY
--backup NEW_OUTSIDE_DIRECTORY` changes display labels/countdown and original
PNG artwork in BIOS/UEFI configs. The default keeps all boot commands intact.
The NOVIRA repacker opts into `--novira-live` for the Casper username and host
in the three GRUB and three ISOLINUX entries. It keeps `.disk/info`, the UUID
and other arguments, records before/after hashes and saves originals outside
the ISO. Apply only to a staged copy before md5sum/xorriso. Preserve fonts
and source/license notices.

For new NOVIRA images, run `stage_efi.py --live ROOTFS` after the runtime
branding is present, then `stage_mint_ui.py ROOTFS`. The former changes
the installer defaults that determine the EFI identity. Neither command
installs GRUB or edits firmware. See [dev27 evidence and limits](../../docs/compatibility/novira-efi.md).

Final artifacts/tests/hashes and runtime gates: RUNTIME-VALIDATION.md.
