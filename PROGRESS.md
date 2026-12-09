# CustomOS progress — 2026-12-09

## Current state

CaramOS unchanged-source baseline build completed at 18:01:41+07:00 with exit0 and cleanup0. ISO 3,986,829,312 bytes; independently verified Windows SHA256 dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91 matches guest checksum. BIOS Live Cinnamon smoke PASS. Installer wizard reached language/keyboard pages after explicit Xauthority; disk installation/reboot, UEFI and benchmarks pending. No CustomOS ISO yet. See docs/compatibility/baseline-validation.md.

Completed: full-history upstream clone with pinned App Center submodule; customos/develop branch; upstream remote push disabled; static core/apps/security/localization audits; signed Ubuntu cloud image verification; portable QEMU extracted inside ignored project artifacts. Ubuntu 24.04.5 builder booted under WHPX and SSH verified against serial host key. Linux ext4 root has 75 GiB available initially. Builder is 4 vCPUs/8 GiB; its memory readings are not desktop benchmarks.

Host: Windows NT 10.0.26300, Ryzen 7 5700X, 8 cores/16 threads, physical RAM 34,284,838,912 bytes; initial E free 200,480,305,152 bytes. Hypervisor present and firmware virtualization true; CIM SLAT field false conflicts with actual successful guest boot, so do not use that field alone to reject acceleration. WSL absent; Docker/QEMU absent from PATH. No host software installed or Windows features changed.

## Running work and next commands

### Latest quota checkpoint supersedes running descriptions below

QA installation is INCOMPLETE. Snapshot **quota-1796817552** was saved at18:59:12+07:00 and verified in `info snapshots` (3.77GiB RAM state). Metadata: artifacts/qa/checkpoint-58242.json. QA was paused/QMP-quit; builder gracefully powered off. No project QEMU process remained. This is a lab QEMU checkpoint; restore/load is NOT RUN and is not a Timeshift recovery PASS.

Resume only the named artifacts/qa/baseline-bios-install.qcow2 disk, using the same QEMU/config/media. Loading replaces this QA VM's saved disk/RAM state. Verify target and snapshot first:

```powershell
./tools/customos/start-baseline-qa.ps1 -Firmware bios -Accelerator tcg -DebugConsole -Paused
python tools/customos/qmp.py --port 58242 checkpoints
python tools/customos/qmp.py --port 58242 load-checkpoint quota-1796817552
python tools/customos/qmp.py --port 58242 resume
```

`-Paused` prevents a fresh boot from writing disk before restore. Do not boot the partial installed system or regenerate media. Snapshot is during file copy (~8.1GiB target), not installation success. QA account/password details are below; password only persists as DPAPI ciphertext.

