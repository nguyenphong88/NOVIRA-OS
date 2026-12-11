# dev5 Live shutdown investigation

Status: **Source audit complete; runtime mount-mask/ejection verification OPEN.**
This is a read-only investigation. No shutdown script, boot argument, ISO, VM or
physical medium was modified by this audit. It does not replace installed-system
acceptance or claim a successful hardware test.

## Observed evidence

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| `artifacts/qa/dev5-remove-medium.png` | After the Casper remove-medium/Enter prompt, the console reports READ I/O errors on `sr0`, then `loop0`, followed by SQUASHFS fragment-cache/page read failures. It also shows a failed `cdrom.mount` unmount. | The screenshot has no timestamped tray-change event or complete mount/device trace. It cannot prove whether ejection, a remaining reader, virtual storage or image corruption caused the first failed read. |
| `artifacts/qa/dev5-shutdown-repeat.png` | `cdrom.mount` unmount fails before the Casper prompt and again afterward. `rofs.mount` and `/target` unmount successfully in the captured frame; swap is deactivated. | No optical/SQUASHFS error appears in that frame, but this is not a complete recording of the interval after Enter. It does not prove the original fault disappeared. |
| `artifacts/qa/dev3-live-shutdown.png` | The earlier dev3 Live also shows `cdrom.mount` unmount failure and successful `rofs.mount` unmount before `casper.service`. | This does not establish unchanged CaramOS/Mint behavior or identify the cause. It shows the mount warning was not introduced solely by the dev5 label-hook fix. |
| dev5 checksum records and guest Casper MD5 success | Host/guest SHA256 matched for the ISO; the normal Live integrity service returned successful status. The Live desktop and original installer operated. | Static integrity success does not guarantee the optical device remains readable after an eject operation. It is not a shutdown ordering test. |
| dev5 backend exit `0`, labels and coldboot greeter | The separate installation test completed; direct `blkid`/`lsblk` observed both root and GPT label `CustomOS`; the disk reached a greeter without ISO attached. | No complete installed GUI/18-check/default-reboot acceptance had been recorded at this audit's starting snapshot. Neither these results nor the Live warning establish a physical-drive fault. |

Artifacts above are ignored local evidence, not public source or binary releases.
See `customos-dev5-vm-validation.md` for the exact ISO hash and test history.

## Source and helper inspection

- `tools/customos/start-customos-dev-qa.ps1` attaches the Live ISO read-only as
  `media=cdrom`. Installed mode does not attach that ISO. Tests use a named
  disposable 64 GiB virtual disk and independent UEFI variables, with no physical
  disks, shares or NIC.
- `tools/customos/qmp.py` powerdown sends QMP `system_powerdown`; it does not itself
  eject the boot medium. Its separate `package-media` action opens/changes a tray
  only after uniquely matching an inserted `customos-packages-*` CD. The guard
  explicitly rejects changing original boot media. This action also exists in
  historical checkpoint `ebd6bcd`; action availability is not evidence that it
  was invoked during the recorded shutdown.
- `scripts/repack.sh` generates `md5sum.txt` over regular ISO-tree files excluding
  the checksum file and boot catalog/ISOLINUX entries altered by ISO generation.
  That recipe includes `casper/filesystem.squashfs`. The independent
  `verify-dev-iso.py` asserts exact manifest/removal data and their MD5 entries;
  its metadata result alone is not a separately executed full squashfs digest
  validation. Guest Casper integrity success is a separate recorded observation.
- Root subsequently copied the actual baseline's Casper service, stop script and
  `casper-bottom` directory into `artifacts/upstream-audit/dev5-shutdown` and
  confirmed native package version **casper 1.498**. These files were read for
  this audit; exact dev5 ISO initrd contents and Live mask state remain separate
  checks. Do not substitute another Ubuntu version's script.

The displayed error chain begins at an optical-device READ failure and then
propagates through the loop-backed lower filesystem. That is different evidence
from a standalone SQUASHFS decompression/checksum error. A remaining reader after
tray removal is a plausible hypothesis, **not a confirmed root cause**.

## Actual Casper 1.498 findings

| Captured source | SHA256 |
|---|---|
| `casper.service` | `9b0f18c4897aabbc2df8f8efd09512a6f86529ec9e22189ec1aca3a10a8676d0` |
| `casper-stop` | `25bd214ffef20ad7a2569073df3a2385cbb5bb5547adbf5f3cf1526e15a8206f` |
| `casper-bottom/25disable_cdrom.mount` | `81f66dd61cd3f861621bce1183d0c102cf07f61c731b82d23a9d93b0d13761ed` |
| `casper-bottom/99casperboot` | `b42ac286fe9128fba063d306c7bf1836eed84cbbda51e5cb40bec27258b240c0` |

1. The service deliberately has `DefaultDependencies=no`,
   `After=shutdown.target umount.target plymouth-halt.service
   plymouth-poweroff.service plymouth-reboot.service`, `Before=final.target` and
   `ExecStart=/sbin/casper-stop`. Moving it before unmount without further evidence
   would change an intentional upstream shutdown design.
2. `casper-stop` exits unless `/run/.casper-boot` exists, and exits for `find_iso=`
   boot. It also skips eject/prompt for the checked netboot/nonremovable cases.
   A normal QEMU virtual optical Live boot is not the same as a `find_iso=` boot.
3. Its source comment explicitly calls post-ejection caching "fragile and
   simple-minded". `cache_path` recursively processes eligible non-symlink files,
   checks dynamic dependencies through `ldd`, then opens each path for append
   with an empty `echo -n`. Do not treat that code as proof that every subsequent
   shutdown read is available without the medium.
