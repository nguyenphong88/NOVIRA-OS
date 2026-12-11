# CustomOS dev4 VM validation

Development ISO; full CustomOS v0.1 release acceptance remains open.

## Build and integrity

PASS: native source e4c9b6d; runtime0.1.4~dev1, Live branding0.1.1~dev1. Stage DPKG audit clean, mounts cleaned, initrd theme/logo gate passed. Exact manifest2076 SHA256639828ac0803f47cf8bb20424e39d31e7788a1e36f55eb1b0d6577598f2c2294. Compatibility release/codenames/IDs retained.

ISO artifacts/customos/CustomOS-0.1-dev4-cinnamon-amd64.iso,3,977,867,264bytes; SHA25651a4fe353c5066e292c0a106d998bb0dd5fc1a79ca43770f8b2ff996c5af1a71 independently matched host/guest. verify-dev-iso.py PASS exact manifest/removal policy and metadata MD5 coverage. Build evidence artifacts/customos/dev4-evidence/.

## GRUB diagnosis

On installed dev2, sh -x grub-mkconfig wrote ONLY /tmp/customos-qa/grub-proposed.cfg and generated CustomOS GNU/Linux. Drop-in trace overrides CaramOS distributor with CustomOS. Original installed grub.cfg was preserved. This proves current generator honors the drop-in; new install's generated title remains a separate runtime gate. Trace artifacts/qa/dev2-grub-trace-serial.log. No core GRUB patch was made on inference.

## Normal UEFI Live

PASS smoke: independent blank64GiB artifacts/qa/customos-dev4-install.qcow2 and separate NVRAM,2vCPU/4GiB TCG, network none, no shares/physical disks. UEFI DVD menu CustomOS observed, default kernel command unmodified. Live root /cow overlay and /rofs squashfs. TTY banner CustomOS0.1Preview, both installed branding package versions queried, GNOME wallpaper URI CustomOS. Casper MD5 unit ConditionResult=yes, Result=success, ExecMainStatus=0. Blank vda confirmed before any installer. Manual serial-getty startup is lab instrumentation in this Live session, not ISO enablement or altered kernel arguments.

## Installer and installed reboot

Normal desktop entry launcher: RUNNING pre-partition GUI check. Full install/backend exit, installed labels/GRUB, boot from virtual disk without ISO and installed desktop: NOT RUN until executed and recorded below. Original dev2 evidence disk remains untouched by this test.

## Installer run in progress

Normal gio launch of adapted ubiquity.desktop exercised customos-installer -> fixed root bridge -> original Ubiquity. Populated Vietnamese language page observed; Quit + confirmation executed. Backend/bridge processes absent and disk still blank before the next run.

Full run uses original Ubiquity --automatic with manual confirmation of selected Vietnamese language (locale preseed vi_VN.UTF-8 was rejected by localechooser, which selected vi_VN) and unchecked codec page in offline VM. It is a mixed automated/manual backend test. Public QA helper SHA25623408c3fb31a11bf798cb03a012940ea33c700cdb7a0860e65e2793d5d389356 matched host/guest; detached unprivileged waiter records actual exit status. Password passed via echo-off prompt/ephemeral environment, hashed preseed via stdin, no debug/password argv/plaintext seed file.

Created vda1 EFI512MiB and vda2 EXT4 root63.5GiB, rootUUID84aaf76d-018d-4951-9d33-8ef905a4a612. Copy began around13:24 guest local time. CustomOS slideshow/logo/version/Vietnamese content visually verified (dev4-install-copy02.png). No claim of completed install or reboot yet.

## dev4 installed results and GPT label regression

Installer exit0 verified, target DPKG audit clean; first UEFI boot from disk without ISO reached CustomOS greeter and graphical/TTY credentials succeeded. Temporary recordfail=1 was used only on the named QA disk to reveal the hidden menu; observed CustomOS0.1PreviewCinnamon logo/theme/menu. grub-editenv list was empty after successful boot. Subsequent sudo reboot with no menu flag reached the same greeter, evidence dev4-default-reboot-greeter.png. Kernel cmdline is normal rootUUID ro quiet splash, no diagnostic console/timer bypass.

Read-only acceptance checker: rootEXT4, filesystemlabel, TTY, GRUBtitles/theme/assets, OSdisplay/compatibilityID/runtimeversion, removal of threeLivepackages, DPKGaudit and installedLiveintegrityskip PASS. GPT partition label FAILED: lsblk, sfdisk read and blkid all reportCaramOS whilefilesystemlabelCustomOS. Installerlog proves49wroteCustomOS thenoriginal50overwroteGPTCaramOS; itslsblkcheckreadstale kernelpartitionmetadata because sfdisk deliberately uses --no-tell-kernel. Earlier synthetic test refreshedcacheimmediately and missed this realfailure. No manual partition rename applied to make the testgreen.

Correction in progress: Live0.1.2 replaces source-checked50 with one reversibleDPKGdiversion adapter; its .customos-upstream backup is not executable byUbiquity's no-dot hook selection. Preserveblank-label-only behavior and userlabels. Adapter cleansbothcopiedhookandbackup ininstalledtarget soLivepackagepurge cannotrestoreanunownedorphan. Tests nowmodelstaleGPTcache and actualtemporaryDPKG restore/missing-backup cleanup. Sourceprepared, newLinuxrun/build/ISOintegration/VMtestNOTRUN untilrecorded. Do not use dev4 asbranding-complete.

EFI observation corrects the old assumption: actual freshdev4installercreated firmwarelabelCustomOS and EFI/customos/shimx64.efi, and booted successfully. OS ID remainscaramos/version1.5.4.5. Adapter doesnot directlysetEFIpath, but changingdistributor/display affects upstreaminstallerbehavior. No migration fromexistingEFI/caramos wasexecuted; do notclaimpathunchanged. Existingdev2disk untouched.
