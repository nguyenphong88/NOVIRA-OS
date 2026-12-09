# CustomOS progress — 2026-12-09

## Current state

CaramOS unchanged-source baseline build completed at 18:01:41+07:00 with exit0 and cleanup0. ISO 3,986,829,312 bytes; guest-generated SHA256 dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91. Host copy and independent hash verification are in progress. No CustomOS ISO yet; live boot, installer and desktop acceptance NOT RUN. Deep customization has not started.

Completed: full-history upstream clone with pinned App Center submodule; customos/develop branch; upstream remote push disabled; static core/apps/security/localization audits; signed Ubuntu cloud image verification; portable QEMU extracted inside ignored project artifacts. Ubuntu 24.04.5 builder booted under WHPX and SSH verified against serial host key. Linux ext4 root has 75 GiB available initially. Builder is 4 vCPUs/8 GiB; its memory readings are not desktop benchmarks.

Host: Windows NT 10.0.26300, Ryzen 7 5700X, 8 cores/16 threads, physical RAM 34,284,838,912 bytes; initial E free 200,480,305,152 bytes. Hypervisor present and firmware virtualization true; CIM SLAT field false conflicts with actual successful guest boot, so do not use that field alone to reject acceleration. WSL absent; Docker/QEMU absent from PATH. No host software installed or Windows features changed.

## Running work and next commands

Guest project-only QEMU uses artifacts/vm/build.qcow2, SSH 127.0.0.1:58222, loopback QMP 58241. The original WHPX guest later suffered systemd PID1 segmentation faults (error44/46) and kernel panic. Panic logs preserved under artifacts/logs/builder-panic-*.log. QMP quit closed the crashed VM; artifacts/vm/build-pre-recovery.qcow2 preserves its disk, and qemu-img check found no QCOW2 structural errors. No filesystem certification/root cause claimed. The same build disk now boots with TCG, PID initially13392; SSH works and guest dpkg --audit is empty. tools/customos/start-build-vm.ps1 -Accelerator tcg resumes this recovery environment. No host changes.

Guest preparation script tools/customos/guest-baseline-prepare.sh completed: tools installed and exact baseline cloned into /home/builder/src/CaramOS with native symlinks and clean Git status. Inspect /home/builder/prepare-launch.log and /home/builder/evidence/prepare.log.

Mint manifest signature authenticated; downloaded guest Cinnamon ISO SHA256 matched a081ab202cfda17f6924128dbd2de8b63518ac0531bcfe3f1a1b88097c459bd4. See docs/upstream/customos-mint-verification.md and guest evidence/mint-SHA256SUMS. Download took approximately 5m29s, then independent harness checksum check passed.

Baseline used original --prepare/--boot-only/--customize-only/--repack-only modes, CI=1 and Cinnamon. First customize attempt failed exit100 due an Ubuntu security mirror metadata/size mismatch; retry with a temporary APT no-cache/retry config completed. Both temporary download guard and APT config were removed before repack. Actual chroot audit VERIFIED both Tela hashes; source/submodule stayed clean. Build remains dependency-mutable and is not a reproducibility claim. Evidence copied to artifacts/baseline/evidence/ (build.log, result.txt, SHA256SUMS, empty source-status-after.txt, download-audit.txt). Historic failed/interrupted waiting results remain separately named. No build process is currently running.

Current work: copying ISO through SSH to artifacts/baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso; independently hash when transfer exits0. Then inspect BIOS/EFI boot records, prove temporary guard/config absent from payload, complete downloaded runtime review, and boot offline VM reference before installer/reboot and RAM/CPU baseline. Do not mistake a partial host copy for an ISO. Addendum source audits are in docs/architecture/independent-app-catalog-audit.md and update-recovery-source-audit.md; the exact owner addendum and requirement ledger are also recorded there. New update/catalog/Timeshift acceptance tests are NOT RUN.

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
| Baseline ISO / SHA256SUMS | PRODUCED in guest; independent host verification pending |
| CustomOS bootable ISO | BLOCKED pending baseline and implementation |
| BIOS/UEFI live boot, Cinnamon stability | NOT RUN |
| Installer, virtual-disk installation, reboot | NOT RUN |
| Windows-like desktop/shortcuts | NOT RUN |
| Vietnamese input fresh install/toolkit matrix | NOT RUN |
| App Center + Launcher install/open/update/uninstall | NOT RUN |
| Craft formats/PDF/print/associations | NOT RUN |
| OTA cannot overwrite CustomOS | NOT IMPLEMENTED / release blocker |
| 4 GiB reference RAM/CPU benchmarks | NOT RUN |
| Build log, installation guide, known issues, release checksums | NOT PRODUCED |
| Physical hardware | NOT RUN |

Quota tool mcp__codex_app__get_usage_limits is now available. Latest observation when discovered: 5h remaining85%, weekly remaining45%; these are a historical observation, not current guaranteed values. Check at milestones/before long operations; if either remaining5h <5% or weekly <2%, save evidence/status, checkpoint Git, stop agents and safely stop/checkpoint VMs/jobs, then end work. No percentage estimates when null/unavailable, no claim of continuous background monitoring. See AGENTS.md for owner's latest rule.