4. It reads the device from the mounted `/cdrom` entry. For the removable case,
   it displays the remove-medium message at lines107–117, invokes
   `eject -p -m $device` at line119, **then** waits for a Plymouth keystroke or
   console input at lines123–126. Thus errors after the visible prompt may occur
   after guest-initiated ejection even before the operator presses Enter.
   Timestamped tray events are still needed to prove the failure sequence.
5. `25disable_cdrom.mount` removes `SYSTEMD_MOUNT_DEVICE_BOUND` from the relevant
   udev rules, retriggers `sr0` if present, and masks the Live root's
   `/lib/systemd/system/cdrom.mount` with a symlink to `/dev/null`. Its comments
   explain early device-bound unmount problems. A proposed custom mount unit
   with `DefaultDependencies=no` and `After=casper.service` is commented out,
   explicitly citing failed autopkgtests. Do not revive that workaround blindly.
6. `99casperboot` creates `/run/.casper-boot`. The presence of these scripts in a
   build rootfs does not establish that the **booted exact ISO's initrd** contains
   and executes them. `scripts/repack.sh` replaces Live `casper/initrd.lz` with the
   latest rootfs `/boot/initrd.img-*`; therefore the packed initrd is the relevant
   verification target, not just the source directory.

The cache list includes Plymouth executable/plugin directories and selected
fonts, but not `/usr/share/plymouth/themes`. This is a concrete consideration for
the new animated theme, not proof of the old error's cause. Its runtime must not
open a new frame filename on every refresh after optical ejection. Canonical
images/atlases should be loaded before the medium becomes unavailable, then
reused from memory; verify actual behavior and memory cost in VM.

## Exact checks for root to execute

The commands below are **NOT RUN by this audit agent**. Root controls the builder
and disposable VM. Bind `DEV5_ISO` to the already verified existing dev5 ISO path;
the first digest must match the recorded artifact before extraction. Extraction
writes only a new guest audit directory and does not execute archive contents.

```sh
sha256sum "$DEV5_ISO"
audit_dir=$(mktemp -d /home/builder/dev5-initrd-audit.XXXXXX)
xorriso -osirrox on -indev "$DEV5_ISO" \
  -extract /casper/initrd.lz "$audit_dir/initrd.lz"
lsinitramfs "$audit_dir/initrd.lz" | \
  grep -E '(^|/)scripts/casper-bottom/(25disable_cdrom.mount|99casperboot)$'
unmkinitramfs "$audit_dir/initrd.lz" "$audit_dir/unpacked"
find "$audit_dir/unpacked" -type f \
  \( -path '*/scripts/casper-bottom/25disable_cdrom.mount' \
     -o -path '*/scripts/casper-bottom/99casperboot' \) -exec sha256sum {} +
```

On the next **normal Live** boot, not the installed disk:

```sh
test -f /run/.casper-boot
cat /proc/cmdline
readlink /lib/systemd/system/cdrom.mount
readlink -f /lib/systemd/system/cdrom.mount
systemctl show cdrom.mount -p LoadState -p FragmentPath -p SourcePath \
  -p ActiveState -p DefaultDependencies -p BindsTo -p After -p Before -p Conflicts
for target in / /cdrom /rofs; do
  findmnt -n -T "$target" -o TARGET,SOURCE,FSTYPE,OPTIONS
done
losetup -l
```

Record actual symlink/unit results; do not force the expected state during the
test. `systemctl cat cdrom.mount` may return nonzero when masked, so that alone
is not a script failure. A missing/mismatched hook or missing mask is a narrowly
testable packaging/initrd divergence; preserve evidence and repair only that
proven divergence before considering broad ordering changes. A present mask
with the same warning means the warning needs further runtime explanation.

## Required next evidence

1. Baseline Casper version/source/hash and ordering inspection are now complete
   above. Verify that the exact dev5 ISO initrd contains the expected hooks and
   that the running Live mount mask matches their intended result. If an exact
   ISO rootfs inspection shows different Casper files, capture/diff those too.
2. On a new Live boot of the exact verified ISO, record mount/loop backing state
   and timestamps before poweroff. Observe QMP tray/media state and events from
   before shutdown through prompt, Enter and VM exit. Preserve the original
   optical file; do not manually force-eject the host's boot ISO.
3. Capture the final console interval continuously or at sufficient milestones.
   The serial getty log stops when its service exits, so its silence is not proof
   that the later kernel/system-shutdown interval was clean.
4. If necessary, compare the same sequence using the unchanged baseline under the
   same QEMU profile. This can identify inherited behavior; it does not make an
   error acceptable without assessing whether Live use, data flush or shutdown
   completion is affected.

## Mitigation boundary

No code mitigation is justified yet. Do not hide the messages, disable integrity
checks/security/logging, replace the error with a PASS, or force-kill QEMU during
installation. Do not add an arbitrary delay to mask a race.

If exact source and event ordering prove that guest ejection precedes completion
of required lower-filesystem reads, implement the smallest checked **Live-only**
ordering/reader fix using an overlay/package/hook with preserved upstream source
and rollback. Verify it against the actual package version/source hash, then
repeat normal Live shutdown and disk-install/coldboot tests. Do not apply an
unverified system-wide installed shutdown change merely to remove a Live warning.

Until those checks execute, the Live removal issue remains OPEN. Root may report
the independently demonstrated installation/coldboot milestones, but full v0.1
shutdown/release acceptance must not be inferred from them.
