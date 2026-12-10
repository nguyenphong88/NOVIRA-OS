# Update isolation validation — 2026-12-09–10 (Asia/Saigon)

## Revision0.1.1 (2026-12-10; supersedes desktop-trigger blocker below)

Source/build work remained exclusively in custom/update-isolation; no baseline,
installed guest system or QA disk was changed. Linux directory:
`/home/builder/customos-isolation-validation/revision-011`.

`python3 -m unittest discover -s tests -v`: **13 tests PASS** in4.723s, no skips.
The original eight lifecycle/APT tests now include the sixth Python-module
diversion and its byte restoration. Five adapter tests verify CLI/API filtering,
source drift rejection, symlink/writable-source refusal and the actual pinned
upstream trigger `main()`/ledger dispatch with only filesystem-writing migration
operations stubbed. That source integration verifies password/lunar/tray remain
selected while taskbar/wallpaper cannot be selected, not actual desktop rendering.
Initial fixture0664 permissions caused two failures under builder's umask; fixing
fixture mode0644 made the ownership test meaningful. Production check unchanged.

The retained upstream helper's actual native Linux hash matches the adapter pin:
`c5d11b85e99ba4c58199ca54c331bea43d25edbabc4f4152d8f770eb393c4138`.
It is executed from the bytes verified, bypassing old bytecode caches. Only the
wrapper helper is hash pinned; allowed migration implementations remain in the
pinned, APT-isolated CaramOS package and require review if it is manually changed.

Unsigned DEB built without root or installation:
`custom/update-isolation/build/customos-update-isolation_0.1.1~dev1_all.deb`.
Host `Get-FileHash` independently matched Linux SHA256:
`e12eb1f310c9e17150863171164ce4b3bf3d5cd273f1b8319b62c29bd99cd0d3`.
Uncompressed fsys tar hash:
`f56f180926d4c6444dcce516f03df0b924b506e2f0bda5d45d43bc02a37ddff4`.
Packaged adapter is root/root0644; maintainer scripts pass `sh -n`.

LF source hashes:

| File | SHA256 |
|---|---|
| build.py | 525b049441539f5005076aa3e722192d36f13b1d38e4fcd56d0dc8e2358bab21 |
| cinnamon_adapter.py | 3b973f77b7564e1e03921ebb674f05a254109620b47522a28686b6d889e3f56e |
| README.md | 12f946e7fd7c1b01286793592b2969ca622c75051534694690fd0ddd002c701c |
| tests/test_cinnamon_adapter.py | 891056be1cd053a6dddf01854d676fa73bb02523cd522bf2e02f04fbe6a55b12 |
| tests/test_policy.py | 241fa6676fab5ead6e139d3cac2d98f8bf74554f3d9e622629685d1f12f3b869 |

No installed VM upgrade, Python isolated-mode DPKG trigger execution, privacy
capture, migration filesystem mutations, desktop/keyboard behavior or package
rollback runtime acceptance. These remain release gates. Nemo refresh is
deliberately retained after source review because it only generates guarded
private resources from the installed library; its Xsession overlays must be
validated after a real Nemo upgrade. Read README for precise retained writes
and future overlay-ownership boundary. This is normal-updater policy, not a root
security boundary or complete OTA isolation certification.

## Historical0.1.0 evidence

Scope: new standalone package only. No installed builder system packages, baseline
rootfs or QA VM were modified. Linux validation ran as unprivileged `builder` in
`/home/builder/customos-isolation-validation`, Ubuntu 24.04 / Linux
`6.8.0-147-generic`, dpkg-deb 1.22.6 amd64.

## Executed

`python3 -m unittest discover -s tests -v`: **8 tests PASS** (4.270 s).

- Actual dpkg-divert temporary-root install/upgrade/remove restores original bytes.
- Foreign diversion at last path aborts before any earlier path changes.
- Existing backup is preserved and blocks installation.
- Abort-install restores an incomplete package-owned diversion.
- OTA/migration entrypoints refuse check/upgrade/auto/boot attempts (exit 78),
  notifier autostart exits quietly, with no upstream Python import/execution.
- Payload has no foreign sources/keyrings/settings or security/input/driver units.
- Actual dpkg installs, reinstalls, configures, removes and purges the DEB in a
  disposable temporary root (`--force-not-root --force-script-chrootless`);
  original bytes return and diversion records clear. Remove retains the pin
  conffile; purge removes it. Guest system package database is untouched.
- Actual apt-cache uses only synthetic package/status fixtures in another temp
  root: isolated OTA/App Center have no eligible candidate; newer `openssl`,
  `mintupdate` and `fcitx5-lotus` candidates remain eligible. No network fetch.

Initial synthetic APT fixture path/expected-candidate assumptions failed and were
corrected before the final passing run; those failures were not package-runtime
failures. Negative priority applies to installed version too, so candidate is
`(none)`, rather than the installed version.

`python3 build.py --output build/run-2`: **PASS**. Artifact independently hashed
after SCP to Windows:

`E:\customOS\custom\update-isolation\build\customos-update-isolation_0.1.0~dev1_all.deb`

SHA256 `790f8cc7c396b1efcc73efc49e6b50e65fcf7d6312a5d7e0f16b1b8f789e85aa`

Uncompressed `dpkg-deb --fsys-tarfile` payload SHA256:
`e7fdcf803bffcaeebe691a0d4bca489518d40fd0084ad26603a8587c1f21eb75`.

Source SHA256 at this build:

| File | SHA256 |
|---|---|
| build.py | 6e4adbc1f872eb70d44b9f0133526d42a8870f0f403488c14aba97f6981da0a2 |
| README.md | 1a64a935891454b02cb3bdcd8806d216b02b9df8a13a73d9f0a748927eabd319 |
| tests/test_policy.py | a7842e678870f10753f5d3792872dafa8553dfb773fc58fc9ebdf2105aecaea0 |

## Release gates still NOT RUN / BLOCKED

This package is ready for parent review, not release acceptance. Installed VM
unit conditions/reboot, online capture, explicit OTA attempts, real APT upgrade,
App Center lifecycle, Mint security updates, Lotus, Control Center and printers
remain NOT RUN. Integration must happen offline before desktop/OTA jobs start,
then reboot before network is enabled. No ongoing process is killed by scripts.

**Release blocker:** already-installed CaramOS OTA DPKG triggers still run its
Cinnamon/Nemo patch helpers after relevant desktop package changes. Parent must
resolve ownership/review behavior and test that security/desktop updates do not
overwrite CustomOS settings. Pins do not disable those local triggers. This
package also does not certify help/support/manual diagnostics endpoints.

Removal/purge can reactivate upstream defaults/timers after restart. Retained
original executables/direct Python imports, root overrides and explicit package
versions can bypass the policy; this is not a root security boundary. Full
installed-VM upgrade/rollback/privacy and network tests are required before RC.
