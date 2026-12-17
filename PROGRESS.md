# CustomOS progress — 2026-12-10

### 2026-12-17 • dev28, sau Preview 9

Từ 19dbb5b, checkpoint 7b0db3d và lần sửa tiếp theo cho thứ tự tháo
đĩa Live. Đã kết thúc các VM dev28. Phiên độc lập Bridge vẫn hoạt động
khi kiểm tra, không gộp mã. Không sửa ISO gốc hoặc đĩa máy thật.
dev28-ordering3 và restart3 đạt kiểm tra nhật ký serial và QMP, usb3
đạt phần QMP. Xem docs/compatibility/novira-preview9-fixes.md để phân biệt
các lần thất bại, lệnh thử lại và giới hạn. Có thể tiếp tục từ lệnh
`python -B tools/customos/qa-dev28-log.py ordering` rồi kiểm tra restart, usb.
Tiếp theo cần dựng trên lớp ghi sạch sau khi đối chiếu gói Bridge đích và
thử ISO tích hợp từ đầu, bao gồm nút nguồn Cinnamon, cài đặt và reboot.
Console tắt nguồn qua terminal, màn đen khi mở Live và lỗi D-Bus sớm
vẫn cần kiểm tra riêng. Không coi v0.1 hoặc thử nghiệm máy thật đã đạt.

### 2026-12-17 • dev27 sau Preview 9

Checkpoint e469dda trên codex/novira-desktop. Đã thử bản sửa trên bản sao
dev25, OVMF riêng. Cài lại GRUB không tạo mục NOVIRA trùng. Boot đĩa duy nhất
từ EFI/novira/shimx64.efi đến LightDM. Thử riêng tham số Casper trên kernel
và initrd của Preview 9 cho kết quả novira@novira, Cinnamon và App Center hiện
sau màn đen dài trên TCG. Có lỗi D-Bus sớm cũng thấy trên baseline. 10 kiểm thử
tự động đạt. Bằng chứng và giới hạn ở docs/compatibility/novira-efi.md.
Không cập nhật máy đã cài, không thay đổi ISO Preview 9 đã giao. Chưa xác nhận
độ ổn định Live, cập nhật GRUB, Secure Boot hoặc cài mới từ ISO tiếp theo.

FAILED khi thoát Live chẩn đoán. Sau yêu cầu tháo đĩa, lỗi sr0, loop0, squashfs
và tháo /cdrom. Ảnh artifacts/qa/dev27-exit5.png. Đã đóng riêng phiên Live
không đĩa ghi bằng QMP quit vì không tự thoát. Cả ba lượt dev27 đã dừng.

Tiếp tục bằng git log -5 --oneline codex/novira-bridge và đối chiếu báo cáo task
riêng trước khi chọn phiên bản thử. Không tự merge. Khi dựng ảnh tiếp theo phải
đưa đủ custom/branding và guest-custom-repack.sh vào stage. Dành VM, cổng và
đĩa trắng mới cho lượt cài. Giữ công cụ dev23/dev25 ghim vào ảnh cũ, đổi quy
trình thử Live mới sang tên novira. Kiểm tra lại bằng check_media.py và
qa-efi-identity.py như tài liệu dev27. Không tái sử dụng đĩa dev25 để cài mới.

## Current milestone

### Resumed work (2026-12-10 afternoon; supersedes older running state below)

Baseline repeated installed boot reached login; preserved original and created customos-bios-integration.qcow2 overlay. Actual installed policy/branding lifecycle, Live checksum scan, guarded welcome launch, WebKit slideshow rendering, offline CustomOS App Center picker, fresh-user desktop defaults and GTK Telex smoke executed. Detailed limits/evidence: docs/compatibility/customos-integration-2026-12-10.md. No full CustomOS acceptance.

Native separate checkout /home/builder/src/CustomOS and build/customos stage now contain8 reviewed packages and2074-package regenerated manifest. Offline integration completed; baseline source/rootfs untouched. Development repack currently running; log /home/builder/custom-repack.log, intended output /home/builder/src/CustomOS/CustomOS-0.1-dev-cinnamon-amd64.iso. Check actual process/log/output before any next action; do not rerun while compression active. Initial CRLF transfer error fixed through explicit LF attribute and byte-verified archive. Guest Git checkout c8a1383 plus reviewed repack source from9bfc1a1 archive (not yet fast-forwarded to that commit).

Current QA is original Live DebugConsole on integration disk, serial loggedcaram; packageCD02 remains (attempt03 refused locked medium). Installed UI0.1.0 works offline but Livewarning retains CaramOS; staged finalUI0.1.1 fixes text, runtime finalrevisionNOTRUN. Live process/AppCenter may cache oldvalues. Do not claim new desktop session/layout acceptance from defaults queries. All assigned agents finished. Actual quota must be re-read; last observed5h21%/week88% before repack/typing.

Unchanged-source CaramOS ISO build, BIOS/UEFI Live smoke and BIOS virtual-disk installation completed. Installed BIOS cold boot reached LightDM, QA login and full Cinnamon desktop on the second attempt. First attempt panicked with IO-APIC timer failure; stability remains OPEN. No CustomOS ISO yet; v0.1 acceptance is incomplete. See docs/compatibility/baseline-validation.md.

Baseline source pin: 0da43babd28467a667dfd05e55ad8fff3ac862c6; App Center submodule 2ff73bb661424c253ba75f758a4896db6b18abd5. Local full-history clone/fork on customos/develop; upstream fetch is https://github.com/VN-Linux-Family/CaramOS.git, push DISABLED. No GitHub-account fork/public repo/push/publication.

## Build evidence

ISO artifacts/baseline/CaramOS-1.5.4.5-cinnamon-amd64.iso, 3,986,829,312 bytes. SHA256 dfd426c80c6e35aece37e168a04be6626c2af26ba94c1dcf54c78dac96342e91 independently matched on Windows. Build finished 2026-12-09 18:01:41+07, exit0/cleanup0. Logs/pins/download audit/SHA256SUMS under artifacts/baseline/evidence/. Original staged upstream modes; reviewed temporary download guard and APT retry config removed before repack. Signed Mint/Ubuntu inputs verified; source/submodule clean in native Linux clone. Mutable package/download inputs mean this is not reproducibility certification.

## Running VMs and recovery

- Builder: artifacts/vm/build.qcow2, QMP58241, SSH58222. Ubuntu24.04 TCG, native ext4 checkout /home/builder/src/CaramOS. Do not modify its baseline rootfs until a separate custom staging plan/checkpoint exists. Earlier WHPX builder PID1/panic remains unexplained; artifacts/vm/build-pre-recovery.qcow2 and panic logs retained. Structural QCOW2 check alone is not filesystem certification.
- QA: artifacts/qa/baseline-bios-install.qcow2 only, 64GiB; q35 TCG, qemu64,2vCPU,4096MiB,std VGA,USB tablet, no NIC/shares/physical disks. Current boot is INSTALLED, no ISO, normal BIOS/GRUB (not direct kernel). QMP58242, serial58224. Start helper records actual PID/config. Serial shell logged in as qa; do not assume this remains true after restart.
- First installed cold boot timer-panic screenshot baseline-installed-boot-02.png. Identical retry reached desktop: baseline-installed-desktop-03.png, baseline-idle-warmup.png. No noapic/no_timer_check workaround used. Root=/dev/vda3 EXT4, kernel6.14.0-37-generic, normal installed root UUID cmdline. Installed dpkg --audit empty; timezone Asia/Ho_Chi_Minh. Resolver symlink resolves to existing systemd-resolved stub, service active; offline DNS resolution NOT TESTED.
- Completed pristine install checkpoint quota-1796835748 (3.83GiB RAM) verified in info snapshots. Save took several minutes and client timed out before actual completion; latest metadata corrected artifacts/qa/checkpoint-58242.json. Original mid-copy snapshot quota-1796817552 retained. Do not load either casually: loading replaces QA disk/RAM state. Snapshot restore PASS applies only to earlier lab checkpoint, not Timeshift. After pristine checkpoint, enabled serial-getty@ttyS0 on installed target solely for QA. No ISO/source change.
- Current desktop first-run driver/App Center windows closed around guest00:16:29 on fresh boot. Idle warm-up/benchmark pending. Installed clock now matches host; old restored Live clock was behind. Screenshot can lag during TCG startup; observe settled UI before clicking again.

Start stopped installed QA (only after confirming no existing QMP listener):

```powershell
./tools/customos/start-baseline-qa.ps1 -Firmware bios -Boot installed -Accelerator tcg -SerialSocket
python tools/customos/qmp.py --port 58242 screenshot installed-current.png
python tools/customos/vm-console.py --enter --wait 3
```

Do not use DebugConsole for installed boot. For pristine Live checkpoint restore, use BIOS Live DebugConsole Paused configuration matching the saved snapshot, verify snapshots, load exact name, then resume. qmp.py now supports --timeout 600 for slow saves (tool execution must yield/poll); timeout means unknown outcome until actual snapshot list verifies it, never reissue save blindly.

## Credentials and tools

QA password persists only as current-Windows-user DPAPI ciphertext artifacts/qa/baseline-qa-password.dpapi. qa-credential.py type sends via QMP into an observed password field; serial sends via stdin only after an observed Password prompt with echo off. Never log plaintext/put it in argv. vm-console.py supports stdin redaction. Tools/keys/media/disks ignored; do not publish them. Public marker probe verified serial echo-off behavior before credential use.

Builder SSH: ssh -i artifacts/vm/build_ed25519 -p 58222 -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=artifacts/vm/known_hosts builder@127.0.0.1. Project guest sudo only; no host administrator changes. Start builder using tools/customos/start-build-vm.ps1 -Accelerator tcg.

## Prepared modules (not integrated)

- 8c761b2 custom/installer: guarded original Ubiquity launcher,24 Linux tests, DEB build and visudo validation PASS; independent bounded review found no confirmed remaining privilege-escalation blocker. Actual Live positive/negative/auth/install-remove tests NOT RUN. DEB under artifacts/packages/. See module VALIDATION.md; tests do not certify security.
- 9e6e3f1 custom/branding: centralized brand.json, original SVGs, offline Vietnamese slideshow, optional reversible index diversion. Eight Linux tests PASS incl temp-root diversion lifecycle; actual package/GTK rendering tests pending. Replaces promotional presentation while retaining attribution; App Center/boot/login/OS-ID are not implemented by this module.
- b72362d custom/update-isolation: reversible CLI diversions, narrowly scoped systemd conditions and exact OTA/AppCenter package APT pins. Eight Linux temp-root DPKG/APT tests PASS. No real installation/online acceptance. Existing CaramOS OTA Cinnamon/Nemo DPKG triggers still write on desktop upgrades: release blocker. Keep Mint/Ubuntu security updates and Lotus eligible. No own server/key/channel published.
- All assigned agents finished; no concurrent file edits currently required. Root owns shared docs/tools and integration. Do not copy Windows checkout as Linux rootfs (CRLF/symlink placeholders); use native source or explicitly preserve LF/modes.

## Known issues and next work

1. Complete measured 4GB baseline with explicit workload/warm-up/CPU/MemAvailable/swap/ZRAM; no current idle result. qa-benchmark.py staged /tmp/customos-qa/qa-benchmark.py in QA, read-only10 one-second samples. TCG measurements are not physical performance acceptance.
2. Repeat installed boot to assess timer failure; investigate QEMU/guest clocks without hiding kernel checks. Do not call VM stable from one successful retry.
3. Installed casper-md5check.service fails because /cdrom/md5sum.txt absent. Unit lacks Live-only condition. Preserve real Live integrity checking; implement/test scoped installed-vs-Live gating. Other journal warnings include missing pam_lastlog.so on lab serial login/keyring; investigate separately. No blanket service suppression.
4. Regenerate stale full ISO manifest from actual DPKG while preserving removal policy. Original packed DPKG has zero LibreOffice despite stale manifest LO entries. See upstream audit.
5. Validate/integrate installer/branding/isolation packages offline in disposable clone/Live VM, resolve OTA desktop triggers, then test updates/privacy before enabling network. Baseline rootfs/ISO remains unmodified.
6. Implement Windows-like taskbar/shortcuts/settings, separate signed minimal catalog and verified official ArtCraft lifecycle; Vietnamese GTK/Qt/browser/Craft matrix; Lite/Standard/ZRAM; Timeshift VM update/restore; full license inventory. All remain NOT RUN or incomplete. No Office compatibility claim.
7. Build CustomOS ISO only after integration gates, then complete VM install/reboot/checksums/docs. Physical hardware remains NOT RUN. Do not publish/push without owner authorization.

## Quota and safe stop

Use actual mcp__codex_app__get_usage_limits at milestones/before long work. Latest observation:5h19% remaining, weekly20% (historical, re-read). Stop if EITHER5h<5% OR weekly<2%. Never estimate missing data. Checkpoint docs/Git, finish/stop agents, gracefully poweroff installed QA via normal guest controls and builder via sudo poweroff; verify QEMU exits. If mid-transaction, verified RAM checkpoint before quit. Long snapshot writes must finish, not be killed on timeout. No continuous/background monitoring claim.

## Acceptance

Build/hash, BIOS Live, UEFI Live, BIOS installation and one installed desktop smoke PASS within VM scope. Timer reliability issue and residual failed service remain OPEN. CustomOS ISO, Windows-like desktop, full Vietnamese input, App Center/ArtCraft lifecycle, OTA isolation in VM, Timeshift restore and physical hardware NOT ACCEPTED. Addendum ledger: docs/architecture/update-backup-recovery-requirements.md. PROJECT.md remains scope; preserve upstream notices and owner's no-host-change/no-publication constraints.

## Measured baseline and safe stop (2026-12-10)

After first-run windows closed at00:16:29, read-only10x1s measurements started00:21:36 (over5min warm-up), no application windows except desktop, QA offline2vCPU/4GiB TCG. MemTotal4,010,464KiB, MemAvailable3,075,380–3,075,384KiB; Total-Available913.16–913.17MiB. Report this definition, not summed process RSS or physical-machine acceptance. Guest CPU busy averaged0.0%, iowait0.101%; short guest-counter sample under software emulation, not a hardware performance guarantee. Swap used0. ZRAM2,053,111,808bytes, zstd, priority100; /swapfile3,991,548KiB priority-2. zramctl --json unsupported; raw sysfs supplement preserved. Raw data: artifacts/qa/baseline-idle.json, baseline-idle-serial.txt, baseline-zram-shutdown.txt. Browser/office workload NOT RUN.

Quota reached5% remaining five-hour /18% weekly at closing observation. No new implementation started; finishing records and safe shutdown before exhaustion. QA systemctl poweroff authenticated at observed password prompt; builder guest sudo poweroff requested. Verify both QEMU processes are absent before next boot. Installed disk can be cold-booted using commands above; do not restore old pristine snapshot unless intentionally reverting QA instrumentation/state. No Timeshift restore claim.

Installer0.1.1 source now includes independent persistent customos-live-integrity-policy binary package, only ConditionKernelCommandLine=boot=casper; no missing-file bypass/mask/ExecStart change.24 tests/build PASS; real non-Live condition evaluation passed rejection; actual Live/installed service runtime and lifecycle NOT RUN. Both DEBs/hashes under artifacts/packages/ and custom/installer/VALIDATION.md. Root reviewed narrow package/scripts; not integrated. Agent finished/stopped. Next session: verify current quota; start builder/installed QA, assess repeat boot reliability, validate policy runtime and complete Vietnamese/input/module integration gates.

