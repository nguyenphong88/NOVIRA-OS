# QEMU timer investigation — 2026-12-10

Host is unchanged Windows; project portable QEMU10.2, TCG multi-thread, q35/qemu64. Two builder cold boots failed before userspace with IO-APIC timer panic. Logs: artifacts/logs/builder-tcg-timer-panic.log and builder-tcg-timer-panic-retry.log. This recurs independently of the CustomOS rootfs and is not evidence of a CustomOS package regression.

Actual `qemu-system-x86_64 -machine q35,help` lists hpet=<bool>. Builder boot with **q35,hpet=off** reached Ubuntu login/cloud-init and SSH, preserving its original kernel and kernel timer checks. This is one successful virtual hardware profile test, not proof of the root cause or repeat-boot stability. No noapic/no_timer_check kernel option was used; nothing is embedded in the ISO. New helper option is `start-build-vm.ps1 -Accelerator tcg -DisableHpet`; actual profile/PID in artifacts/vm/build-vm-config.json.

CustomOS diagnostic Live at this time boots under the original q35 profile with2vCPU/4GiB. Compare QA results within their recorded hardware profile; VM results do not establish physical-device compatibility. Baseline original images/disks and panic logs are preserved.
