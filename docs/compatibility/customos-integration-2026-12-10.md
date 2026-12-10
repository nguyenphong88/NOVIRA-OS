# CustomOS integration evidence — 2026-12-10

Development QA only. Baseline ISO/rootfs remain unchanged. Separate installed QA overlay `artifacts/qa/customos-bios-integration.qcow2` backs onto the stopped baseline disk. Live tests use original ISO plus a separate read-only package CD; no NIC/host shares/physical disks.

| Executed check | Result and scope |
|---|---|
| Repeat original installed BIOS boot | Reached LightDM and serial login, DPKG audit empty. Previous intermittent timer panic remains OPEN; not stability certification |
| Integrity policy installed | Actual install/remove/reinstall succeeded on overlay; unit start returns Result=success, ConditionResult=no rather than failed. Branding data lifecycle also executed |
| Integrity policy Live | Exact boot=casper condition succeeded. Actual original ISO checksum scan finished with no errors, ConditionResult=yes, Result=success |
| Guarded launcher | Packaged launcher refused installed root with the expected Live-only message. Diagnostic exit-code echo was incorrectly expanded by PowerShell, so that echo is not exit-code evidence. Actual Live launcher reached Vietnamese Ubiquity welcome page. No new disk installation performed by this test |
| Launcher interaction limitation | Startup OEM/locale probes were slow; welcome-window mapping is not full wizard/cancel responsiveness acceptance. Diagnostic renderer/wizard/launcher ended with scoped TERM after UI cancellation had not completed; no disk action had started |
| Branding adapter | Actual Live DPKG install, diversion and relative symlink correct. Installed HTML rendered in WebKitGTK4.1 at752x442, Vietnamese typography/logo/text visible; no external content required. Not a full six-page/actual installer-progress rendering acceptance |
| Catalog/UI0.1.0 | Actual Live packages installed with empty DPKG audit. App Center restarted and opened local recommendation picker offline; CustomOS logo/title present. Remaining Live-warning CaramOS text found and fixed in UI0.1.1 source/build tests; final0.1.1 GTK display still NOT RUN |
| UI upgrade attempt | Package-CD change was refused because medium was locked; old CD was reinstalled unchanged. No0.1.1 runtime upgrade PASS claimed.0.1.1 is in the separate native rootfs stage |
| Desktop defaults | Actual package install succeeded. Fresh empty XDG_CONFIG_HOME queries show left Start/grouped list, CustomOS SVG wallpaper and remember-recent-files=false. Existing Live session/user values retain priority; actual new-login layout/shortcuts/user override lifecycle NOT RUN |
| Update entrypoints | Actual installed wrappers caramos-ota/check and caramos-ota-update both return78. APT policy keeps mintupdate/fcitx5-lotus candidates while exact OTA/AppCenter candidates are none. Full online capture/security upgrade/trigger rollback remains NOT RUN |
| Vietnamese GTK | Actual Fcitx5 remote reports lotus; inherited GTK_IM_MODULE=fcitx. QEMU types ASCII Telex `Tieengs Vieetj`, GTK field records Unicode `Tiếng Việt`. GTK smoke only; VNI/Qt/browser/Craft/printing matrix NOT RUN |

Evidence under `artifacts/qa/`: baseline-repeat-boot-health.txt, integration-policy-install-result.txt, integration-lifecycle-start.txt, integration-lifecycle-tail.txt, live-package-install-*.txt, live-policy-render-launch-health.txt, live-integration-complete-serial.log, live-desktop-policy-values.txt, live-update-policy-smoke.txt, gtk-vietnamese-result.txt. Screenshots: baseline-repeat-login.png, live-customos-slideshow-03.png, customos-app-center-offline-02.png, gtk-vietnamese-typed.png. Some serial responses continued after a helper timeout; complete chardev log is the owning evidence, not an empty poll result.

## Native development stage

Full-history native checkout `/home/builder/src/CustomOS` plus local pinned App Center clone. Baseline copied with Linux permissions/symlinks to `build/customos/{squashfs,custom}`. Eight reviewed unsigned development packages verified against SHA256SUMS and installed offline. DPKG audit empty; final manifest2074 entries, SHA256 `93f9593f128a1f692ddfee793cb6e3aa97d34d04917bff9b2d4eb8f15f0d444a`. Explicitly add only customos-installer and customos-branding-ubiquity to Live removal policy; persistent data/policy/UI/desktop packages remain. New removal SHA256 `d1d9aa213049623ac70168e0fc02f9572300413bea306a0267e19e0da3c70714`; baseline policy backup retained. Metadata generation itself preserves the supplied removal policy.

Development repack reuses upstream squashfs/xorriso functions. Only upstream seam added is optional ISO_VOLUME_LABEL; default CaramOS behavior retained. First repack stopped before output because SCP/export used CRLF; explicit LF attribute/archive byte validation fixes native transfer. Build log `/home/builder/custom-repack.log`; final ISO/checksum/boot testing must be recorded after actual completion.

This does not accept CustomOS v0.1. Open gates include signed catalog/LKG trust, ArtCraft installation/update/removal/background/Office compatibility, Timeshift update/restore, Lite/Standard controls, full licensing, complete branding and VM installation/reboot of the resulting CustomOS ISO. No publication or GitHub push.

## Development ISO artifact

Build completed with DEVELOPMENT_ISO_BUILD_COMPLETE. Host independently matched SHA256 00618167376d530266e9a7cdd9d0356d4ea69d1641d3995c340c4b3f4351306a; 3,986,829,312 bytes. Artifact artifacts/customos/CustomOS-0.1-dev-cinnamon-amd64.iso; SHA256SUMS plus build/integration/boot records in that directory. verify-dev-iso.py read actual ISO manifest2074 entries and exact reviewed policy hashes; metadata MD5 coverage PASS. Actual packed squashfs reads confirm CustomOS dconf profile, branding and UI0.1.1 live_session_notice. BIOS/UEFI boot records present. First new-ISO normal UEFI boot started on a separate named64GiB customos-dev-install.qcow2, no network; boot menu and Plymouth reached, desktop outcome pending. Boot menu/Plymouth remain upstream branding and are not accepted as final CustomOS branding. No installed-disk acceptance or physical-hardware test for this ISO.