Final stop verified: no project QEMU process remained after graceful shutdown of QA and builder. Git checkpoint e1f2088 records completed baseline smoke/measurement and prepared modules; no build/benchmark/agent job remains active.

### Development ISO produced (supersedes earlier repack-running note)

Host artifact artifacts/customos/CustomOS-0.1-dev-cinnamon-amd64.iso, SHA256 00618167376d530266e9a7cdd9d0356d4ea69d1641d3995c340c4b3f4351306a, 3,986,829,312bytes independently verified. Actual ISO manifest2074/policy/MD5 checks PASS; build logs copied artifacts/customos/. Native source stage preserved; build no longer running. NewISO UEFI QA running QMP58243 (start-customos-dev-qa.ps1); separate blank64GiB customos-dev-install.qcow2, no network. Old Live integration QA shut down via serial Enter after medium-removal prompt, no installation running. NewISO currently Plymouth, desktop outcome pending. This is a development artifact, not v0.1 acceptance. Remaining gates include fullbranding/ArtCraft/signedcatalog/Timeshift/performance/inputmatrix/ISOinstallation/reboot.

### Final new-ISO UEFI smoke and next work

NewISO UEFI Live Cinnamon PASS smoke; finalUI0.1.1 offline picker displays CustomOS Live warning/logo in actualISO (customos-dev-uefi-app-center-final.png), taskbarappsleft. Wallpaper and Start icon still upstream despite fresh-profilequeries: investigate per-user/migration/applet settings ownership before claiming brand activation. Boot/Plymouth/driver labels also remain upstream. No CustomOS ISO installation or reboot yet. Next: repeat newISO boot and inspect actual dconf user precedence, finish branding, guarded fullinstall path, ArtCraft lifecycle, signedcatalog/LKG, Timeshift and remaining acceptance gates. Do not call developmentISO RC/v0.1complete. Allagentsdone; nobuild/packagejobongoing. Builder graceful shutdown reachedpoweroff after unattended-upgrades wait. NewLiveQA shutdown chosen throughGUI andmediumremoval acknowledged; verify QEMU absence below. Nativecheckout retains sourcec8a1383 plus reviewedrepack/LFarchivefrom9bfc1a1; use sourcebundle/fastforward before futurechanges, preserve build/customos andbaseline.

Safe stop verified: no QEMU process remains, no command/build/agent jobs remain. Final source checkpoint f926eb1; artifact retained locally with SHA256SUMS. Last observedquota5h5%/week85%; stopped newwork andcompletedshutdown nearthreshold. Resume from this checkpoint and read actualquota before starting VMs.

### Resume request — quota gate

Owner requested continuation, but live get_usage_limits returned usedPercent97 in300-minute window (3% remaining) and15 in10080-minute window (85% remaining). This is below the agreed5h5% stop threshold. Read-only checkpoint/workspace review completed; Git was clean and no QEMU process present. No VM started, no new implementation/test/build begun. Preserve1441645 milestone and resume only after actual quota observation permits work. Next work remains branding ownership and CustomOS ISO virtual-disk installation/reboot, followed by remaining acceptance gates.

## Quota stop checkpoint — branding completion work

Live API reached five-hour3% remaining /weekly69%, so no repack/install test started. Diagnostic Live VM was shut down cleanly; only builder remains while final read-only initrd listing finishes. No physical disks or host system changes. Actual installation/reboot of the new branded ISO remains NOT RUN.

Completed source: branding-runtime0.1.2~dev1 (SHA2561551fc3d3ba19234a5f10a340a30dc66900a7452391cfc1cc0527ff8dee9fa39), branding-live0.1.0~dev1 (4fafa51c9396d564772df4c608db0d217295c90e49b75d42821b3c8d6ab0ea4b), desktop-defaults0.1.1~dev1 (a90f7f5b5336b3ca4408d3b426dbc800048c94321439593fcc100edd12d5e3a5). Artifacts custom/branding/build/completion-final and custom/desktop/build;18 Linux branding/alternatives tests and6 desktop checks PASS; actual final GUI still NOT RUN. All agents finished, source frozen. Central brand now covers GNOME background/defaultdarkURI, Cinnamenu schema, greeter, Plymouth, driverUI, humanOSfields, GRUB distributor and guarded vendor installer entry; compatibilityIDs preserved. No personaluserJSON rewrites.

Actual wallpaper root cause confirmed: Cinnamon picture-uri alreadyCustomOS but GNOME picture-uri remainedCaramOS. Changing only dummyLiveuser GNOME key rendered originalCustomOS SVG successfully (wallpaper-owner-gnome-settled.png). Actual Cinnamenu uses ~/.config/cinnamon/spices/Cinnamenu@json/0.json and its own schema menu-icon, independent ofglobalCinnamonicon key. OldvendorDesktop installerExec bypassed guardedbridge; Live adapter fixes it.

Builder defaultTCG/q35 had2 early IO-APIC timer panics before userspace. Logs artifacts/logs/builder-tcg-timer-panic*.log. Builder q35,hpet=off booted andSSHworked; use start-build-vm.ps1 -Accelerator tcg -DisableHpet. No noapic/no_timer_check kernel bypass or ISO change. This is a recorded virtualhardwareprofile, not provenrootcause/stability. Native /home/builder/src/CustomOS fastforwarded toce0faf0; prior reviewedrepackimport preserved inGitstash. Latesthost source runtime0.1.2/helper changes need bundle/fastforward before newbuild.

Stage /home/builder/src/CustomOS/build/customos is modified, baseline /home/builder/src/CaramOS remains unchanged. Offline3packagebrandinginstall succeeded. Bootdisplayadapter changed6files withkernelcommands preserved, backup build/customos/branding-boot-backup. Initial runtime0.1.0 initrd gate correctly FAILED: Ubuntu hookselects update-alternatives default.plymouth Value, not daemonTheme. Runtime0.1.1 addedreversiblealternatives and actualgate thenpassed (manifest2076, hash4ac03c70668fc0cde45c575ceb34d07f33e70132460c421623b6d5c758b89319; removal0aa6db2b8b47d9c64f752397f7684d0079ac5e2dc632154760f0b311851a161b). Runtime0.1.2 removesforcedDaemonTheme soforeignselectioncoherent; pin hasno plymouthd.defaults, testedfallbackdefault.plymouth. Do not ship old0.1.0/0.1.1.

Current final transaction /home/builder/branding-finalize-012.log: runtime0.1.2 DPKG/configuration and initramfs generation finished; lsinitramfs verification was still running atquotaobservation. Parent /home/builder/guest-branding-finalize.sh then validates customosTheme+PNG, regeneratesmanifest and cleansownedtempDEBs. Check actual log for BRANDING_STAGE_COMPLETE before repack; do not rerun blindly. Native helper copy includes mtime guard to avoid duplicateinitramfsgeneration. Allpackage/installverification occurs only in copiedrootfs. Initial build/customos/INTEGRATED marker alone does NOT prove finalbrandingtransactioncompleted.

Next afteractualquota permits: verify shutdown/currentlog/status, sync full latestGitbundle to nativecheckout withoutlosingbuildstage, confirm finalinitrdcustomtheme, run guest-custom-repack.sh CustomOS-0.1-dev2-cinnamon-amd64.iso (preservesoldISO), independentlyhash/verifyactualISOmetadata. Existing hostISO00618167...4351306a remainsdev1, NOT latestbranding. Rootplanned next target customos-dev-install.qcow2 stillblank64GiB (lsblk no partitions), mustreverify beforeformat. start-customos-dev-qa.ps1 supports -IsoName,-Boot live/installed,-DebugConsole BIOSonly,-SerialSocket58225,-Paused; QMP58243. prepare-customos-boot.py extractsinputsfromverifiedISO; directkerneldiagnostics are not firmwareboot evidence. FinalnewISO mustnormalboot+install+reboot. qa-credential.py --port58243 uses58225 serial; password onlyDPAPIpersisted. qa-autoinstall.py is NEW/UNEXECUTED QA-only helper: verifiescasperoverlay/rofs, one64GiB unpartitionedvda,QEMU; usesSHA512passwordhash and no-debug original Ubiquity--automatic (actualoptions/usersetuphashsupportread). Review/test beforeusing; interactiveguardedlaunch testedseparately, do not conflate paths. vm-console upload nowgzipspublicpayloads>2400bytes withinwirelimit; actualgziproundtriptest stillpending.

Guardedpreflight ondev1 gotpopulatedlanguagepage andQuitconfirmation afterslowofflineOEMaptprobe; no guardcodebugconfirmed. No newdiskpartitioning started. Existinguser/systembenchmarks andArtCraft/Timeshift/releasegates remain aspreviouslyrecorded, not completedbythisbrandingwork.

## dev2 build and installation test resumed — 2026-12-11

Final branding-stage marker verified and native checkout synced to6f1a1a1. Repack completed; dev2 ISO copied to host and SHA256 independently matched ca5e4f8c4dac1c4d33420228514bccd646bdab33feb815497438d399a48b8806 (3,977,867,264bytes). Actual ISO metadata verification PASS,2076packages; artifacts/customos/dev2-evidence stores build log and exact manifests. Normal UEFI Live Cinnamon reached in offline2CPU/4GiB VM. Installation test now running on named blank64GiB customos-dev-install.qcow2 via guarded QA target assertions and original Ubiquity backend; codec page required manual continuation. Completion/reboot remain pending. Full details: docs/compatibility/customos-dev2-vm-validation.md. Live wallpaper/Start visual acceptance FAILED; actual first-login caramos-theme-apply writes old wallpaper over package defaults. Do not claim branding-complete or release acceptance. QMP key helper now waits for key release between CLI calls; compressed diagnostic-script upload hash roundtrip verified.

Correction during dev2 installation: Cinnamenu instance0 JSON has menu-icon value/default /usr/share/customos/branding/runtime/logo.png and menu-icon-custom=true, matching displayed CustomOS artwork. Earlier Start-icon failure suspicion was incorrect. Wallpaper failure is confirmed. Runtime0.1.3 source now removes only the checked first-login wallpaper-write block and preserves theme setup/one-shot marker; package uses existing reversible diversion. New Linux tests pending dependency restoration: python3-pil absent, builder unattended-upgrades holds DPKG lock; do not interrupt it or erase locks. dev2 installation continues unchanged on EFI512MiB + EXT4 root63.5GiB, system copy in progress.

Runtime0.1.3 first-login wallpaper fix now Linux18 tests PASS and actual Live separate-profile GSettings/default+personal preservation PASS. DEB/hash/log under custom/branding/build/runtime-013; no integration into dev2 ISO or target. Installer still copying (8.8GiB used, available guest RAM2431MiB, swap0 at latest sample). No OOM/package failure observed. Builder unattended-upgrades still owns DPKG lock; do not interrupt. Detailed validation in custom/branding/RUNTIME-VALIDATION.md.

First-login runtime integrated into disposable build stage: FIRSTLOGIN_STAGE_COMPLETE, DPKG audit empty, final initrd contains CustomOS theme+PNG, mounts cleaned. Manifest2076packages SHA256cffc3a5251a80c60df662d40d61f0790e402d9f22d3a983cb815643515c63c85; removal policy unchanged0aa6db2...161b. Initial DPKG initramfs trigger ran before /proc mount and warned; helper then regenerated with dev/proc/sys mounts and verified final content successfully. Helper source now moves mounts before DPKG to prevent that transient warning path on future uses. ISO dev3 repack next; dev2 Ubiquity passed copy and is configuring /target, installation/reboot not yet accepted.

Dev3 ISO build/hash/metadata PASS, artifact artifacts/customos/CustomOS-0.1-dev3-cinnamon-amd64.iso, SHA256eaf4abe53245500e96bcf11625bf6a63d1bdb2352e5974fcaae42750cc00d34a,3,977,867,264bytes. Source40c924f, runtime0.1.3. Evidence docs/compatibility/customos-dev3-build.md and artifacts/customos/dev3-evidence/. Dev3 boot/install/reboot NOT RUN. Dev2 target GRUB config exists; Ubiquity now purging Live packages, still not completed. Inherited50caramos_root_label hook sets filesystem/partition labelCaramOS; record as branding known issue, retain compatibilityIDs.

### dev2 installation/reboot milestone — PASS within VM smoke scope

Ubiquity completed offline install and exited; target DPKG audit clean, EFI loader present. Graceful Live shutdown unmounted /target after deactivating its swap. QEMU23008 exited; restarted installed disk with NO ISO as UEFI VM6088. Root /dev/vda2 EXT4, boot UUID44b01b24-ee35-4141-bb7b-53281cc605d0/noCasper, filesystem boot check clean, serial+GUI credentials succeeded. Greeter/Cinnamon/taskbar/Start/Nemo and SuperE observed; GTK Lotus Telex sample Tiếng Việt PASS. Zero failed units at samples. Casper MD5 policy correctly skips installed mode; distribution OTA entrypoints78 and three guarded units inactive/ConditionResult=no. Scope limits: transient QA console args propagated into installed GRUB; desktop startup slow under TCG, no performance/stability claim. Wallpaper still becomesupstream after first-login, GRUB title/TTY/root label also upstream; runtime0.1.3 in dev3 only. No physical test, no v0.1 acceptance. Full evidence docs/compatibility/customos-dev2-vm-validation.md.

