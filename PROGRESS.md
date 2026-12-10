# CustomOS progress — 2026-12-10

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