All sub-agents completed. custom/installer/** remains DRAFT / NOT INTEGRATED. Initial12 headless tests passed an earlier revision. Security review blocked missing live-only guard and privileged GTK user-config exposure. Master added boot=casper guard, root-owned privileged config, literal-path checks, original wrapper exec and removed package NOPASSWD grant. Final revision syntax-checked only. Re-run/extend Linux tests, independently review, build/validate DEB/sudoers and test VM before integration.

Latest quota before final checkpoint:5h6%, weekly33% (historical). Read the actual tool again before work. Stop threshold: either5h<5% or weekly<2%. No long work near this boundary; preserve state first.

Guest project-only QEMU uses artifacts/vm/build.qcow2, SSH 127.0.0.1:58222, loopback QMP 58241. The original WHPX guest later suffered systemd PID1 segmentation faults (error44/46) and kernel panic. Panic logs preserved under artifacts/logs/builder-panic-*.log. QMP quit closed the crashed VM; artifacts/vm/build-pre-recovery.qcow2 preserves its disk, and qemu-img check found no QCOW2 structural errors. No filesystem certification/root cause claimed. The same build disk now boots with TCG, PID initially13392; SSH works and guest dpkg --audit is empty. tools/customos/start-build-vm.ps1 -Accelerator tcg resumes this recovery environment. No host changes.

Guest preparation script tools/customos/guest-baseline-prepare.sh completed: tools installed and exact baseline cloned into /home/builder/src/CaramOS with native symlinks and clean Git status. Inspect /home/builder/prepare-launch.log and /home/builder/evidence/prepare.log.

Mint manifest signature authenticated; downloaded guest Cinnamon ISO SHA256 matched a081ab202cfda17f6924128dbd2de8b63518ac0531bcfe3f1a1b88097c459bd4. See docs/upstream/customos-mint-verification.md and guest evidence/mint-SHA256SUMS. Download took approximately 5m29s, then independent harness checksum check passed.

Baseline used original --prepare/--boot-only/--customize-only/--repack-only modes, CI=1 and Cinnamon. First customize attempt failed exit100 due an Ubuntu security mirror metadata/size mismatch; retry with a temporary APT no-cache/retry config completed. Both temporary download guard and APT config were removed before repack. Actual chroot audit VERIFIED both Tela hashes; source/submodule stayed clean. Build remains dependency-mutable and is not a reproducibility claim. Evidence copied to artifacts/baseline/evidence/ (build.log, result.txt, SHA256SUMS, empty source-status-after.txt, download-audit.txt). Historic failed/interrupted waiting results remain separately named. No build process is currently running.

Current work: offline BIOS QA. First ISO firmware boot reached Cinnamon. A later debug VM uses ISO-extracted kernel/initrd plus serial console (not additional firmware evidence), PID initially17320, QMP58242, serial58224. Serial login caram, empty live password; socket helper tools/customos/vm-console.py. Named target only artifacts/qa/baseline-bios-install.qcow2 (64GiB). Disk inventory verified only this disk, read-only CDROMs, loop and ZRAM; GUI confirmed vda ESP/ext4 before formatting. Actual vda2=513MiB FAT /target/boot/efi, vda3≈63.5GiB EXT4 /target. Installer now COPYING files (~7.5GiB in target at18:57), NOT FINISHED/NO installed reboot acceptance. Account qa, hostname customos-qa, timezone Ho Chi Minh, keyboard US, password required, no home encryption. Random password only persisted as current-Windows-user DPAPI ciphertext artifacts/qa/baseline-qa-password.dpapi; tools/customos/qa-credential.py type uses stdin to QMP, never prints plaintext or puts it in argv. Do not publish/copy credential ciphertext as release material. Work through wizard by observed screenshots/QMP tablet; do not infer click success before UI settles (TCG is slow). No real disks attached or touched.

Quota-safe VM preservation helper: qmp.py --port58242 checkpoint pauses VM and saves a uniquely named internal QCOW2 snapshot including RAM, recording artifacts/qa/checkpoint-58242.json. Confirm returned result plus `checkpoints` listing before claiming success. `resume` continues an already paused process. If process was stopped, start exact same BIOS DebugConsole configuration, then verify target and use `load-checkpoint <recorded-name>` before `resume`; loading replaces that QA VM's state, never use on other targets. Do not discard installation RAM by powering off mid-copy without a verified checkpoint. Builder currently idle, can shut down gracefully with SSH sudo poweroff. Addendum update/catalog/Timeshift tests remain NOT RUN.

Installer launch diagnosis: inherited Mint GTK cursor-exception handler requests reboot; missing-Xauthority sudo probe reproduced GDK NULL constructor; explicit file passed and opened wizard. First GUI-run failure's full environment remains unproven because Cinnamon itself has Xauthority. Core agent exclusively implements guarded launcher DEB in custom/installer/**, no upstream source edits. Review before integration. Manifest audit found stale Mint inventory despite final DPKG containing no LibreOffice. Preserve removal policy and regenerate inventory for custom build. Detailed evidence in docs/compatibility/baseline-validation.md and two upstream audits.

SSH from root: `ssh -i artifacts/vm/build_ed25519 -p 58222 -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=artifacts/vm/known_hosts builder@127.0.0.1`. Read operations may need scoped sandbox escalation. Graceful shutdown: guest `sudo poweroff`. tools/customos/start-build-vm.ps1 resumes existing media. Do not regenerate/delete virtual disks or reinitialize keys casually.

## Open technical issues

- Source ISO authentication absent upstream; handled externally for baseline.
- Mutable download hooks and APT packages prevent reproducibility solely from root commit; record artifacts and harden after baseline.
- CaramOS daily OTA and independent App Center replacement can overwrite customizations. Isolation is not implemented; security updates must remain.
- Autologin keyring is unencrypted by upstream policy; explicit CustomOS decision pending.
- Full third-party license/asset inventory pending; root GPL is insufficient for all payloads.
- ArtCraft defaults to close-to-tray; lifecycle integration/update ownership still open. Linux runtime/Office compatibility untested.
- Windows checkout CRLF/symlink placeholders must never be copied as build rootfs; native guest clone required.

## Acceptance

| Criterion | State |
|---|---|
| Ubuntu builder image signature/hash | PASS, recorded verification only |
| Ubuntu builder boot + SSH | PASS, build environment only |
| Mint checksum manifest signature + downloaded ISO bytes | PASS, actual guest sha256sum checks |
| CaramOS baseline build | PASS build only, exit0/cleanup0, 18:01:41 |
| Baseline ISO / SHA256SUMS | PASS independent host verification, artifact only |
| CustomOS bootable ISO | BLOCKED pending baseline and implementation |
| BIOS Live boot + Cinnamon | PASS smoke, offline VM only; extended stability pending |
| UEFI Live boot | NOT RUN |
| Installer, virtual-disk installation, reboot | Wizard opened; full installation/reboot pending |
| Windows-like desktop/shortcuts | NOT RUN |
| Vietnamese input fresh install/toolkit matrix | NOT RUN |
| App Center + Launcher install/open/update/uninstall | NOT RUN |
| Craft formats/PDF/print/associations | NOT RUN |
| OTA cannot overwrite CustomOS | NOT IMPLEMENTED / release blocker |
| 4 GiB reference RAM/CPU benchmarks | NOT RUN |
| Build log, installation guide, known issues, release checksums | NOT PRODUCED |
| Physical hardware | NOT RUN |

Quota tool mcp__codex_app__get_usage_limits is now available. Latest observation when discovered: 5h remaining85%, weekly remaining45%; these are a historical observation, not current guaranteed values. Check at milestones/before long operations; if either remaining5h <5% or weekly <2%, save evidence/status, checkpoint Git, stop agents and safely stop/checkpoint VMs/jobs, then end work. No percentage estimates when null/unavailable, no claim of continuous background monitoring. See AGENTS.md for owner's latest rule.
