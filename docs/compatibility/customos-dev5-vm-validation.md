# CustomOS dev5 — build and Live evidence

## Build and package verification

Source/stage checkpoint981428e; unchanged runtime0.1.4~dev1 plus Live0.1.2~dev1. LiveDEB13d3a2f0cf0b9cb41b89ff7751ce740136e0b70f3343dda3fa99a91a20496087;25 Linux tests PASS15.878s (stale GPT cache, personal labels, real DPKG diversion/restore and copied-backup cleanup). Dev4 partition-name failure remains recorded, not relabeled to make it pass.

ISO artifacts/customos/CustomOS-0.1-dev5-cinnamon-amd64.iso,3,977,867,264bytes, SHA256a0564681996ba650efdcd05137b220dfac84b1e62fcced15ea05563e486185bb matched host/guest. Exact2076package manifest SHA256965abc3ef5319274fbdb3d4babbf6b252653c42ab0cb5fb80302e3bb06cdf5ce; removal policy unchanged0aa6db2b8b47d9c64f752397f7684d0079ac5e2dc632154760f0b311851a161b. verify-dev-iso.py PASS. Logs/manifests/bootrecords artifacts/customos/dev5-evidence/.

## UEFI Live

PASS smoke: normal UEFI DVD menu, new named64GiB customos-dev5-install.qcow2 and independent NVRAM,2vCPU/4GiB TCG, offline, no physical disks/shares. Live /cow overlay, banner/GUI wallpaper CustomOS, package Live0.1.2 queried. CasperMD5 ConditionResult=yes/Resultsuccess/ExecMainStatus0. Only active label hook50caramos_root_label plus preserved dot-suffixed backup; no hook49. Actual Ubiquity plugininstall.py609–626 confirms filenames with dots are excluded. Lab serial-getty manually started after normal boot; no kernel console argument edits.

## Installation and reboot

NOT RUN for exact dev5 ISO. Public QA helper transferred and hash matched8256e45e290597e597a536a1439903bf62761868fecb10c819a934e1eb11859d; accepted locale updated tovi_VN based on actual dev4 localechooser. Credential prompt was canceled with serial CtrlC BEFORE password/helper execution when quota observation reached5h9%/weekly40%. Then unsetQA_PASSWORD, no installer processes, lsblk showed unpartitioned64GiB vda. No partition writes or installation started; no install/reboot/GPT runtime PASS claimed.

Next: after live quota allows, boot this exactISO on the same still-blankdev5disk; verify blank target again; run full guarded QA install and wait for actual installer-exit-code0. Check root and GPT labels after coldboot, removal/diversion cleanup, normal kernel arguments, all qa-installed-branding.py checks and GUI. Do not reuse dev4PASS as dev5acceptance. Existing dev2/dev4 installed disks remain preserved. Physical hardware, SecureBoot, EFI-path migration/update/restore, full v0.1 acceptance remain separate NOTRUN/open gates.

Shutdown observation: after the Casper remove-medium prompt, the console showed sr0/loop0/SQUASHFS read errors while the CD was being removed. Screenshot artifacts/qa/dev5-remove-medium.png preserves this. Earlier Live MD5 service and host/guest SHA256 passed; the relationship to media ejection versus an image/runtime fault is NOT yet diagnosed. Do not suppress or label this benign/corruption without a fresh test and logs. Investigate this on resume before full dev5 acceptance.

## Exact dev5 installation completed

Guarded original Ubiquity backend returned exit0. Codec page was manually continued
unchecked; vi_VN seed accepted. Offline2vCPU/4GiB TCG installation to named64GiB
customos-dev5-install.qcow2 completed without installing any new NOVIRA candidate.
Live lsblk and direct blkid both confirmed filesystem labelCustomOS and GPT
PARTLABELCustomOS. EXT4 rootUUID4d7fb3b0-ad08-4136-9c04-d828a7a66fd2;
PARTUUID5d29c3a8-a5c6-4d09-a323-bd63516d5e11. This confirms label during installation,
not the full post-coldboot acceptance matrix.

Live systemctl poweroff reached Casper's observed remove-medium/Enter prompt.
Repeat screenshot dev5-shutdown-repeat.png shows failed cdrom.mount unmount and
successful rofs/target unmount. Enter acknowledged and QEMU process/port absence
verified. Original SQUASHFS read-error cause remainsOPEN; absence in one screenshot
is not proof of resolution. Evidence dev5-install-and-shutdown-serial.log and
screenshots in local artifacts/qa, not public binaries/logs.

Installed-mode VM started on same named disk/NVRAM with no ISO attached. Coldboot,
GUI login, read-only18check regression and normal reboot are still NOT RUN until
observed. No NOVIRA desktop/Plymouth visual or finalISO acceptance implied.

Coldboot withoutISO reached normalgreeter, screenshotdev5-installed-boot-progress.png.
Credential submitted, but desktop not visiblyready beforequota safetystop at5%.
No18check or subsequentdefaultreboot acceptance. ACPIpowerdown requested; verify
finalprocessabsence before nextlaunch. Preserveexactdev5disk/NVRAM asbaselinefixture.