Agent branding_completion reactivated with exclusive custom/branding/build_runtime.py, custom/branding/tests/*, custom/branding/BOOT-INSTALLER-VALIDATION.md and isolated build outputs; root owns VM/tools/shared records/integration. Goal minimal source-audited display boot/installer branding preserving compatibility IDs/EFI path and personal labels. No agent allowed stage/VM mutations or Git commits. Root next: shut installed QA cleanly, save serial and boot dev3 Live to validate wallpaper fix; review agent before integrating next artifact.

### dev3 normal Live and wallpaper milestone

Fresh-disk/NVRAM UEFI DVD boot of exactdev3 PASS smoke. Actual /cow overlay and boot=casper defaultcmdline (no QA kernel argument edits). First-login marker present, both backgroundURIsCustomOS, GUI customwallpaper visible, zero failedunits. vda64GiB stillblank; noinstallerstarted. Existingdev2disk preserved. Initialreuseofdev2NVRAMselectedHDentry; not countedLive andcleanlyshut down, sourceGRUBhash/titlecontextcaptured. Launcher nowseparatesnamed virtualdisks/NVRAM, rejectsreparsepoints andrequires20GiBhostfreebeforecreation; syntax+actualfreshlaunchverified. Latestquota5h12%/week55%remaining, accountsharedrecentlyjumped25points; no newlonginstall. RootclosingLiveandagentcurrentbatch forcheckpoint. Newbrandingruntime0.1.4/live0.1.1 work, ifsaved, isnotintegratedandmustbe reviewedbeforestageupdate/repack. Nativebuildstage remainsvalidated0.1.3/dev3; baselineunchanged.

## Safe checkpoint — 2026-12-11 closing state

Agent branding_completion finished/frozen; no agent guest jobs remain. New runtime0.1.4/live0.1.1 source and24 Linux tests PASS, host DEBhashes independently match report custom/branding/BOOT-INSTALLER-VALIDATION.md. Root reviewed bounded diff/tests; no physical-disk test or new package stage integration. New sources addcheckedMintdisplaymetadata/TTY/ownGRUBtheme and separatelyownedhook49beforeupstream50, preserving personal labels andcompatibilityIDs/EFIpath. Generated GRUB titleeffect remains unresolved/NOTRUN; no core patch on inference. No dev4 ISO exists.

Both QA and builder requested clean poweroff; all project QEMU processes absent at closing verification. Dev3 Live media prompt observed+acknowledged. Logs/config copied artifacts/qa/dev3-live-serial.log and dev3-live-config.json. dev2 installed evidence dev2-installed-serial.log/config, dev2-grub-audit-second-boot-serial.log. No running installer/repack/package/test job remains. Last recordedquota beforeclosing was5h8%/weekly55%; sharedusage hadrapiddecline, so checkpoint/shutdown completed without starting another longinstall. Observe actualquota onresume, neverinferremaining fromthisnote.

Resume: gitstatus andcurrentquota first. ValidatedlatestISO dev3/eaf4abe5...cc00d34a; nativecheckout40c924f, nativebuildstage runtime0.1.3/dev3 preserved; baselineunchanged. Hostsource nowincludes new0.1.4/live0.1.1 awaitingrootintegration, so syncnewGitbundle carefullybeforebuild. Do NOT blindlyrerun guest-firstlogin-stage.sh: it expects0.1.2->0.1.3 andalreadycompleted. Review newpackages/hashreport andprepareanewguardedtransaction withmountsbeforeDPKGtriggers, initrd gate andmanifestregeneration; preserveoldISOs. Need actualGRUBtrace`sudo sh -x /usr/sbin/grub-mkconfig -o /tmp/qa-grub.cfg` ininstalledQA (not /boot/grub/grub.cfg, no bootloaderwrite) toresolve titleconsumer. ThenfinalbrandedISO normalboot, fullinstall/reboot onnewexplicitnamedvirtualdisk. Existingdev2install diskmustnotbeoverwritten. Launcher -DiskName customos-dev4-install.qcow2 givesseparate64GiBdisk/NVRAM whenfinaldev4ISOexists. AllArtCraft/signedcatalog/Timeshift/fullinput/performance/releasegates remainopen asrecorded. Nevercall this v0.1complete.

Final quota API observation:5h4% remaining, weekly54%; stop threshold triggered. Final elevated process inventory confirmed PROJECT_QEMU_ABSENT after the builder's delayed graceful shutdown. All agent/build/install/test jobs finished/stopped, Git checkpoint saved, no newwork. Resume only after livequota permits. Milestone/source checkpoint b90c364 precedes this final closing record.

## Resume from9cd1e84 — GRUB/installer integration

Actual quota permitted work (initial5h99%/weekly54% remaining). Builder recovered on recordedTCG,hpet=off profile; dev2installedQA coldbooted. Actual temporary`sh -x grub-mkconfig -o /tmp/customos-qa/grub-proposed.cfg` completed and generated menuentryCustomOSGNU/Linux, with traceCaramOS->CustomOS distributor overrides. No /boot/grub config/bootloader write. Existing installedCaramOS title therefore remains installer-generation history, not evidence thatcurrentdropin fails; preserveoriginalartifact untilfreshinstallprovesnewtitle. Trace serial artifacts/qa/dev2-grub-trace-serial.log. dev2 shut down cleanly.

Nativecheckout synced toe4c9b6d. Runtime0.1.4 andLive0.1.1 integrated onlycopiedbuild/customos/squashfs via newguardedhelper, exactDEBhashverified, mountsbeforeDPKGtriggers. BOOT_BRANDING_STAGE_COMPLETE; auditclean, issueCustomOS, MintDESCRIPTION/GRUB_TITLECustomOS whileRELEASE1.5.4.5/CODENAMEzena unchanged. Initrdtheme+PNGgatePASS, hook49executable, manifest2076SHA256639828ac0803f47cf8bb20424e39d31e7788a1e36f55eb1b0d6577598f2c2294; removalunchanged0aa6db2...161b, mountscleaned. Repackdev4running /home/builder/custom-repack-dev4.log. No dev4install/reboot yet. QAautoinstallhelper nowrecordsrealbackendexitcode withunprivilegedwaiter; actualnewrunner executionpending, sourcePythonASTsyntaxPASS.

Dev4 host artifact51a4fe353c5066e292c0a106d998bb0dd5fc1a79ca43770f8b2ff996c5af1a71/3,977,867,264bytes independentlyverified; exactmetadataPASS. Fresh64GiBdev4disk/NVRAM normalUEFI DVDbootPASSsmoke; Livechecksumservice actuallyranandpassed (ConditionResultyes,Resultsuccess,ExecMainStatus0), TTY/banner+wallpaperCustomOS. Builder8376 shutdownclean afterbuild, onlyQA11112running. NormalGIOLaunchofadaptedubiquity.desktopinprogressprepartition; noinstallationstarted. Detailedledger docs/compatibility/customos-dev4-vm-validation.md. Preservedev2install disk and previousISOs.

Dev4normalGUIlauncher->populatedVietnamese page->Quitconfirmation PASS prepartition; cleanexitverifiedbeforefullrun. Fullmixedauto/manualbackendrunstartedwithcredentialhashandactualexitcodewaiter, publicscripttransferhash23408c...9356matched. ManualVietnamese anduncheckedcodecconfirmationrequired; no unattendedclaim. UbiquitycreatedEFI512MiB+EXT4root63.5GiB UUID84aaf76d-018d-4951-9d33-8ef905a4a612 onnameddev4disk, nowcopying. CustomOSslideshowactualGUIverified. No installedbootclaimyet.

Dev4fullinstall exit0 + firstUEFIinstalledboot + normalreboot togreeterPASS. GRUBactualGUIlogo/theme/titleCustomOS0.1PreviewCinnamon observedwith temporaryrecordfailmenu flag; flagcleared automatically, defaultrebootalsoobserved. Read-onlycheckerfoundGPTlabelFAILED(CaramOS), allother18-fieldchecks exceptGPTpassed. RootfilesystemCustomOS. Actualinstallerlogoriginal50overwrites49GPTname due stalekernelcache. SourceLive0.1.2fix preparedusingcheckeddiversiononeactive50; preserveblank/personalnames, cleanupcopiedunownedbackup beforepurge. Newtests/build/ISOretestpending. QA7300 requestedcleanACPIshutdown, builder15220restarted; nativecheckoutstille4c9b6d/stage0.1.4+Live0.1.1, hostsourcecontainsunbuiltfix. EFIactualnewpathcustomos contradictspriorunchangedpathassumption; recordnewfreshinstallevidence, nooldEFImigrationclaim. Detailsdev4validationdoc.

Live0.1.2fix25Linux testsPASS15.878s; DEBSHA25613d3a2f0cf0b9cb41b89ff7751ce740136e0b70f3343dda3fa99a91a20496087 hostmatched. Nativecheckpoint981428e, guardedstageupgrade+dev5repackrunninglogs /home/builder/label-fix-stage.log,/home/builder/custom-repack-dev5.log; preserveoldISOs/targetdisks. No dev5VMclaims. QAhelperfuturelocalechangedtoactualacceptedvi_VN (dev4manualconfirmationdocumented). OriginalGPTfailuredev4retained. Sourcefixsinglediverted50only, personal-labelguardunchanged andtargetbackupcleanupactuallyDPKGtested.

## Closing checkpoint after dev4 regression/fix and dev5 Live

Dev4 fullinstall exit0, installedUEFIboot/graphical+TTYlogin/Cinnamon and defaultrebootPASSwithinVMscope. ActualGRUBtheme/logo/menuCustomOS0.1PreviewCinnamon; normalkernelrootUUID ro quietsplash withoutconsole/timerbypasses. Temporaryrecordfail=1 onlyforGRUBscreenshot andautomaticallyclearedbeforedefaultreboot; grubenvlistempty. Firstbootchecker17/18passed, GPTpartitionnameFAILEDCaramOS whileFSlabelCustomOS. Actuallogproves49then50overwritebecausekernelcacheold; dev4unchangedfailretained. EFIactualfreshpathEFI/customos andentryCustomOS, sooldclaimpathretainedwasincorrect; noexistingdev2EFImigrationexecuted.

Fixed Live0.1.2 usingoneSHA-checkeddiverted50; preserved .customos-upstream skippedbyactualUbiquityno-dotrule. Actual25Linux testsPASS15.878s, artifact/log custom/branding/build/label-cache-fix/. DEB13d3a2f0cf0b9cb41b89ff7751ce740136e0b70f3343dda3fa99a91a20496087. Nativecheckout/stage981428e, stageLive0.1.2/runtime0.1.4, LABEL_FIX_STAGE_COMPLETE andDPKGauditclean. Dev5ISOhosthasha0564681996ba650efdcd05137b220dfac84b1e62fcced15ea05563e486185bb/3,977,867,264bytes, metadata2076exactPASS. Fullrecords docs/compatibility/customos-dev5-vm-validation.md.

Dev5normalUEFIDVD LiveGUI/banner/wallpaper/checksumPASSsmoke. New64GiBdev5disk remainsBLANK. Quota5h9%/week40%atpreinstallprompt, so CtrlCabortedreadbeforecredentialorPythonhelper; QA_PASSWORDunset, noinstallerprocesses andnopartitionsverified. Fullinstall/reboot/GPTfix-runtimeNOTRUN. Builderalreadycleanshut, QAshutdownrequested; verifyfinalabsencebelow. No build/test/agentjobongoing. Do NOT mark v0.1complete.

Resume exactlatestartifactdev5on namedcustomos-dev5-install.qcow2; quota+gitstatus first; freshLiveboot+verifyroot/blank64Gdisk+checksum, uploadcurrentqa-autoinstall.py (hash8256e45e290597e597a536a1439903bf62761868fecb10c819a934e1eb11859d), runcredentialpromptthenoriginalbackend; watchforcode0. NormalGUIlauncherpreflightalreadytesteddev4sameadapter, onlylabelhookchanged. Needactualcoldbootandallread-onlyqa-installed-branding.py checks inclGPTnameCustomOS, Livepackage/remnantbackupcleanup, GRUBtheme/titleandGUI; reportQAinstrumentationifgettyenabled. No newrepackneededbeforethis test. Nativebuilderstage/oldISOs preserved; don'trerunversion-guardedstagehelpers blindly. Existing dev4/2disks contain evidence, neveroverwrite them. Newsourcecheckpoints after981428e mostlyrecords/QAhelperlocale, syncbundlebeforefuturebuild, not needed just booting existingISO. Continue update/ArtCraft/Timeshift roadmap only aftertheseexplicitgates.

Additional dev5 shutdown evidence: Casper media-removal prompt followed by sr0/loop0/SQUASHFS read errors after media ejection, screenshot dev5-remove-medium.png. Root acknowledged observed Enter prompt. Cause OPEN; do not call this ISO corruption or harmless without diagnosis. Earlier checksum service passed and GUI worked. Preserve evidence and verify repeat boot/shutdown before dev5 release acceptance.

Final safe-stop verification: elevated process inventory returned PROJECT_QEMU_ABSENT; builder and QA are off, no installer/build/test/agent work remains active. Git working tree was clean after checkpoint2a34e94. Preserve both the successful dev4 boot evidence and its GPT failure; exact dev5 installation/reboot and post-ejection read-error diagnosis remain open. Resume by reading this final state and the live quota, not earlier running-state notes.

## NOVIRA implementation resumed

Owner approved the merged order: exact dev5 install/reboot and shutdown diagnosis,
then Windows-like Cinnamon desktop plus NOVIRA branding, then remaining v0.1 gates.
Public source publication to the owner's GitHub is now explicitly authorized;
ISO/VM/keys/private evidence remain excluded. A public fork was created at
https://github.com/nguyenphong88/NOVIRA-OS; isFork=true, parent VN-Linux-Family/CaramOS.
Actions disabled by API before pushing NOVIRA source; inherited jobs additionally
guarded to the upstream repository identity. No source push yet at this observation.

Documentation reconciled with actual dev4/dev5 evidence. New requirements in
architecture/novira-requirements.md include mandatory Windows-like desktop,
offline default wallpapers, NOVIRA navy/cyan/bronze identity and staged Windows Bridge.
Audit confirms bundled local CaramOS wallpapers coexist with server daily-photo
fetching; do not claim all wallpapers are remote. Existing update isolation blocks
that fetch service/timer/CLI; installed-session acceptance remains open.

Desktop0.1.2 source removed vendor Help default, retains working control center,
sets Start favourites and local wallpaper. Seven actual Linux tests PASS2.285s,
including baseline schema/ranges and real temporary DPKG lifecycle. Later theme
wrapper work requires fresh validation. Logs local artifacts/qa/novira-desktop-tests.log.
Branding schema2 now NOVIRA with exact credit and bronze palette. Three original
local light/dark/calm wallpapers plus XML collection implemented. Drum traced from
preserved Commons NgocLu.gif with source/hash/provenance, separate rotor/halo/
wordmark/credit, geometric clockwise animation candidate and static option.
Raster concepts remain local and excluded from public source pending provenance.
New animation/theme/desktop visual acceptance is NOT RUN. No new NOVIRA ISO built.

Dev5 normal UEFI Live reboot and MD5 check passed again; sole64GiB vda was verified
unpartitioned before guarded helper. Helper hash8256e45e...1859d matched; accepted
vi_VN locale bypassed prior chooser issue. Codec page manually continued unchecked.
Actual Ubiquity is installing to EFI512MiB+EXT4 root63.5GiB; 8.6GiB copied at latest
sample, no exit-code file yet. Full installation/reboot/GPT cleanup not yet accepted.
VM QA QMP58243 and builder58241 currently running; preserve installer state.

## NOVIRA source validation milestone

Latest desktop0.1.3 (NOVIRA/NOVIRA-Dark rectangular joined taskbar and native
appearance-style entry) built as DEB after8 Linux tests PASS2.350s on actual pinned
schemas/rootfs. Branding suite49tests completed138.958s with43PASS/6NodeSKIPPED;
then all7desktop-adapter tests rerun under Linux Node: PASS11.266s, covering those
six skips. AppCenter schema2/NOVIRA policy fix0.1.2: all21Linux tests PASS7.480s.
Data branding0.1.1 DEBs built using Debian packaging; Light/Dark variant and central
boot-palette corrections made afterward require final package rebuild. Native
full-mark SVG renderer initially failed on missingGI Cairo converter; dependency
python3-gi-cairo is being installed only in isolated builder, no host install.
Plymouth candidate remains unselected and NOT VM accepted. No newNOVIRA ISO.

Public source preparation preserves GPL text/upstream README/history, adds
LICENSES.md and source-specific Commons drum attribution, disables inherited jobs
for NOVIRA identity and excludes unresolved concept materials. No root/VM keys,
credentials or ISO are to be staged. Final source commit/push is next after checks.
Dev5 installer remains copying on vda2 (~9.2GiB), no real backend exit status yet.

## Public source and package checkpoint

Public fork https://github.com/nguyenphong88/NOVIRA-OS now defaults to
codex/novira-desktop; source6216d5e pushed successfully. Actual metadata verified
public/isFork/CaramOS parent, Actions=false. Only this branch was pushed, no tags,
other local refs, unresolved raster materials or artifacts. Initial commit command
lacked local author config; committed with per-command NOVIRA Build Agent identity
without changing global host Git settings, then pushed actual checkpoint.

All six current candidate DEBs built and copied to artifacts/novira-packages;
each independently matches builderSHA256. Latestruntime0.1.6 removes inherited
first-login shell/Computer overrides; regressiontestPASS10.760s. Corrected export
variants/nativeRsvg3testsPASS28.751s. Full Linux mark PNG visually inspected.
See docs/compatibility/novira-desktop-branding-validation.md for exact test scopes.
No NOVIRA package installed into the dev5 QA target and no NOVIRA ISO build yet.
Builder clean shutdown requested after all jobs completed; process inventory then
showed only QA QEMU. All new package artifacts/logs and Plymouth candidate preserved.

Dev5 now configuring hardware after copying; live lsblk observed both filesystem
and GPT partition labels CustomOS (previous dev4GPT failure corrected in current
running installer), but backend exit0/coldboot/fullchecker remain pending. Original
sfdisk/cache failure fixture dev4 unchanged. Latest quota observation5h18%/week26%.
Resume/stop according to liveAPI, not this historical observation.

## dev5 installer exit0 and coldboot attempt

Exact dev5 originalinstaller completed exit0; directblkid+lsblk show rootLABEL and
GPTPARTLABELCustomOS. RootUUID4d7fb3b0-ad08-4136-9c04-d828a7a66fd2. Livecleanpoweroff
acknowledged CasperEnter; QEMUabsenceverified. Repeatshutdown had cdromunmountFAIL,
so media-ejection issueOPEN. Fullpostboot18checks/defaultreboot not acceptedyet.
Installed-mode QA launched PID6824, QMP58243, same dev5disk/NVRAM, noISO attached.
Builderoff. Latestquota7%5h/24%week; save/stop ifliveAPI belowownerthreshold.
All NOVIRA packages remain separate candidates, sourcepublic9b69a19.

## Safe-stop at quota boundary

Live quota observed5h5%/weekly24%; begin conservative safe-stop before falling
below owner's threshold. Exact dev5 coldboot withoutISO reached normalgreeter
(dev5-installed-boot-progress.png). QAcredential submitted viaDPAPI; desktop/TTY
not yet visiblyready (blackdisplay), so no GUIlogin/18check/defaultrebootPASS.
ACPIcleanpowerdown requested. No activeinstaller remains (realexit0alreadyrecorded).
Next: verifyVMoff, coldbootdev5samevirtualdisk, finishGUI+18read-onlychecks and
normalreboot; diagnoseLivecdromunmount/ejection. Then clonepreserveddev5fixture
before installing six NOVIRA DEB candidates foractualWindows-like/PlymouthVMQA.
Latestsourcepublic9b69a19; pendingthisstatuscheckpointwillbe pushedonlytosamebranch.

Final safe-stop verified: PROJECT_QEMU_ABSENT after ACPIpowerdown; builder andQA off,
no installer/build/test job or activechildagent remains. Latestlivequota5h4%/week24%
requiresstop. Disk/NVRAMpersisted aftercleanpoweroff; noRAMsnapshotneeded because
installerfinishedexit0 and guest shut down cleanly. Source/statuscheckpointonly
remains tocommit/push; no further development or testing inthiswindow.

## Branding visual rejection and revision2 review hold

Owner rejected previous drum complexity, tall/wrong lettering, palette and absent
motion demonstration. Earlier source/DEB tests do not establish visual acceptance.
Do not integrate that artwork. Work switched to a separate review proposal under
custom/branding/previews; shipping brand/generators/packages/VM/ISO unchanged.
Revision2 staticSVG/PNG plus actual120frame25fps4.8s GIF/APNG and linearanimatedSVG
exported locally artifacts/qa/novira-v2. Canonical geometric rotor only rotates;
text/credit/halo/background stationary. Unidentifiedconceptfont not claimedfound:
wordmark is original wide vectorlettering. Pixel/frame/XML preview checks passed.
Next step is owner visual feedback, not distribution/ISO integration.

## Owner refinement: NOVIRA revision3

Owner accepted revision2 rotatingdrum/details. Requestedtwo bluecounter-clockwise
rims, travelinglettercolor, softblueAglint andAcrossbar. Latestinstructionoverrides
stationary-halo wording; NV-B02 updated andNV-B05 added. New separate revision3
preview reuses identicalcanonicalv2rotor (hashrecorded); first5lettersunchanged,
Aonlygainscrossbar. Preview120frames/25fps/4.8s, geometriccounterrotations,
fixedletterpositions/credit/background. StaticSVG/PNG, animatedSVG/GIF/APNG exported
locally artifacts/qa/novira-v3. All4previewtestsPASS1.008s, includingactualRGBloopwrap
anddecodedframes/creditinvariance. FirstRGBA-difference test hidRGBchanges through
zeroalpha; correctedtestexplicitlycomparesRGB, thenpassed (productionunchanged).
Ownerreview ofeffects pending; noVM/ISO/package changes andnoPlymouthclaim.

## Owner refinement: NOVIRA revision4

Requested slower logo/rims, interruptedAbar, synchronizedAcolor insteadofpermanent
blue, removalofartificiallightpoint, concept-likesilkbackgroundwithmovingcolors.
Inspected enlargedactual03wordmarkAdetail: middlepiece detachedfrombothlegs,
not twoattachedsegments. Implementedthatgeometrywithvisiblegaps. Allletters now
sharesilvermaterialandsamecyansweep; noAstar/pointglint. Acceptedv2drumpixelsunchanged.
Speedproposal7.2s/180frames/25fps (50deg/s vs75), rotationsretaindirections. Original
cubicribbonsformnavy/cobalt/cyanbackground; geometryfixed,colorflowsonly. Review
outputs artifacts/qa/novira-v4 (GIF/APNG/SVG/staticPNGs) visuallyinspected. All6tests
PASS0.730s inclAcolor/gaps, exactmaster, movement/directions, pixelwrapanddecodedtiming.
Shippinggenerators/packages/VM/ISOunchanged; nextactionownerreviewofrevision4.

## Annotated visual cleanup — two rear ribbon tips

Owner says revision4compositionisokayexcepttwo red-marked disconnectedshapes.
Inspectedactualattachment: upperright/lowerleft tips belongtorear diagonal silk
sheet. Removedonlythatcurvefromsilk_strips; retainedbothlowercurvesandallother
geometry/effects/timing. Newreviewexport artifacts/qa/novira-v4-clean preservesold
preview. Actualpixelcomparison: text/credit/lowersilk andprotecteddrumregion
identicalatphase0; bothmarkedexteriorpatchesplainnavy; rotorhash/timingmetadata
unchanged; decoded180frames40ms. Shippingpackages/VM/ISOunchanged. Awaitfinalvisual
reviewofcleanup; restofrevision4consideredacceptedbyowner'slatestfeedback.

## 2026-12-12 approved identity production integration — safe checkpoint

Owner accepted cleanedrevision4(b129e0d) and authorizedprojectintegration/earlylocal
trialISO. Newapproved_mark.py is productioncanonical, no previewimports. Central
palette matchesapprovednavy/cyan/gold/silver. ExactRGBproduction scene matches
approvedpreview phases0/60/150/180. generate/export/runtimeassets nowuseapproved
module; allhistoricalengraving sourcesretained butnotactiveidentity.

Plymouth sourceupdated for7.2s/25Hz/180callbackCWdrum+2CCWrims, sharedwordcolor,
detachedAmiddle,nopointglint andlower-silkcolorflow. All365mainPNGs preloadbefore
refresh (Caspercan ejectmediaatshutdown). Separateactualtwo-stepstaticfallback.
Estimatedrawraster82,457,568bytes~78.6MiB, NOTmeasuredVMRAM. Agenthost5legacy+3new
PlymouthchecksPASS; realparser/LinuxSVG/VM/timingNOTRUN. Newdata-onlybuilder
build_plymouth.py isolatesheavyassetexportfromactivationruntime. Runtime0.1.7
stablecustomos.plymouthalias=>../novira/novira.plymouth, existingalternativeIDkept.
Requiresnewthemepackage0.1.0, data0.1.2, desktop0.1.4. TheseversionsNOTBUILTyet.
NativefullruntimeDPKGlifecyclefixturemustseed/installnewthemeassetdependency;
doNOTforcepassdanglingalternatives. Actualinitrdmustcontainbothaliasandnoviradir,
all365mainPNGs; safe2stepthemeexistsseparately.

Hostroot5approvedmarktestsPASS3.875s; export2PASS1nativeRsvgSKIP3.454s. Monochrome
resamplinghueissuefoundandfixedbysolidinkwithpreservedalpha. Agent5generator+
8PlymouthchecksreportedPASS; noVM/Plymouthacceptanceclaimed. ISOnameguardsallow
NOVIRAandhistoricalCustomOS; nonewISOhasbeenbuilt. Nativecheckoutstill981428e;
latesthostsourceNOTsyncedtonativeyet. Sourcebundle/ffmustpreservedirtystate(stage
ignored; nativegitstatuswasclean). Reuseexistingbaseline/copy, notfreshbaselinebuild.

Environmentblocker: builderTCGq35hpetoff4CPU twicepanickedIO-APICtimerat1.1s before
rootmount; logs artifacts/logs/builder-20261212-early-timer-panic*.log. Sameguest2CPU
profilebooted/SSHworked; rootcausenotproven, no kernelargsbypassorhostchanges.
Dev5newnormalcoldboot stalledoldGRUBframe; HMPshowsCPUinkernel, rootcauseunproven.
Priorinstallerexit0/greeterremainvalidhistory, newGUI/18check/rebootNOTaccepted.

QMPsavevmFAILED: writablepflash1rawdoesnotsupportsnapshots. Helpernowerrorsinstead
ofsilentcheckpointsuccess, leavingpaused. FilemigrationFAILED(nonblockingFDWindows).
LoopbackTCPmigrationreportedcompleted, butreceiverdidnotconfirmEOFcompletion; do
NOTtreatdev5-earlyboot-diagnostic-tcp.vmstateasverifiedrestore. Retrywhilepostmigrate
wasrejected; recordunverifiedstate, notPASS. Originaldev5disk+NVRAMpreserved; diagnostic
NVRAMcopydev5-diagnostic-vars.fd. Createddev6qcow2overlaybackingdev5plusseparatevars;
HPET-offbootalsostalled. Noinstallerwasrunning. Stopped/quitonlydiagnosticboot
onoverlay; originaldev5VDremainsunchanged/read-onlybacking. Buildercleanpoweroff.
FinalelevatedinventoryshowednoQEMU. Allagentscompleted; noactivebuild/installerjob.

Casper1.498sourceauditcomplete: serviceafterumount; ejectBEFOREEnter; hook25 masks
cdrom.mount; doNOTreorderunitblindly. Exactdev5initrdhookpresence andLiveunitmask
stillNOTRUN. See docs/compatibility/dev5-live-shutdown-investigation.md.

Next: nativebundleFFlatestcheckpoint; runcompleteLinuxsuite/updatefixtures; build
sevenDEBs inclthemedata. DiagnoseVMbootviaserialGRUBdiagnosticconsoleonDEV6overlay
withactualkernellogs beforecallingnormalbootPASS. Preserveoriginaldev5VD. Once
baseline18checks/rebootpass, validateNOVIRApackagesonnewclone, parser/prompts/
LightDark/fonts/animationresourceimpact; thenstage+repackNOVIRApreviewandfullVM
install/reboot. DoNOTpublishISOorofferhardwareinstallationasvalidatedbeforegates.
Quotaobserved5h5%/week9%: endaftercheckpoint/safestop; liveAPIremainsauthoritative.

## 2026-12-12 — Compact boot and dev5 recovery

- Source a4bebbd. The owner requested smaller lettering and drum for both aspect ratios. CaramOS animation frame 240 square, first alpha extent 156x194. NOVIRA now uses 7/16 of the short edge capped at 384, down from 576. Stage sizes are 336 at 1024x768, 315 at 1280x720 and 384 at 1920x1080. Fallback 336. Decoded source estimate 36,721,216 bytes. Host eight Plymouth tests passed. Native Rsvg static output copied to artifacts/qa/novira-static-a4.png. The SVG layouts are previews. Native animation playback remains unverified.
- Reproduced builder IO-APIC panic even with 2 vCPUs and HPET off. Both project VMs booted with -VirtualClock (q35, default HPET, 2 CPUs, TCG single thread with icount auto, no guest command line workarounds). Do not use this clock for wall time benchmarks. Builder Git fast-forwarded 981428e to a4bebbd. Run from checkout with bash tools/customos/guest-preview-packages.sh /home/builder/FRESH. Current output ~/preview-a4, log ~/small-a4.log. Native branding 60 tests OK including actual temporary dpkg lifecycle. Theme DEB SHA256 7e37b22cbe2eecd1a71f16431e142322b0ef01bb8a392be748b7231d613bd0a3.
- No-ISO UEFI installed dev5 on dev6 overlay, unchanged dev5 backing. QA login, Cinnamon/Muffin and panel visible (artifacts/qa/dev6-session.png). Read-only checker 18/18, RC=0, artifacts/qa/dev6-dev5-checks.json including GPT and EXT4 labels. Enabled runtime serial getty via tty2 only after normal boot. Requested systemctl reboot. Offline fwupd-refresh failure visible on console.
- Lotus service failed 36 restarts with uinput permission denied. Later getfacl showed vendor proxy rw and manual service start worked. Candidate drop-in accepted in /run only on dev6, systemd 255 reported 3s, 5 steps, max 1min, unchanged uinput_proxy. Does not persist on this fixture. Full fresh boot and Vietnamese typing still unverified. Include overlay explicitly when updating the copied stage.
- ISO dev5 initrd sha256 c65aa7422f86353d582e956f69f31c45edded339a77310bfd26a16f5162a53fb. tools/customos/audit-live-initrd.py verified both 25disable_cdrom.mount and 99casperboot byte-identical to audited Casper and present in ORDER. Does not prove runtime mount mask or ejection safety. Host boot adapter tested against actual dev5 ISO files (7 GRUB, 3 BIOS, 4 theme substitutions, preserved boot commands). Stage not yet modified.

## 2026-12-12 — Silk tips and native VM evidence

Dev5 passed the normal UEFI reboot to LightDM on the dev6 overlay without installation media. See artifacts/qa/dev6-reboot8.png. Full baseline QA on original hardware has not been performed. Seven preview-a4 DEBs matched guest and host hashes, log artifacts/packages/preview-a4/small-a4.log (60 branding, 8 desktop, 21 App Center passed). The review-only customos-packages-a4.iso contains the old square-edge splash. Do not use it for the final boot trial.

Owner requested natural ends on the two lower silk ribbons. Commit d377ff1 closes and fades both ends inside the centered sprite only. Production frame colors/rotation, logo and text unchanged. Static fallback uses same curve. Full-screen GRUB remains full bleed. Replacement DEB customos-branding-plymouth 0.1.0~dev2 verified SHA256 48abb1a40772c1192c9e9ab2e89b214f88ba6224fe8e6c35c0fd3bcc1d76eb0c. Nine host Plymouth tests passed and all four approved Plymouth tests passed inside Linux after this change.

Diskless Plymouth smoke executed with dev5 kernel and initrd plus baseline script.so, native built assets, temporary /probe init, bochs DRM, 2 vCPU TCG virtual clock, 4 GiB, no network. Real screenshots artifacts/qa/novira-silk2-1024x768.png and novira-silk2-1920x1080.png. SHOW_RC=0 on both. Sampled plymouthd VmRSS 37680 and 50208 KiB respectively. Missing XKB data and no debug file in this minimal environment. Keyboard prompts, shutdown and wall-clock FPS not validated. This smoke bypasses normal ISO boot and uses a copy of the descriptor in place of the alternative symlink.

Pre-stage builder checkpoint quota-1797055373 (savevm returned no error, restore not attempted). First stage bfb4003 uses ~/preview-a4 and ~/a4-stage.log. The stage marker was deliberately renamed INTEGRATED.before-silk to prevent repacking with dev1 while dev2 was being built. After stage completes and mounts are released, run guest-novira-silk.sh with verified ~/silk-dev2/theme DEB to restore the marker only after verification. Do not rerun the dev5 upgrade on a modified stage.

## 2026-12-12 — NOVIRA Preview 1 local ISO
Built from 4cf3bb8. See docs/compatibility/novira-preview1.md. Both stage scripts finished, mounts released, marker restored. Builder powered off cleanly. Local ISO and SHA256SUMS in artifacts/customos, transfer and metadata verified. Build logs and boot records under artifacts/customos/novira-preview1-meta. QEMU dev7 blank 64 GiB UEFI boot with -SerialSocket -VirtualClock. Live smoke and Casper checksum pass. Actual screenshots in artifacts/qa/novira-preview1-menu2.png, novira-preview1-boot-10.png and novira-p1-installer.png (desktop before window appeared). Runtime serial getty enabled from tty2 after default boot. cdrom.mount masked yet active. Lotus server active without retries. Session Fcitx5 vanished with IBus present and fcitx5-remote failed. Manual fcitx5 -d --replace followed by fcitx5-remote -n yielded lotus. Do not count as automatic Vietnamese input. Full install NOT RUN.

### Preview 1 handoff (superseded, dev7 is now partitioned)
Builder cleanly off. UEFI QA dev7 paused in memory only (QMP 58243, serial 58225, no saved RAM snapshot). Normal gtk-launch ubiquity returned 0. Process 2885 was still probing ubuntu-drivers and debconf after nine virtual minutes, no visible welcome window yet. Blank 64 GiB vda verified. No partitioning, auto-install or credentials submitted on dev7. Next check python tools/customos/qmp.py --port 58243 status then resume if paused. Check serial wmctrl -l, lsblk and screenshot before any action. If host restarted, verify blank project disk and use tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview1-cinnamon-amd64.iso -DiskName customos-dev7-install.qcow2 -SerialSocket -VirtualClock. Finish welcome inspection and exit interactive installer before any guarded qa-autoinstall run. After installation boot without media and run qa-installed-branding.py --novira. Recheck Fcitx5 auto-start against IBus and clean stale desktop shortcut. App window title was Kho ứng dụng NOVIRA. See docs/compatibility/novira-preview1.md.

### Preview 1 dev7 install in progress
Resumed QMP, saw Vietnamese welcome, closed interactive session (translation/closed file error on cancellation, inspect separately). Confirmed blank vda before guarded qa-autoinstall.py. Automatic GTK PID 9721, Vietnamese, offline, no additional codecs. Now partitioned vda1 512 MiB vfat EFI and vda2 63.5 GiB ext4 mounted on /target. NOVIRA slideshow observed in artifacts/qa/p1-install-copy.png. Never restart installer on this disk. Check python tools/customos/qmp.py --port 58243 status and serial 58225 for /tmp/customos-qa/installer-exit-code and wmctrl -l. Wait for completion before shutdown and installed boot.
7901652 for NEXT image only. Tested grub.cfg from actual Preview 1 via pycdlib with apply_boot.plan and command guard. Three test_sync_skel tests passed on dev7 under /tmp using a copy of /etc/skel launcher. Host Windows passed two, skipped POSIX symlink. No changes to /target by tests.

### Preview 1 copy checkpoint
At guest 16:13 install.py active, /target on vda2 at 9251100 KiB used. Last debconf progress SET 68. No completion code yet. Serial 58225, QMP 58243. Do not relaunch the installer. Quota tool transport stopped responding after last 64/94 remaining reading. New USB shutdown report in docs/compatibility/novira-preview1.md. Plymouth message pause tested with translated behavior harness plus generation tests (4 + 5), pending native QA. Artwork concepts only in ignored artifacts/novira-landscapes/v2.html, outside ISO.

### OWNER PAUSE 2026-12-12 — wait for explicit continuation
All monitoring stopped. Only QEMU PID 18104 dev7 verified by QMP disk customos-dev7-install.qcow2, paused in memory at port 58243 (status paused, running false twice). Not a saved RAM snapshot. Do not close QEMU or reboot Windows. Last observed installer SET 73 and 9.5 GiB on /target, no completion confirmed. After owner resumes, check quota and python tools/customos/qmp.py --port 58243 status then python tools/customos/qmp.py --port 58243 resume only if this dev7 remains paused. Inspect serial 58225 and installer-exit-code, never relaunch on partitioned disk. GitHub source through f25f195. Local gallery artifacts/novira-landscapes/v2.html and artifacts/NOVIRA-Viet-Nam-concept-02.zip. Quota transport unavailable at pause.

### Owner resumed · Preview 2 preparation
Dev7 resumed, observed installer progress SET 77. Never relaunch. Builder PID 8596 started via TCG VirtualClock 2 CPUs on QMP 58241. Preview 1 metadata and SHA verified again. See TASKS.md and docs/compatibility/novira-v01-matrix.md. UI/catalog changes, Nemo and theme pin under test, no Preview 2 ISO yet.
Eight approved scenes rendered by local Chrome at 1920x1080 and device scale 2, motion reduced, from v2.html?wall with scene indices 0–7. Upscaled artwork, independent SVG watermark. Compared all UHD with Full HD, max channel mean absolute difference under 0.75 after downsampling. Verified dimensions and ZIP CRC. Local artifacts/NOVIRA-Viet-Nam-4K.zip includes SHA256SUMS. Keep original scenes and reference-derived material private, no 4K daemon.

### Native checks at 970c4dc
Builder fast-forwarded cleanly, catalog/UI suite 29/29, desktop suite 12/12 including Nemo, boot command regression 1/1 on preserved CaramOS tree. Three packages built and SHA256SUMS rechecked in /home/builder/preview2-970c4dc with apps.log and desktop.log. Requested builder poweroff. Preview 1 rootfs stage unchanged. Next after dev7 installed checks, verify package hashes before staging, test Fcitx5 fix if needed, update initramfs, verify manifest and repack a separate Preview 2. Do not call guest-custom-repack.sh directly on old packages.

### OWNER PAUSE · 2026-12-12 · supersedes the resume note
Monitoring cancelled. Builder powered off cleanly, agents finished. Only dev7 QEMU PID 18104, verified disk customos-dev7-install.qcow2, QMP 58243 confirmed paused twice. RAM only, do not close QEMU or restart Windows. File copy finished, Ubiquity configuring APT, last observed debconf-apt-progress SET 302, no exit code yet. Last quota observation 8% 5h / 86% weekly. No new ISO. Source pushed through fbc0cc1.
Wait for owner. On continuation check quota, verify dev7 PID and disk and python tools/customos/qmp.py --port 58243 status before resume. Then python tools/customos/qmp.py --port 58243 resume and inspect serial 58225 for /tmp/customos-qa/installer-exit-code, wmctrl -l and installer progress. Never restart the installer. Keep checks short and send progress updates. Follow docs/compatibility/novira-v01-matrix.md for remaining gates.

### Resumed fbe4e96 · Preview 1 dev7 UEFI
Confirmed PID 18104 and disk, resumed QMP 58243. Live serial 58225: vda1 FAT, vda2 ext4 label and GPT PARTLABEL both NOVIRA. Target ID caramos VERSION_ID 1.5.4.5 PRETTY_NAME NOVIRA 0.1 Preview. Installer log 17:49:33 guest grub-install ran successfully. Boot0004 NOVIRA first in guest efibootmgr, EFI/novira/shimx64.efi, grubx64.efi and fallback EFI/BOOT/BOOTX64.EFI present, menu NOVIRA GNU/Linux. APT removing Live packages still running. Inspect /tmp/customos-qa/installer-exit-code and wmctrl -l. Do not relaunch. After successful completion and controlled poweroff, tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview1-cinnamon-amd64.iso -DiskName customos-dev7-install.qcow2 -SerialSocket -VirtualClock.

### Preview 1 coldboot and Preview 2 staging
Dev7 installer RC 0. Live ejection FAILED, SQUASHFS libzstd block (see docs/compatibility/novira-preview1.md), VM exited after same read-only ISO reinserted. Boot installed only PID 19892, no ISO. Reached Vietnamese greeter and Cinnamon with App Center and driver dialog. 22/22 installed branding checks returned true, /dev/vda2 ext4. Before activation no fcitx5 or ibus-daemon, server active NRestarts=0. fcitx5-remote -n first failed and triggered D-Bus, second showed lotus. GTK QMP test tieengs vieetj produced tiếng việt after activation. Reboot requested from installed OS via systemctl; UEFI Boot0004 NOVIRA and Plymouth observed.
Builder stage complete with four checked packages via guest-preview2-stage.sh, stage.log in ~/preview2-970c4dc. Live adapter rebuilt at bab30fb. Audit passed, initrd 365 assets, cryptsetup root-device warning in chroot. Preview 2 ISO pending. Cinnamon autostart candidate uses one regular session entry and preserves alternate input selections.

## 2026-12-12 · Preview 1 dev7 closed, Preview 2 transfer
Dev7 powered off after cold boot, installed branding checks 22/22 and second Cinnamon login. Automatic Fcitx5 absent on both sessions. GTK Telex worked after D-Bus activation only. Live eject FAILED. See docs/compatibility/novira-preview1.md. Builder completed Preview 2 from 618d62f, SHA-256 91fea2bed5b50a7d21b452d451f7b0e30e9fc2c448a62644a3fc03d0f6ae66ca. Local transfer still in progress. Verify the .part before renaming, compare novira-preview2-meta, then boot dev8 UEFI on a fresh disk.

## Preview 2 · dev8 UEFI
Local SHA-256 matches builder, exact manifests and metadata verified with verify-dev-iso.py. Builder reached poweroff.target. Started ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview2-cinnamon-amd64.iso -DiskName customos-dev8-install.qcow2 -SerialSocket -VirtualClock on a fresh 64 GiB disposable disk. QMP 58243 confirms Preview 2 attached. p2-grub.png shows complete 800x600 compatibility entry. Next inspect Live boot and pgrep before D-Bus, see docs/compatibility/novira-preview2.md.

## 2026-12-12 · dev8 shutdown checkpoint
Both VMs off, dev8 empty. Preview 2 Live boot and Casper pass, catalog opened, input autostart and shutdown FAILED, see docs/compatibility/novira-preview2.md. Post-ISO candidate bcc82dc only tested in /tmp. Next run git status --short and python tools/customos/verify-dev-iso.py --iso-name NOVIRA-0.1-preview2-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview2-meta. Map 0x64fff6da on this exact squashfs and investigate post-eject readers before rebuilding. Test automatic input on new login and repeat Live eject, installation and reboot. No physical acceptance.

Quota stop 4% 5h, 70% weekly. Both VMs off, no active tasks. Read-only Preview 2 SquashFS mapping completed after 21b5a58: 0x64fff6da is block 0 of 2 of /usr/lib/x86_64-linux-gnu/liblzma.so.5.4.5 (202904 bytes). Next inspect late shutdown dependency chain and medium lifetime instead of assuming one library preload suffices. This checkpoint local only.

## Preview 3 diagnosis on dev8
Verified Preview 2 ISO and guest checksum. Logs and guest experiment details in docs/compatibility/novira-preview3.md. Builder has fcfa7f1 and ~/preview3 with tested live package, offline staging not yet upgraded. QA Live dev8 c5 restarting LightDM to evaluate GetRunState, serial 58225 as caram in /tmp/customos-qa. Inspect trial4-timeline, pgrep and GTK before poweroff. /run drop-in points to 09c61ee preload script. Only eject ide0-cd0 when tray is open and exact dev8 and Preview 2 match. No installed boot claims.

## Preview 3 · b54b66c · dev9
Preview 2 in-RAM dev8: GTK Telex worked twice after separate LightDM restarts. Corrected duplicate autostart on last trial. Shutdown completed after confirmed QMP eject + Enter without reinserting medium. See docs/compatibility/novira-preview3.md. Preview 3 ISO and metadata transferred and SHA-256 matched. Builder reached poweroff.target. Dev9 PID 1808 Live boot QMP 58243, serial 58225. p3-grub.png and p3-splash.png captured. Next verify unmodified Live login, native GTK and shutdown before unattended test on the named virtual disk. 1f3d911 secondary launcher patch postdates ISO, 4/4 tests on Linux. App Center response warning unresolved. Builder free 6.9 GiB, review space before next repack.

## Dev9 original Preview 3 UEFI Live PASS for boot, GTK Telex and ejection
See docs/compatibility/novira-preview3.md. No physical hardware claims. ISO sha256 eb58716429e99148259afb54625cb3e535ab7f8a6a9574d682eabb02f37a46d7. Same disposable dev9 64GiB booted again with PID 2912. Check QMP 58243 and dev9 identity, confirm guest /dev/vda blank before any guarded QA installer. Check status before continuing, never retry an installer on a partitioned disk.

## Dev9 UEFI unattended QA · Preview 3
Second Live boot passed Casper, automatic Lotus observed again. A host invocation mistake sent a diagnostic command to an unvalidated guest password prompt. Stopped the first QA installer (143) before any partition existed. Verified empty 64GiB vda again. Preserved interrupted-before-partition/ logs in guest. Added getpass on ttyS0 and enforced generated credential format, tested rejection before seeding. Correct DPAPI serial submission started PID 3674 with updated helper hash 099f1cd566e793c1168828a72662d57c602305bbc7aba6805781ddbd3c5d9d0f. Host PID 2912, QMP 58243, dev9, serial 58225 working directory /tmp/customos-qa. Check wmctrl -l, lsblk, /target, installer-exit-code. Do not run another installer.

## Preview 3 install IN PROGRESS · dev9
At 22:28 guest Ubiquity PID 3674 still active. Offline codec box left unchecked. vda1 FAT 512 MiB mounted /target/boot/efi, vda2 ext4 63.5 GiB /target. Slideshow p3-install-copy.png. NEVER rerun qa-autoinstall.py on this partitioned disk. Continue observing via serial 58225. Exit code and installed reboot NOT RUN. If paused inspect QMP status and verify dev9 before resume.

Dev9 Preview 3 Ubiquity RC=0 (installer-exit-code), vda2 ext4 label and GPT PARTLABEL NOVIRA, vda1 FAT, BootOrder 0004 first NOVIRA EFI/novira/shimx64.efi. GRUB NOVIRA 0.1 Preview Cinnamon. /target ID=caramos PRETTY_NAME NOVIRA 0.1 Preview, helper hash 757acc8e… matched, Live preload removed. No I/O or SQUASHFS error before poweroff. Sent systemctl poweroff. Check QMP tray and eject only Preview 3 on dev9 at prompt, Enter, then installed boot no ISO. Do not reinstall.

2026-12-13 dev9 after installation: eject + Enter completed without reinsertion. PID 25112 booted installed, QMP 58243 only dev9 disk, pflash and empty DVD. p3-coldboot.png Vietnamese greeter, submitted QA login via DPAPI. Next check QMP screenshot and installed input then reboot. Do not reinstall.

Quota stop 4% 5h / 70% weekly. Builder off. Verified dev9 PID 25112 paused via QMP, RAM only. p3-disk-session.png black with pointer during first login, not desktop acceptance. Next after quota check: python tools/customos/qmp.py --port 58243 status then resume only if still paused on dev9. If lost use ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview3-cinnamon-amd64.iso -DiskName customos-dev9-install.qcow2 -SerialSocket -VirtualClock. Verify Cinnamon, Fcitx5 before D-Bus, installed branding and reboot. GitHub at 36c5093.

2026-12-13 dev9 resumed. Installed Cinnamon desktop p3-installed-ready.png, Fcitx5 PID 2430 loaded Lotus before D-Bus, qa-installed-branding.py --preview3 27/27 true. systemctl reboot -> Boot0004, Plymouth, p3-greet7.png Vietnamese greeter. Await second desktop. Offline inventory exporter reproduced 999 choices including two NOVIRA additions, no choice applied. Read docs/compatibility/app-center-selection.md. Local customos-packages-wine9.iso SHA256 64b8de16a29518331ed49f16f2f1effcc6c1c1c80e6fb72989a73aeb58c83cf8 prepared for dev10 overlay only, Windows execution NOT RUN yet.

2026-12-13 dev9 rebooted successfully, p3-reboot-cinnamon2.png and p3-reboot-id.png. Clean poweroff. Do not modify dev9 (backing disk). UEFI dev10 qcow2 overlay with separate VARS PID 1932 started offline QMP 58243 serial 58225 with pinned read-only customos-packages-wine9.iso for 7-Zip x64 backend tests.

2026-12-13 dev10 powered off cleanly after Wine lab. See docs/compatibility/novira-wine-7zip.md for results, MSI GUI retry, x86 warning and local evidence. Both 7-Zip x64 packages installed, ran, archived, restored byte-for-byte and uninstalled preserving files. No Wine in Preview 3 ISO. Next: git status -sb, review NV-08 and docs/compatibility/novira-windows-bridge-audit.md, test confirmation/cancel and GTK/Nemo in disposable lab, separately plan Wine32. Keep dev9 immutable. Await owner CSV before changing catalog.

2026-12-13 Preview 3 unchanged. Builder PID 2012 clean shutdown, QA off. CSV matched 46 selected package IDs exactly, remaining site decisions in docs/compatibility/app-center-selection.md. App tests 12 OK 19 skipped, 10 appearance/wallpaper tests OK. Bridge unit tests 4 OK on each Windows and Linux. Built lab DEB in ~/bridge32 on builder. Downloaded 248 APT archives, verified host copy artifacts/qa/bridge32.tar SHA256 c4700e676bd8ad969dda16efaa6aeb595f0d352eaccc59fc877a7c84dcc33c64. No Wine32 installation yet. Read custom/windows-bridge/README.md. Next: git status -sb, verify Get-FileHash artifacts/qa/bridge32.tar, prepare read-only CD, new dev11 overlay on powered-off dev9 with copied VARS, test APT simulation, Bridge cancellation, 7-Zip and verified x86 Zalo before expanding. Keep dev9 immutable. See TASKS.md for UHD build flags. No release.

2026-12-13 GitHub 0e177b3. Local QA-only artifacts/qa/customos-packages-bridge32.iso SHA256 cdac2d81f99fab922f4bb40bc142da7025481d1a2ccc0b43bab6eb15782905b8 built and read back 249/249 SHA256SUMS. Contains 248 Ubuntu packages and Bridge DEB only. Not bootable. Next dev11 overlay as above, attach -ReviewMedia customos-packages-bridge32.iso -ReviewSHA256 with that hash. All VMs off. Quota 6% / 56% before long VM work.

2026-12-13 Removed only hash-matched obsolete CustomOS dev through dev4 ISO files. Inventory artifacts/customos/cleanup-dev1-4.csv. Measured free space increase 15920431104 bytes. Prior SHA256SUMS retained as history. Dev11 PID 22648 booted on dev9 backing file with Bridge CD. No guest package changes yet. New local customos-packages-apps11.iso 268e6a5f8500892a672fe9b3165252b73965bc2d0659935a3882630a15e2b269 contains 7-Zip x64 and ZaloSetup-26.11.12.exe (VNG GROUP JSC signature valid). Quota tool transport closed after earlier successful checks. Owner requires release security and data privacy review of upstream and apps.

2026-12-13 dev11 initial installed package inventory compared via verified serial capture. 1971 installed packages, 1966 expected matching plus 5 extras described in docs/security/novira-release-review.md. No CVE or network acceptance. dev11 running offline serial 58225, /tmp/customos-qa/qa-bridge32.sh verified, /mnt read-only, dpkg i386 enabled on disposable disk only, plan before any install. Quota tool still unavailable.

2026-12-13 quota endpoint repeatedly Transport closed. Dev11 PID 22648 QMP 58243 confirmed paused in RAM only, no running transaction. artifacts/qa/dev11-apt-plan.log confirms 249 checksums, 249 local-deb including Bridge, 138 upgrades, 111 new, 0 removed. NO actual install yet. Next check quota and query-block dev11 then python tools/customos/qmp.py --port 58243 resume. Serial 58225 qa /tmp/customos-qa, sudo -v using existing DPAPI helper only at masked prompt. sudo -n bash qa-bridge32.sh apply 0269cb71c78989d4003b93b2779bfc8541176a72dbefe1130fc8958bfedebe12 (redirect log, independently checks plan again). If lost, restart dev11 installed with Bridge review ISO as documented above, remount read-only, verify dev11 and restore /run/novira-wine-lab marker, repeat plan. No host changes. Review upstream windows_files.py report_body and ui/window.py always_send path before release, test with dummy files. No exfiltration finding established.

2026-12-13 resumed dev11. Confirmed original APT plan digest. Offline install started as guest job 2848, apply11.log, already unpacking. Do not restart while dpkg is active. Build guest first TCG timer panic, retried VirtualClock PID 9892. UI adapter 0.1.4~dev2 suppresses inherited Windows report controls, previous always-send preference, remote alternatives lookup and noncatalog queries on file open. Host App Center tests 14 OK, 19 skipped. No VM privacy acceptance yet.

2026-12-13 dev11 apply11.log APPLY=0. Offline warnings for remote APT fallbacks, 249 unpacked/configured, dpkg --audit empty. Wine32:i386 + wine64 9.0~repack-4build3, Bridge 0.1~lab1. Set associations as qa rc=0. Mounted customos-packages-apps11.iso after unmounting both /mnt and /media/qa/NOVIRA_BRIDGE. All three installers verified. Nemo EXE double click 7z -> confirmation -> cancel, no prefix or Wine. MSI confirmation -> 7-Zip 26.06 wizard -> Finish, drive_c/Program Files/7-Zip/7zFM.exe 1001472 bytes. Custom setup placeholder text defect, see dev11-next4.png, dev11-msi-check.png. Start/menu launch, rollback, reboot pending. Builder src4 0dba877 fixes archive CRLF failures in older builds. Dev11 Zalo double click submitted.

2026-12-13 dev11 and builder confirmed OFF, no transactions active. Read docs/compatibility/novira-dev11.md. Zalo installer ran but both launch paths failed to show UI. Association restore returned success. Next git status -sb then boot dev11 installed without CD using ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview3-cinnamon-amd64.iso -DiskName customos-dev11-install.qcow2 -SerialSocket -VirtualClock. Verify post-APT reboot and logs. Keep dev9 immutable. Test 6 packages on separate dev12 child of dev9. Builder ~/p4-728df1b/pkgs4 verified, 5.5 GiB free, need space before repacking. No new ISO yet. Security gate open.

2026-12-13 reboot dev11 installed disk ext4 kernel 6.14.0-37, audit clean, no system failed units, 6 previous handlers matched. dev11-after-apt-ready.png Cinnamon, UI and Lotus after startup delay. Early fcitx5 query failed, later recovered, session warnings in ~/.xsession-errors. No Zalo acceptance. Both Zalo binaries PE32, both i386 libgl1 and libgl1-mesa-dri missing. Builder pid7104 preparing GL set. artifacts/qa/customos-packages-preview4.iso read back all six packages + tests, SHA256 1c849ca7045d1998daa1570d35880b4919831115336786e7ebec6b48eae61a89 for dev12. Exclude installer-only branding-ubiquity on installed system.

2026-12-13 dev12 UEFI 4096 MiB 2 vCPU no NIC child of dev9, qa-preview4-upgrade.sh apply via read-only NOVIRA_P4 CD. Evidence artifacts/qa/dev12-upgraded.log PLAN_OK + UPGRADE_OK rc=0, dpkg audit clean, five upgraded packages, catalog and eight landscape digests matched. No Ubiquity on installed OS. Desktop QA pending. Builder retained Preview 3, reclaimed older duplicate ISOs after comparing host and guest digests. Cold qcow2 snapshot before-preview4 ID 2 confirmed before restart. 40 GL i386 dependency archives for a future separate Zalo test in artifacts/qa/gl-only.tar sha256 8bc9509c1fef27074655aa7ccf35584e02b7daa0262148ae3739372c5fc15891, not installed.

2026-12-13 dev12 powered off. artifacts/qa/dev12-p4-result.log 32 true, fcitx5-remote lotus, dev12-appearance.png shows first-run transient unresponsive dialog with legacy name, chose Wait, app later usable. dev12-dark-final.png and dev12-light-check.png + dev12-{dark,light}.log show GTK and Cinnamon changes. Four secondary launchers retained legacy names on package-only upgrade, sync_skel updated all four in staged ISO tree. Recheck on new install.
Builder PID 5912, source 1f3d91117 (repack and sync scripts unchanged vs current), six DEBs from ~/p4-728df1b/pkgs4. guest-preview4-stage.sh succeeded (stage4.log), 2077 packages, initrd list verified, cryptsetup warning in chroot requires boot test. sudo systemd-run unit novira-repack4 started. Next check tail -c 400 ~/p4-728df1b/repack4.log and df -h . on builder, collect ISO, logs and metadata only after DEVELOPMENT_ISO_BUILD_COMPLETE. Never restore snapshot while VM running. No Preview 4 ISO acceptance yet.

2026-12-13 Preview 4 produced locally. artifacts/customos/NOVIRA-0.1-preview4-cinnamon-amd64.iso 4049776640 bytes b53a96f27a04d3d510f7f14802ee00df0fafd76e474d542c8b796b46564c21a7. python tools/customos/verify-dev-iso.py --iso-name NOVIRA-0.1-preview4-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview4-meta verified hash, manifest 2077 entries, removals and metadata MD5 entries. boot-records.txt BIOS and UEFI. No Wine/Bridge in ISO. Builder shutdown requested. Next fresh dev14 UEFI boot, install, reboot and security checks.
dev13 child of dev11, read-only GL32 CD dfd409b46395d73ff200383d4a5311b9b987b29ea9dd8190863c4f87d70a8df9. dev13-plan.log 15 upgrades 25 new 0 removed. dev13-gl-installed.log GL32_OK, no audit issues. APT warning about absent source lists expected offline. Re-launched Zalo main executable via installed Bridge command as qa offline. No compatibility acceptance.

2026-12-13 dev13 off. GL32 trial failed to show Zalo window within test interval. dev13-end.log CrBrowserMain 6m47, CrGpuMain 2m05 (guest time); no conclusion on underlying cause. No account/network, no documents. Builder off. Preview 4 inventory.json stored with meta, only six expected customos package versions changed vs Preview 3. 111 Live entries marked for removal. Security acceptance remains blocked.
dev14 PID21884 QMP58243 serial58225 UEFI 2 CPUs 4096 MiB no NIC. dev14-menu.png, dev14-boot.png, dev14-live-health.log, dev14-clean.png document GRUB, splash, default Live desktop and lotus. Driver check / first-run UI both auto-open. Super+R dialog observed; very slow TCG startup. Started serial-getty for this session in Live Terminal only. vm-console.py --port 58225 --live-login checks VM metadata and fresh username prompt. Negative wrong-port and payload checks rejected. qa-autoinstall.py checksum matched, confirmed blank dev14 64GiB vda, QA_AUTOINSTALL_STARTED 4032. Next python tools/customos/vm-console.py --port 58225 --send 'cd /tmp/customos-qa; lsblk; cat installer-exit-code' --enter --wait 6. No retries or reset during install. Then remove CD at shutdown and test disk-only boot.

2026-12-13 dev14 Vietnamese GTK installer manually continued offline codec page unchecked, installer-exit-code 0. Evidence artifacts/qa/dev14-install14.log, dev14-postinstall.log GPT EFI vfat 512M, ext4 63.5G, EFI/novira/shimx64.efi. dev14-eject.log tray open then Enter and QEMU exited. Disk-only UEFI PID12280 dev14-disk-only.log, dev14-reboot.png and dev14-disk-greet.png. Login tty and serial successful. Uploaded qa-installed-branding.py to /tmp/customos-qa on installed VM. Next sudo -n python3 -I qa-installed-branding.py --preview4 after full Cinnamon load. Hardware flicker and release review still open.

2026-12-13 QUOTA STOP 300 min 4% left, 10080 min 40%. All project QEMU processes exited after graceful poweroff. dev14-installed-health.log 32/32 true, dev14-stop.log lotus selected, no failed system units. dev14-installed.txt SHA256 5ac4d777b8dc4d67269ddf23479bad142808a5cec03672606ebc384b6ae5455d verified after serial transfer. All 1966 expected versions matched normalized :amd64 plus firefox-locale-en, wbritish, grub-efi-amd64-bin, grub-efi-amd64-signed and shim-signed. No security acceptance. Disk boot reached greeter, authenticated, Cinnamon loading applets but last screenshot black with cursor before quota shutdown. Full installed graphical session still unverified. Zalo CrBrowserMain 6m47, GPU 2m05, no usable window. Local checkpoints only. Next check quota then ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview4-cinnamon-amd64.iso -DiskName customos-dev14-install.qcow2 -SerialSocket -VirtualClock and wait for desktop, test installed UI and input. Do not reinstall.

2026-12-13 dev14 second disk-only boot. Cinnamon startup very slow on TCG, early fcitx query failed, screensaver warning, later visible p4-desktop-clean.png. GTK Telex tieengs vieetj -> tiếng việt (p4-typed.png + p4-telex.log, GTK_IM_MODULE and XMODIFIERS matched Cinnamon). p4-catalog.log on installed system 53 entries, 46 distinct picker items, seven hidden, vi/en/fr fallback probe. Windows host App Center 16 passed/19 Linux-only skipped. p4-ota.log two entry points rc78, timers inactive, apt timers active. p4-idle2.log 10 samples after closing windows 927 MiB mean used (MemTotal - MemAvailable), 39.03% CPU, ZRAM JSON unavailable. Not steady-state acceptance.
Lab2 non-root build and 9/9 Python tests passed on installed Linux dev14 without installing Wine. artifacts/qa/novira-windows-bridge_0.1~lab2_amd64.deb e86ee373a0cce64dc2730e03b40cb0488e55af77bb9c9e3e5660f00e37321fde verified after transfer. No app compatibility claim. dev14 cleanly shut down. dev15 separate child for login experiments. Never boot parent while child depends on it.

2026-12-13 Release still BLOCKED. Ubuntu USN version screening 432 Live and 431 installed package candidates. See docs/security/novira-release-review.md for scope and reproduction. Never interpret candidate count as confirmed vulnerabilities.

2026-12-13 dev15 UEFI installed test child of dev14, both offline and stopped. Runtime 0.1.9 source, greeter unit checks 2/2. Tested generated config on dev15, not repackaged into ISO. dev15-optout-confirm.png. Automatic login worked on reboot, Super+L prompted and password unlock worked, removed QA-only drop-in and confirmed greeter on LightDM restart. See docs/compatibility/novira-login.md. Actual en_US app launch dev15-app-en4.png English UI, dev15-english2.png transient hang, dev15-menu.png Super menu. p4-dev15-idle.log TCG 2 vCPU 4096 MiB uptime 12 min after unlock with only desktop open, 10 samples 872.2 MiB avg MemTotal minus MemAvailable, 35.68% CPU, zram0 2049966080 bytes via new sysfs fallback. CPU target unresolved. No new ISO. Release blocked. Next check quota and git status -sb then use ./tools/customos/start-build-vm.ps1 -Accelerator tcg -VirtualClock -Vcpus 2 for isolated package validation. Preserve dev9/11/14 backing disks. No change to host authentication or existing Preview 4.

2026-12-13 Preview4 USN triage. Four tests passed. See docs/security/preview4-patch-review.md and artifacts/qa/p4-{installed,live}-prioritized.json. 431 installed and 432 live candidates, 33 High binaries each. Security acceptance BLOCKED.

2026-12-13 Desktop 0.1.6 and Bridge lab3 source. Host Desktop 9 passed / 2 skipped, Bridge 11 passed / 1 skipped. Native Linux tests pending. No change to Preview4 or Wine runtime libraries.

2026-12-13 dev16 disposable offline overlay of dev13 Preview3. Installed lab3 over lab1, Wine 9 both arches. dev16-wine.json lists built-ins only. lab4 source accepts two opt-in offline VC14 installers by hash. Authenticode and hash checked on Windows, unit tests 12 passed 1 skipped. No redistribution, runtime install NOT RUN. Builder retesting under p5-75d5d0/out2 after supplying both missing test fixtures.

2026-12-13 Linux 75d5d0c + config + packages/caramos-ota/tests/test_iso_root_label.py. 19 Desktop, 35 App Center, 64 branding passed. Six DEBs SHA checked. artifacts/qa/p5-packages.tar 8c05a69f616c0cf4520d3045606dbd1f444c01712eee52c880a0072384400ef3 and p5-75d5d0.log. Lab4 passed 13 Linux tests. dev16 lab3 Nemo EXE canceled, MSI maintenance UI reached after tightening two lab1 directories on child disk only. lab5 UI fixes pending VM.

2026-12-13 dev16 and builder cleanly powered off. Both handlers restored and 7zFM still present. Lab5 built on Linux, 13 tests passed. lab6 fixes command-line disclosure in cancellation errors. Host 13 tests passed, 1 Linux-only skipped. QA-only p5 media generated and read back. No new OS ISO.

2026-12-13 P5 checkpoint. QEMU off. No active build or release. Dev17 64 GiB child of dev14 prepared, never booted. QA-only CD customos-packages-p5.iso verified by readback. P5 payload test verified both packaged menus, local-only store results, desktop config with UHD mapping and centered Ha Long greeter. Next check live quota and git status -sb, then run dev17 command in docs/compatibility/novira-dev16.md. Clean Linux archive recipe uses git -c core.autocrlf=false archive HEAD config packages/caramos-ota/tests/test_iso_root_label.py custom/branding custom/desktop custom/app-center custom/windows-bridge tools/customos/guest-preview4-packages.sh. Run lab6 tests separately in custom/windows-bridge. No source push pending publication audit. Security, release, full UI and runtime tests still open.

2026-12-13 dev17 child of dev14, QEMU UEFI no NIC. Matched NOVIRA_P5_LAB and SHA256SUMS. APT simulation exactly two upgrades, no new or removed packages. DPKG upgraded desktop 0.1.6 and runtime 0.1.9. Pre-reboot installed.py --p5-lab checks 33/33 true (artifacts/qa/p4-dev17-before.log). Reboot initiated. Serial getty enabled in disposable child only for testing. No remaster.

2026-12-13 dev17 reboot, greeter dev17-login.png, system checks 33/33 true. Existing Cinnamon account kept old menu. Tested generated Appearance opt-in, restore, reapply (menu17.py SHA 659403fc3ca0852cb763e049d121e41da81326311e26dd56809996685346c57f for restore and reapply). Super+E, Super+Left, Ctrl+Shift+Esc, Super+R, task manager and file explorer searches observed. First-login script overrode network and volume visibility. Source correction pending Linux build. fwupd-refresh timed out. No release.

2026-12-13 dev17 and builder shut down, no QEMU remaining. Local p5-delta.tar checked, 14 Bridge + 20 desktop + 7 runtime Linux tests passed. Two data CDs verified, no new OS ISO. Security review still blocked. Read docs/compatibility/novira-dev17.md and docs/security/preview4-patch-review.md. Next check live usage limits and git status -sb, then run the exact dev18 command in the dev17 report. Preserve dev14 backing disk. dev18 overlay prepared, not booted. No automatic rerun or publication.

2026-12-13 Preview 5 local trial in progress. Builder snapshot before-preview5, verified Preview 3 duplicate removed from guest only. novira-stage5 chains --preview5 and guest-custom-repack.sh on builder. Manifest 2077, catalog hash unchanged. Isolated dev18 APT simulation 2 upgrades 0 removals. Old dummy login echoed at expired tty prompt, local screenshot deleted. Treat baseline QA password as exposed, retire with isolated old test disks. New --profile preview5 DPAPI credential created separately, duplicate creation refused. No QA credentials in ISO. No release approval. Weekly stop below 10% this turn.

Preview 5 stage complete. Builder compressing filesystem.squashfs, repack5.log. Metadata copied to artifacts/customos/novira-preview5-meta. SHA256 manifest 81ed9ffd339c7d6d85defcbc8c0a9942ef5d07b7b18a5c4a63656c8e96b5cc09. Cached Noble candidates 432, unassessed 1556. Dev18 offline upgrade installed, 35/35 before reboot, dpkg audit empty, reboot requested. Verify after reboot. No physical testing or fresh ISO boot yet.

Dev18 upgraded system passed 35/35 before and after reboot, dpkg audit clean (p4-dev18-before.log, dev18-after-results.png on tty2 after serial stalled, dev18-login-new.png). Removed QA serial service link and powered off. User session regression pending. Local ISO artifacts/customos/NOVIRA-0.1-preview5-cinnamon-amd64.iso 4049776640 bytes SHA256 c8943c55839c3efb7ccc65096856862ea30a7c93b513534c83a950a3b103d1a3 matched guest. verify-dev-iso.py --iso-name NOVIRA-0.1-preview5-cinnamon-amd64.iso --expected-meta artifacts/customos/novira-preview5-meta passed metadata. Both El Torito entries. Build logs in meta dir. Started dev19 PID2324 UEFI 2 vCPU 4GiB offline, new blank customos-dev19-install.qcow2. GRUB observed dev19-grub.png. Use --profile preview5 only for new test. Release blocked.

2026-12-14 dev19 UEFI Live succeeded. dev19-grub.png, dev19-splash.png, dev19-live3.png driver dialog, dev19-live7.png App Center, dev19-plain.png desktop. Both dialogs opened by default. p4-dev19-pre.log shows Cinnamon and fcitx5 running, expected versions, blank vda 64GiB. New --profile preview5 only. QA_AUTOINSTALL_STARTED 4556 on dev19. Never restart installer on this disk. Check python tools/customos/vm-console.py --port 58225 --send 'cd /tmp/customos-qa && lsblk && cat installer-exit-code' --enter --wait 6. After successful exit power off, then boot disk-only. Builder off.

Dev19 Live Nemo 6.6.3 QA via QMP right-click. Workarea x=0 width1280, grid center caused 96 px inset. UI desktop-grid-adjust=69;100; tested on Live only, 37 px. No persistent or ISO changes. Installer codec page continued without optional codecs.

Dev19 installer exit 0, p4-dev19-exit.log and p4-dev19-bootcheck.log. vda1 vfat, vda2 ext4 label NOVIRA. Dpkg audit empty, expected 0.1.10 runtime and 0.1.7 desktop. GRUB title NOVIRA but firmware Boot0004 still CaramOS using EFI/caramos/shimx64.efi. EFI branding FAILED vs dev14, do not rename installed EFI by hand. During apt cleanup could not create /target/etc/resolv.conf (symlink to systemd stub). Check after reboot. Live poweroff requested. Disk-only command ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview5-cinnamon-amd64.iso -DiskName customos-dev19-install.qcow2 -SerialSocket -VirtualClock

2026-12-14 dev19-tray2.png remove media prompt and QMP ide0-cd0 tray_open true, Enter, PID2324 exited. Builder and dev18 also off. get_usage_limits returned Transport closed repeatedly after 95% 5h and 16% weekly remaining. This turn weekly stop below 10%. Disk-only boot pending. Retry API. Reuse existing disk, do not reinstall. ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview5-cinnamon-amd64.iso -DiskName customos-dev19-install.qcow2 -SerialSocket -VirtualClock

2026-12-14 Bridge lab7 Linux 17/17, Windows 15 plus 2 POSIX skipped. DEB artifacts/qa/lab7/novira-windows-bridge.deb 54d81eeca4c03c647b4caed7ca189492e2bf21b159aca7ed376cc3ca06af4f28. Dev20 PID12164 child of dev13 offline. Read only customos-packages-lab7.iso b5e70450a63cc92c72c5a4c84df1f74204f6292d8d76cb7b8eda9a4923574290. Simulated then installed lab1 to lab7. Desktop files validated. Fresh bridgeqa uid1001 --profile bridge20. EXE/MSI GIO handler changed. Interactive install pending. Quota API via codex app-server account/rateLimits/read.

Dev20 lab7 EXE Nemo double click prompted, Esc clean. MSI prompt confirmed then wineboot timeout 53 and absent syswow64/kernel32.dll. Separate Wine64 diagnostic reached installer, X_ShmPutImage BadValue, no installation despite exit 0. Isolated wait diagnostic reached both DLLs. lab7 prefixes preserved under bridgeqa home lab7-prefixes. Lab8 built SHA256 ebdaf746eab2da56add7e7a64486b5d751f8d3f564d45116434270ecf6fa80f3. Linux 19/19 tests, host 16 and 3 skipped. Read-only customos-packages-lab8.iso hash a3ee9fb51eb8f9b8d4d241845327ba80293e87b9f252e6efcab803bf66afaa8f. Interactive retest pending.

Dev20 lab8 clean MSI install from Nemo, verified installed 7zFM and startup from validated desktop entry via GIO. New EXE prefix initializing separately. See docs/compatibility/novira-dev20.md. Preview 5 remains unchanged. Builder shutdown requested.

Dev20 and builder off. Bridge lab8 tested scope and pending work in docs/compatibility/novira-dev20.md and TASKS.md. No ISO integration. Reviewer refused serial QA credential at shutdown, used Cinnamon power menu and confirmed QEMU exited. Next read quotas, fix maintenance reporting and initialization progress before testing new package. Use bridgeqa profile bridge20 on disposable dev20 if needed. ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview3-cinnamon-amd64.iso -DiskName customos-dev20-install.qcow2 -SerialSocket -VirtualClock -ReviewMedia customos-packages-lab8.iso -ReviewSHA256 a3ee9fb51eb8f9b8d4d241845327ba80293e87b9f252e6efcab803bf66afaa8f

Local artifacts/customos/Bridge-Preview5-lab8.zip SHA256 5a50e68410ae04d241f06f4c3ecf7e72993f639ef94a264757c1b5bae39bc8ea. ZIP verified, bash syntax and --verify passed. No Wine payload. APT install and rollback on Preview 5 NOT RUN. No VM running. Next test helper on disposable dev19 child with verified sources.

2026-12-14 Owner feedback recorded in docs/compatibility/novira-preview5-feedback.md. All 13 open, no code changes or VM tests this turn. Resume with quota check and items 1 and 9. No background jobs.

2026-12-14 Quota stop before code changes. Codex account/rateLimits/read returned 78% remaining for 300 min and 9% for 10080 min, below the owner weekly floor of 10%. No VM, build or agent started. Resume from the 13-item feedback ledger at 79392d8 after checking quota.

2026-12-14 Owner resumed below 10% weekly. Preview 6 source for feedback 3/4/9/10. Windows sync tests 3 passed and 3 POSIX skipped. Builder started for isolated testing. ISO unchanged. Next run Linux tests and review Ubiquity.

2026-12-14 Builder confirmed wrong XML directory in Preview 5. At 308a66e after adding missing brand.json to test archive, 35 App Center and 22 desktop tests passed, one UHD skipped. Next run with UHD and test reversible UI cleanup in a temporary root. No changes to Preview 5.

2026-12-14 At 3d0dbc5 all 24 desktop and 35 App Center tests passed on builder with UHD. Six Preview 5 UI copies restored after two configure runs. Packages in ~/p6-3d0dbc5/out on builder. Bridge lab9 source ready for Linux tests, Preview 5 helper still pinned to lab8 until verified.

2026-12-14 Linux upgrade rehearsal and Bridge trial results in docs/compatibility/novira-preview6-work.md. Builder powered off, no persistent stage changes. Preview 5 remains current. Next check Ubiquity back paths and quota before VM work.

2026-12-14 Checkpoint at 35% five-hour and 3% weekly remaining per Codex CLI. Builder and dev19 powered off. Preview 5 disk-only UEFI reached greeter, EFI identity FAILED. No login, no Preview 6 ISO. Three installer branch probes and three EFI parser tests passed. Resume after quota check with python -B tools/customos/qa-p5-partman-back.py then reproduce item 1 in disposable QA, test Trash and lab9 in Nemo. See docs/compatibility/novira-preview6-work.md.

Preview 6 desktop dev2. Downloaded official Zalo PC using request-specific Windows user agent, size and SHA-256 matched. No execution. Three download tests passed outside Windows hardlink sandbox. Cinnamon runtime testing pending.

Builder before-preview6 snapshot, 27 Linux desktop tests passed, 261c840 desktop dev2 built. Preview 6 has three package upgrades. No Wine runtime or Windows installers embedded. Next run guest-preview4-stage.sh --preview6 and repack.

Preview 6 stage and xorriso complete, transfer and SHA verification pending. Builder ~/p6-121c2e7 logs. 2077 packages, exact three changes. Same 453 Noble threshold candidates as Preview 5 on the December 14 feed. Panel menu mocked contract passed. VM Live still NOT RUN.

Preview 6 verified, SHA and results docs/compatibility/novira-preview6.md. dev21 clean shutdown after eject prompt. Builder off. Weekly last observed 6%, stop before floor 5%. After checking quota resume ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview6-cinnamon-amd64.iso -DiskName customos-dev21-install.qcow2 -SerialSocket -VirtualClock. Verify blank disk again before VM install. No public upload.

Codex account/rateLimits/read reported 1% weekly and 90% five-hour remaining. No VM or packaging started. Next after quota check package lab9 for installed Preview 6 with desktop 0.1.8~dev2 and runtime 0.1.10~dev1, preserve Preview 5 ZIP and verify archive and rejection of modified DEB.

### 2026-12-16 · Preview 6 follow-up
- 3e0caa1 + 994a8cf. VM builder. Desktop 31 tests, runtime 7 (including disposable dpkg lifecycle), localization 3, App Center sync 4, staged labels 1 passed. First git archive converted the helper to CRLF, rejected as intended. LF export passed and installer fixture now pinned LF. Use git -c core.autocrlf=false archive for guest input. Logs in builder ~/p7-3e0caa1/{desktop,branding}.log. Linux follow-up tests in ~/p7-994a8cf.
- Built from LF export in ~/p7-lf/out, SHA256 matched host artifacts/qa/p7-3e0caa1. Desktop 0.1.9~dev1, live 0.1.6~dev1, runtime 0.1.11~dev1. Internal QA only. Offline report patch leaves package updates enabled so recheck after Mint updates. Preserve upstream IDs and attribution.
- Next inspect tools/customos/guest-p6-overlay-check.sh and prepare isolated P6 → next overlay test with new package hashes and offline stages. No new ISO, graphical acceptance, hardware, security acceptance or Bridge installation this session. Weekly API 0% used, 5h unavailable.

### 2026-12-16 · Preview 7 b1037e0
- ISO artifacts/customos/NOVIRA-0.1-preview7-cinnamon-amd64.iso, 3d878d98e57fd860d683398abbc7e92bd75102f36cd7d5d784e5a06dd9bdc222. Read docs/compatibility/novira-preview7.md. Private overlay build preserved P6, ~/p7-check and ~/p7-lf inside builder. Free space after export about 3.8 GiB in builder. Host has matching copy. Keep artifacts private.
- VM dev22 UEFI Live exact file 32/32 after session ready, Casper pass, Light/Dark page, Start, App Center, driver redirection. Lab9 CRLF FAILED, lab9.1 built for P6/P7 separately and cancel-only GTK tests on P6. New label fixes after ISO. No installed session acceptance.
- Next run ./tools/customos/start-customos-dev-qa.ps1 -Firmware uefi -Boot live -IsoName NOVIRA-0.1-preview7-cinnamon-amd64.iso -DiskName customos-dev22-install.qcow2 -SerialSocket -VirtualClock and verify empty disposable disk before installation test. Use a fresh overlay and unique output/backup for any future rebuild. Do not reuse P7 filename.

## 2026-12-16 · dev23
Checkpoints b2aecd4, a57d433 and d04e361. See docs/architecture/novira-progress-review.md (52/100 estimate), docs/compatibility/novira-dev23.md and docs/compatibility/novira-p7-apps.md. Preview 7 ISO unchanged. Builder off. dev23 offline Live in progress on port 58225, QMP 58243, no physical media. During apt configuration two GIO enable and two restore calls verified both fixture handlers. Check tail -c 240 /tmp/apply.log and cat /tmp/{apply,post}.rc before continuing. Post check only enables Bridge associations when apply succeeds. No Windows fixture auto-executes.

## 16 Dec 2026 · b18199e follow-up
dev23 Live apply.rc=0 post.rc=0. Lab11 installed in RAM. Lab11.1 built and exported, code tests passed. Read docs/compatibility/novira-dev23.md. dev23 setup.exe running from verified Zalo fixture. Last available weekly usedPercent=4, 300-minute null, then limits transport closed. Preserve offline VM checkpoint if needed. No public artifacts.

## 2026-12-16 • dev23 Live, checkpoint
Scaling controls enabled and restored in Preview 7 Live. Appearance integration in source. Lab11.2 kit verified, actual Zalo icon and shortcut fixture succeeded. Zalo launch FAILED on lab11.1. See docs/compatibility/novira-dev23.md. No new ISO. Quota transport closed, both windows unavailable. Requested clean VM poweroff.
Next run git status -sb, recheck live limits, review TASKS.md and dev23 evidence, then compare Wine runners on a dedicated disposable guest before any ISO integration. Do not reuse the Live APT upgrade list on installed systems.

## 2026-12-16 • Preview 8 standard
Owner disabled all quota checks until explicitly re-enabled. Supersedes earlier status and prompts.
Host cleanup 59.35 GiB per artifacts/qa/cleanup-d072ab4.csv. Removed retired dev through dev5 and Preview 4 ISO duplicates in builder. Kept QA backing chains, baseline, recovery image and previews 6 and 7.
Preview 8 standard built on private overlay from d072ab4 custom/, guest-p8.sh, SOURCE_DATE_EPOCH=1797206400 and NOVIRA_UHD_DIR pointing to p7-lf/out/desktop/package-root/usr/share/novira/landscapes. First stage without UHD stopped prior to repack. 2078 packages. SHA-256 3b5907994ae963ace365a095e2f65e3830725f1e6f3aca850222a4142b14287e. Exact media check and Windows verifier succeeded, evidence artifacts/customos/novira-preview8-meta. dev24 UEFI Live in progress. No Bridge bundled. No install/reboot or hardware acceptance.

## Bridge lab12
Offline GTK library picker with five verified pins. VC14 installation only. .NET 3.5 SP1, 4.8 and DirectX legacy checks identify files. UltraViewer 6.6.133 vi lab9.1 physical install FAILED, ExtractTemporaryFile empty name at 117:206 while dependencies list .NET 2.0 and SP2. Root cause unknown. Lab12 built on builder with 46 Linux tests before final manifest pin update and 41 Windows passes plus 5 skips after. Both ZIPs passed Linux bash -n and --verify. Not installed on user machines. Wine 11 separate QA.

## 2026-12-16 • lab12.1, dev24
Owner requests library installers never get shortcuts. Added hash and name exclusions, bounded new app discovery plus manual fallback when ambiguous. Lab12.1 SHA-256 54f160e96bf6f21df263e853a1aec38465ba945bcf81d20badbb05776eaa5701. Both local ZIPs verified. 50/50 Linux unit tests. Exact packaged GTK picker passed on Preview 7 Live. See docs/compatibility/novira-bridge-lab121.md.
dev23 offline Wine 11 initial Zalo launch remained invisible, trying i386 Mesa. dev24 Live booted UEFI, Appearance seen, installation to its own blank virtual disk in progress. Keep VM sockets separate, QMP/serial dev23=58243/58225, dev24=58242/58224. No quota monitoring.

## 2026-12-16 • NV-BRIDGE-APPS
dev23 Wine 11 GL32 + EGL32 no visible Zalo after 12 minutes, powered off cleanly. Assigned new dev23 Live session to /root/bridge_apps per owner (GPT-6.3 Astra High). Keep dev24 Preview 8 separate. Ubiquity generated initramfs on dev24 after file copy. Wait for installer-exit-code then boot installed with no CD and run qa-dev24-installed.py. No ISO changes pending Bridge validation.

## dev24 • 2026-12-16
Preview 8 UEFI installation returned 0. Reboot without CD, graphical sign-in, Cinnamon Start, App Center and 20 installed assertions OK. dev24 powered off, PID 25040 exited. Greeter still uses fallback, next repack corrects known defaults. Cinnamon notifications add-on tested on dev24 and packaged separately. See docs/compatibility/novira-preview8.md. Next verify fresh ISO user defaults with the greeter and tray changes. NV-BRIDGE-APPS remains separate.

## 2026-12-16 • 22:41
Bridge task returned lab12.2 dev package and tests, no ISO integration. dev23 shut down after multi-CD unmount warning. Both QA VMs off. See docs/compatibility/novira-bridge-next.md and TASKS.md. Next run python -B -m unittest discover -s custom/windows-bridge and compare X11 test control against Zalo guest before any integration. No publication.

## 2026-12-16 • 22:49 • Independent Bridge task

Codex Desktop management connection reported Transport closed. Started a separate local Codex CLI thread on a linked worktree, confirmed model, effort and working directory. See TASKS.md for ownership. The local runner in ignored artifacts/bridge-task/ records status.log and writes RESULT.md at turn end. It queues a one-time completion or interruption notice to the ISO conversation and requests resume. Check queue.log for delivery warnings, especially when desktop transport is unavailable. A zero-byte report does not signal completion. No automatic merge, ISO repack or publication. The Bridge worktree may be active even when the ISO thread is idle.

### 2026-12-16 • Desktop Preview 8

- Local ZIP and uninstall guide in docs/compatibility/novira-preview8.md. Tested in the installed offline dev24 guest with a pre-existing v1 tray. Evidence under ignored artifacts/qa/dev24-{desktop-final2,n2lunar1,n2find2,n2icon,n2hidden,open-drive3}.png. Opening the root card reached Nemo at / and free/total matched df after rounding. No new ISO. Existing Windows Bridge task retains dev23 separately.
- Next checks on a disposable guest are a fresh user with no v1 profile, cold login and restart, English, display scaling, multiple local volumes, then full desktop package integration and repeat installed boot. Run `node tools/customos/test_panel.js` and `python3 tools/customos/test_preview8_desktop.py` before restaging. The original Preview 8 checksum and pinned gate remain unchanged.

### 2026-12-17 • Preview 9 staging

Bridge lab12.4 at 0f5311f integrated locally for the experimental image. dev23 remains assigned solely to the independent task. Builder working directory /home/builder/p9-check, state in apply.log, runtime.ready, smoke.log, smoke.ready and repack.log. Inspect before any retry. Do not repeat the APT transaction if runtime exists. See docs/compatibility/novira-preview9.md. P9 output NOT RUN at this checkpoint. Next, after the verified smoke test, use sudo unshare --mount --net --pid --fork --propagation private bash guest-p9.sh iso, then guest-p9-media.sh in a fresh private namespace. Use only dev25 for the new install and verify before offering the ISO.

### 2026-12-17 • lớp tạm đã qua kiểm tra

APT và smoke kết thúc. Tệp chính là apply.log, desktop-tests5.log, bridge-tests.log, smoke2.log, smoke.ready, initrd9.list trong ~/p9-check. Không chạy lại APT. Đã chạy guest-p9.sh iso trong namespace riêng và nối tiếp guest-p9-media.sh có điều kiện. Đọc repack.log, qa9.log, build9.log và kiểm tra checksum trước khi đưa ISO ra khỏi VM. dev25 dùng -Preview9QA, UEFI, không NIC, customos-dev25-install.qcow2 riêng, cổng 58242/58224. Task Bridge độc lập tiếp tục thử Wine Devel trên dev23, không dùng kết quả đó để đánh dấu tương thích phiên bản ISO.

### 2026-12-17 • Preview 9 đóng gói lần hai

Tại ~/p9-check, lần đầu có /tmp/.cache/dconf/user 2 byte từ lớp nền. Kiểm tra từ ISO đã dừng đúng yêu cầu. Giữ log và ảnh bị loại riêng trong rejected1, không dùng cho dev25. Trên overlay riêng dọn cả mục ẩn của tmp và var/tmp, chuẩn hóa quyền desktop entry chuyển dữ liệu, kiểm tra lại cả hai thư mục từ ảnh. smoke3.log có GTK_CANCEL_OK cho cả EXE và MSI, PREVIEW9_HANDLERS_OK. Theo dõi PID 48449, build9b.log, repack.log và qa9.log. Dùng mã SHA mới nếu có MEDIA_CHECK_OK. Chưa thử VM từ ISO này.

### 2026-12-17 • dev25 và quản lý thiết bị

Đã dựng lại, kiểm tra ISO và log nhận từ builder tại artifacts/customos/novira-preview9-meta, builder tắt. Đọc docs/compatibility/novira-preview9.md. dev25 PID 20336 đang cài chỉ trên đĩa riêng /dev/vda, mã Ubiquity 2713. TTY nối tiếp 58224 caram, cwd /tmp/customos-qa. Kiểm tra bằng python -B tools/customos/vm-console.py --port 58224 --send "ls /dev/vda*;df -h /target; cat /tmp/customos-qa/installer-exit-code" --enter --wait 8. Không chạy lại khi còn hoạt động. Cửa sổ live đen sau khi chuyển TTY, kiểm tra lại sau khởi động lại Cinnamon thử nghiệm. Mã gói quản lý thiết bị và kết quả kiểm tra trong custom/drivers/README.md. Preview 9 cục bộ chưa qua cài/reboot. Đĩa QA office chỉ gắn sau cài đặt. Không merge hoặc xuất bản.

### 2026-12-17 • Preview 9 thử nghiệm cục bộ đã cài và boot đĩa

Mốc mới thay trạng thái đang cài ở trên. dev25 Live PID 20336 và installed PID 2500 đều đã thoát sau khi tắt bình thường. Builder đã tắt. Không tắt VM, không sửa worktree của task Bridge đang chạy riêng. Xem docs/compatibility/novira-preview9.md và artifacts/customos/novira-preview9-meta/dev25-installed.json. ISO artifacts/customos/NOVIRA-0.1-preview9-cinnamon-amd64.iso SHA-256 b268a66a46f48559aa4447e106538ef1c0032bac645ef8a702cddcacfeac90e9. Đã xóa riêng bản sao .part lỗi sau khi kiểm tra cả hai SHA. Không phát hành. Bản thân ISO chứa lab12.4, gói quản lý thiết bị thử ở artifacts/qa/p9/novira-device-manager_0.1~lab1_all.deb.

Lượt sau kiểm tra git log -5 --oneline codex/novira-bridge và git diff --stat 0f5311f codex/novira-bridge -- custom/windows-bridge, đối chiếu báo cáo mới, không merge tự động. Task độc lập khởi động lại sau 5b5ce2b, còn hoạt động khi kiểm tra b19c4d4. Zalo hiện cửa sổ trắng sau ánh xạ phông. Tiếp tục độc lập các app còn lại. Để thử lại hệ đã cài dùng ./tools/customos/start-customos-dev-qa.ps1 -Preview9QA -VirtualClock -Firmware uefi -Boot installed -IsoName NOVIRA-0.1-preview9-cinnamon-amd64.iso -DiskName customos-dev25-install.qcow2 -SerialSocket. Kiểm tra đúng VM trước khi dùng qa-credential.py type --profile preview9. Không chạy lại trình cài trên đĩa này.
