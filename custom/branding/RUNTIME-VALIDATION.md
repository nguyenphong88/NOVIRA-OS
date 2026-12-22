# Branding completion validation — 2026-12-10

Executed as unprivileged builder in
`/home/builder/customos-branding-completion/revision-2`; no package installed into
the builder/baseline/staged rootfs and no boot-media files changed during this check.
Input template was actual pre-runtime CustomOS staged rootfs based on pinned
CaramOS1.5.4.5. Source normalized to LF in a separate transfer archive. Parent
controls Git and all integration/VM acceptance.

## Runtime0.1.2 coherent alternatives selection (latest evidence)

Final **18 Linux tests PASS,13.837s**, including actual temporary-root DPKG and
alternatives auto/manual/foreign/admin-change lifecycles. Final template was the
untouched pinned baseline. Actual rootfs has no original daemon config/defaults;
actual daemon strings show default.plymouth fallback.0.1.2 removes the forced
daemon Theme so administrator alternative choices are not overridden, and refuses
source templates with a conflicting defaults file or explicit Theme.

`custom/branding/build/completion-final/customos-branding-runtime_0.1.2~dev1_all.deb`

SHA256 `1551fc3d3ba19234a5f10a340a30dc66900a7452391cfc1cc0527ff8dee9fa39`,
independently matched on Windows. Native path:
revision-2/custom/branding/build/runtime-012-final/. Log tests-runtime-012.log is
beside the artifact. Runtime0.1.0/0.1.1 and their hashes below are historical;
Live0.1.0 and desktop0.1.1 hashes remain current. Actual rebuilt-initrd/boot gate
remains root-owned and NOT RUN during this check. Code frozen after this artifact.

## Runtime0.1.1 alternatives correction (superseded)

Parent's actual initrd check found0.1.0's daemon Theme config insufficient: the
Ubuntu initramfs hook reads the alternatives Value. Runtime0.1.1 now registers
and conditionally selects its own theme and restores prior ownership on removal.
Final source/build template switched to untouched pinned baseline rootfs after
the parent had installed0.1.0 into its stage; no source guard was relaxed.

**18 Linux tests PASS,13.643s**, including four real temporary alternatives-DB
checks (auto/manual restoration, foreign auto/manual preservation, administrator
choice after activation) plus the actual temporary-root package lifecycle and
existing branding checks. Final package independently matched on Windows:

`custom/branding/build/completion-final/customos-branding-runtime_0.1.1~dev1_all.deb`

SHA256 `081a3f7772f4f1d1a9ee12c086be67919f14bafe79a393b83b4511056dbdd099`.

Log: tests-alternatives-final.log beside the artifact. Native artifact is under
revision-2/custom/branding/build/runtime-alternatives-final/. Live0.1.0 and
desktop0.1.1 artifacts/hashes below remain unchanged. Runtime0.1.0 is superseded.
No actual rootfs, initrd or global alternatives database changed during this check.
Root still must upgrade/runtime-check and regenerate/inspect the actual initrd.

- Branding suite: **14 tests PASS**,11.156s. Includes actual source shape/compile,
  release compatibility field preservation, central raster palettes/dimensions,
  Driver Check help attribution, guarded Live entry routing, boot command
  invariance against actual staged BIOS/UEFI files, and real temporary-root DPKG
  install/reinstall/remove/purge plus unknown personal greeter refusal before
  diversion. Earlier12/14 runs are superseded by this final suite.
- Desktop suite: **6 tests PASS**,2.104s. Every key/range including GNOME URI/dark
  URI validated against actual compiled baseline schemas; temporary-root DPKG
  profile install/reinstall/remove/purge/abort/foreign/custom-profile checks.
- Three DEBs built without package installation. Windows hashes independently
  matched native guest hashes after SCP.
- Original raster logo/boot background visually inspected from actual generated
  PNG previews; no clipping in those source previews. This is not GRUB/Plymouth
  runtime display acceptance.

| Final artifact | SHA256 |
|---|---|
| custom/branding/build/completion-final/customos-branding-runtime_0.1.0~dev1_all.deb | b7620edc85f2079fe1e3c7377428436c5576b4827f327d4eb8209a19d6144549 |
| custom/branding/build/completion-final/customos-branding-live_0.1.0~dev1_all.deb | 4fafa51c9396d564772df4c608db0d217295c90e49b75d42821b3c8d6ab0ea4b |
| custom/desktop/build/customos-desktop-defaults_0.1.1~dev1_all.deb | a90f7f5b5336b3ca4408d3b426dbc800048c94321439593fcc100edd12d5e3a5 |

Logs copied beside the final branding DEBs: tests-final.log and
desktop-tests-2.log. Runtime package inputs.json records all exact adapted source
hashes. Earlier build/completion artifacts are superseded by completion-final.

Remaining **NOT RUN** gates: actual package installation/upgrade/removal on a
Live/installed disposable VM, brand/theme/initramfs boot, Plymouth password/error
messages, greeter appearance, new-user Cinnamenu schema activation and personal
icon preservation, installed GRUB generation, full guarded installer routing from
Casper desktop, Driver Check display and final metadata compatibility. Existing
users can retain explicit old wallpaper/icon values; no automatic user-config
rewrite is performed. Required initramfs and update-grub generation belong to
root's controlled integration, not these package scripts. No ISO installation,
physical-device, licensing-completeness or security-certification PASS claimed.

## Runtime0.1.3 first-login wallpaper correction — 2026-12-11

Dev2 Live exposed another writer: /usr/bin/caramos-theme-apply explicitly sets both
Cinnamon and GNOME background picture-uri after defaults load. Runtime0.1.3 adds
that exact source-checked executable to its existing reversible dpkg-divert policy,
removes only its wallpaper assignment/write block and leaves first-login marker,
theme and other setup unchanged. Existing personal configuration is never reset.

Actual Linux18 tests PASS in13.942s against untouched baseline rootfs
/home/builder/src/CaramOS/build/squashfs and ISO tree build/custom. Tests run in
/home/builder/branding-first-login; dependency Pillow10.2.0 and two libraries were
extracted from official Ubuntu APT packages into /home/builder/pillow-local,
without disrupting the builder's active unattended-upgrades DPKG transaction.
Earlier missing dependencies and wrong rootfs test invocation failed and were
corrected before this passing run. Log: custom/branding/build/runtime-013/tests.log.

Artifact custom/branding/build/runtime-013/customos-branding-runtime_0.1.3~dev1_all.deb
SHA256893c55092f20223f9b2bfa2f3041b63566530734e9e85acba82e88fdb2d8d4c7,
independently matched on Windows.

Actual Live GSettings/dconf check PASS using tools/customos/qa-firstlogin-test.sh:
separate temporary HOME/XDG_CONFIG_HOME and D-Bus session, both background schemas
inherit CustomOS default before and after adapted script; explicit test-personal
URI stays unchanged after removing only the temporary user's marker and rerunning.
Marker FIRSTLOGIN_DEFAULT_AND_PERSONAL_PREFERENCE_PASS in VM serial evidence.
The real logged-in user's config and the installing target were not modified.
Fresh ISO visual check and package integration/installed upgrade remain NOT RUN.
