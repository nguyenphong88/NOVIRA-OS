# CustomOS progress — 2026-12-09

## Current state

Phase 0 in progress. No CustomOS ISO and no successful CaramOS baseline build yet. Deep customization has not started.

Completed: full-history upstream clone with pinned App Center submodule; customos/develop branch; upstream remote push disabled; static core/apps/security/localization audits; signed Ubuntu cloud image verification; portable QEMU extracted inside ignored project artifacts. Ubuntu 24.04.5 builder booted under WHPX and SSH verified against serial host key. Linux ext4 root has 75 GiB available initially. Builder is 4 vCPUs/8 GiB; its memory readings are not desktop benchmarks.

Host: Windows NT 10.0.26300, Ryzen 7 5700X, 8 cores/16 threads, physical RAM 34,284,838,912 bytes; initial E free 200,480,305,152 bytes. Hypervisor present and firmware virtualization true; CIM SLAT field false conflicts with actual successful guest boot, so do not use that field alone to reject acceleration. WSL absent; Docker/QEMU absent from PATH. No host software installed or Windows features changed.

## Running work and next commands

Guest project-only QEMU uses artifacts/vm/build.qcow2, SSH 127.0.0.1:58222, loopback QMP 58241. Check PID from artifacts/vm/qemu.pid and inspect serial.log/qemu-stderr.log. Sandbox cannot enumerate this process or initialize WHPX reliably; scoped unsandboxed commands worked. One MSI injection warning appeared but guest reached login and SSH; hardware acceleration stability is still to be tested under build load.

Guest preparation script tools/customos/guest-baseline-prepare.sh completed: tools installed and exact baseline cloned into /home/builder/src/CaramOS with native symlinks and clean Git status. Inspect /home/builder/prepare-launch.log and /home/builder/evidence/prepare.log.

Mint manifest signature authenticated; expected Cinnamon ISO digest a081ab202cfda17f6924128dbd2de8b63518ac0531bcfe3f1a1b88097c459bd4. See docs/upstream/customos-mint-verification.md. Download script tools/customos/guest-fetch-mint.sh separately downloads and checks the ISO, without starting build.

Current guest job: bash /home/builder/guest-run-baseline.sh, initially PID 9208. It waits for the independently checksum-verified Mint download, then invokes original --prepare/--boot-only/--customize-only/--repack-only modes with CI=1, Cinnamon only. Source stays unchanged. A temporary guest-rootfs wget guard requires the exact reviewed Tela ZIP/installer; both guard and audit files are removed before repack. This disclosed build-tool environment does not make other mutable dependencies reproducible. Review: docs/upstream/customos-baseline-download-review.md. The harness was syntax checked; guard guest acceptance/rejection checks are in progress. /home/builder/evidence/baseline/build.log and result.txt record actual phase/exit. A previously stopped waiting job's result is retained as interrupted-wait-result.txt and is not a build failure.

Next: monitor download and actual build; preserve build.log externally, record actual exit, compute SHA256 only for produced ISO. Stop on failure and diagnose; no phase 2 shortcut. VM boot/installer/benchmarks follow build. Latest host script may contain result-history handling added after the current waiting job was started; do not overwrite running scripts. Use saved source pin/evidence to resume.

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
| Mint checksum manifest signature | PASS, ISO bytes pending |
| CaramOS baseline build / ISO / SHA256SUMS | NOT RUN |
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

No reliable quota API is available; no quota monitoring claimed. Checkpoint at milestones. See Git log for saved checkpoint rather than assuming a hash from this document.
