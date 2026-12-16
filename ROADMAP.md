# NOVIRA roadmap

Current status and priorities: [Preview 7 review](docs/architecture/novira-progress-review.md). dev5 installed checks and reboot verified on dev6 overlay. Preview 7 Live reached Cinnamon, pending disk installation. Bridge lab10 under test. The following table is an archived plan, superseded for current status.

## Historical order, 2026-12-11. Historical evidence remains CustomOS-named; requirements recorded are not implementation acceptance. Read PROGRESS.md and exact artifact reports before resuming a VM.

| Order | Work and gate | Current evidence / state |
|---|---|---|
| 0 | Preserve unchanged-source CaramOS baseline, pinned source/history and audits | Build complete; BIOS/UEFI Live and BIOS installed boot evidence recorded; 4 GiB idle sample recorded in TASKS. Full license/dependency inventory and stability limits remain open. Baseline build gate is met. |
| 1 | Close exact dev5 regression: Live/checksum/install/GPT/cleanup/cold boot/reboot; diagnose shutdown reads | Dev4 UEFI install/reboot/GRUB visual passed but GPT name failed. Live0.1.2 fix has 25 Linux tests; dev5 build/hash/metadata/UEFI Live passed. Exact dev5 install/reboot/GPT runtime NOT RUN. Post-ejection sr0/loop0/SQUASHFS errors OPEN, not proven benign or corruption. |
| 2 | Windows-10-inspired Cinnamon desktop and NOVIRA identity together | Existing CustomOS adapters/partial runtime evidence reusable. Full taskbar/Start/Nemo/Settings/shortcuts/light-dark/profile acceptance OPEN. Reconstruct layered assets from documented references; supplied raster concept is not historically verified. Small packaged offline wallpapers; preserve personal choices. |
| 3 | VM desktop/branding validation: 2 vCPU/4 GiB, 1024x768 and 1920x1080 | New NOVIRA functional/visual/animation/performance checks NOT RUN. Verify static fallback and no boot wait for animation. |
| 4 | NOVIRA Plymouth/installer integration and next ISO, then exact install/reboot | NOT RUN; preserve earlier fixtures/logs, create distinct artifact. No release based only on assets/static tests. |
| 5 | Complete v0.1 applications/input/performance/update/recovery gates | Catalog/UI/recipe foundations and scoped input tests exist. Full ArtCraft lifecycle/Craft format tests, audited Mister Download Manager, signed catalog/LKG, channel isolation, Timeshift update/restore and workload measurements OPEN. |
| 6 | Windows Bridge Phase 1 independent DEB, then validated ISO integration | Real implementation authorized after base stabilizes: upstream audit, MIME/Nemo double-click, native confirmation, Wine/per-app prefixes/menu shortcuts. New acceptance NOT RUN. Phase 2/3 must not delay first stable ISO. |
| 7 | Bridge Phase 2 | Tested allowlisted/versioned profiles, dependency management, application manager/repair/diagnostics and signed profile updates. NOT RUN. |
| 8 | v0.2 and Bridge Phase 3 | Complete Update Center/channels/release pipeline, encrypted Restic personal backups, Recovery USB; application-data backup/restore, advanced accounting compatibility and token research. PLANNED. |
| 9 | v0.3+ and other desktop styles | Recovery Center/Reset/full images, optional recovery partition/Btrfs research; Windows 7/11 styles later. DEFERRED. |

Detailed new scope and acceptance IDs: [NOVIRA requirements](docs/architecture/novira-requirements.md). Existing [update/backup/recovery ledger](docs/architecture/update-backup-recovery-requirements.md) remains applicable; newer ArtCraft + Mister exception supersedes older ArtCraft-only wording. Live wallpaper via App Center is future optional work, not a v0.1 cloud dependency or daemon.

No phase is accepted solely by source inspection or fixture tests. Exact-artifact VM evidence, physical hardware validation and Secure Boot are distinct claims. v0.1 is not complete. Keep Mint/Ubuntu security updates, preserve original release criteria and checkpoint at milestones under the live quota stop rule.
