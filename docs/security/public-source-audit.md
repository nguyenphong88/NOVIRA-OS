# NOVIRA public source preflight

## Preview 10 R5 source update · 19 December 2026

The public repository is now independent. The original fork and first upload checks below are historical. The source destination remains `nguyenphong88/NOVIRA-OS`, branch `codex/novira-desktop`. The public starting commit for this review was `09d0c08`. GitHub Actions was disabled and the release list was empty at preflight.

Review the entire outgoing commit range, including intermediate blobs. Exclude local resources, build outputs, VM files, installers, QA captures and credentials. The apparent inline credential in the OTA URL validation test is a deliberately invalid example. The existing public certificate and test fixture files are unchanged. No workflow, submodule pointer or upstream license changes are needed.

Only the reviewed inventory reader from the independent Bridge work is included. The original R5 reader is preserved at `7b22ca1`; its replacement is the qa2 source. The experimental Bridge worktree, its QA dependencies and the image itself are outside the publication scope. Public source checks do not establish ISO security or redistribution clearance.

## Historical preflight

Snapshot: 2026-12-11, root HEAD `68c53342b12cd0aa8fa8f38b042a27c91cedf96f`. Working changes continued concurrently; repeat this preflight on the final commit and intended ref before pushing. Publication was approved for source code only, in the designated NOVIRA GitHub repository. The approval included creating that repository if necessary. The release coordinator handles publication. This report does not authorize ISO, VM, evidence-artifact or secret publication, or upstream messages/pushes.

## Scope and execution

- Root tracked inventory: 3,979 paths at the first observation. Read `.gitignore`, `.gitmodules`, license notices and all six inherited workflow files.
- Scanned `git rev-list --objects --all`: 9,882 reachable objects, 5,664 blobs, 150,477,652 uncompressed blob bytes. Used `git cat-file` byte-pattern inspection; emitted only categories, counts and filenames, never matching credential/key contents.
- Patterns: private-key PEM/OpenSSH armor, GitHub PAT/token shapes, AWS access-ID shapes, OpenAI project/service-token shapes and quoted credential assignments. This bounded pattern scan is not proof that every possible secret, personal datum or binary payload is absent.
- Root HEAD alone had 9,081 reachable objects. All-ref scope can include unrelated remote branches/tags/stash; do not publish every ref. Scan the exact chosen source branch and final staged changes again.
- App Center is a gitlink at `2ff73bb661424c253ba75f758a4896db6b18abd5`, URL `https://github.com/VN-Linux-Family/CaramOS-app-center.git`. Separately scanned its HEAD history: 1,370 blobs, 33,423,322 bytes; no private-key/GitHub/AWS/OpenAI high-confidence pattern hits. Root-tree scanning alone does not inspect submodule objects.

## Findings

| Area | Observed result | Required action / limitation |
|---|---|---|
| Tokens | Zero GitHub, AWS access-ID or OpenAI project/service-token shape matches across scanned root history | Recheck final publish commit/ref and new source, including any independently published submodule changes. Other token formats are outside this scan. |
| Private-key armor | Six paths matched, all byte-identical at HEAD to the public upstream pin: vendor ed25519 documentation/PKCS8 test fixtures, ureq HTTPS test and OTA redaction test | These are public documentation/test vectors, not newly generated NOVIRA signing/SSH keys. Preserve test context; do not reuse fixtures as operational secrets. |
| Credential assignment heuristic | Three historical matches in `packages/caramos-ota/tools/vm-dev.sh` contain shell expansions; no corresponding current-HEAD match with that pattern | Heuristic hits are not evidence of a live hardcoded credential. Values were not printed. Public upstream inheritance does not excuse future hardcoded credentials. |
| Sensitive filenames | PEM paths are vendor test vectors, a protocol-example certificate and public trust-chain certificates. No `.iso`, `.qcow2`, `.dpapi`, private SSH basename or `.env` path matched the root reachable-filename pattern | Inventory is path-based; final content scan is still required. Public GPG trust-key files are not private signing material merely because they end in `.gpg`. |
| Local artifacts | `/artifacts/`, CustomOS/Mint/CaramOS ISOs and VM-local environment paths are ignored | Do not force-add ignored files. Do not push with mirror/all-ref options or include generated keys/VM logs. A separate final source manifest should identify deliberate generated assets. |
| Blob sizes | Largest all-ref blob 6,823,140 bytes (`novira_materials/06_loop_preview.gif`); no reachable blob above 100 MB | This material blob is **not reachable from the audited HEAD**; HEAD tracks no `novira_materials`. A narrow branch push can exclude it. Avoid publishing unrelated refs that contain unclear materials. Largest non-material observed blob was a 4,150,381-byte upstream screenshot. |
| Workflows | `build.yml` triggers on main/develop pushes, v* tags, PRs and manual dispatch, with `contents: write`; builds Cinnamon and Xfce, release/upload paths. Other files include R2 and SourceForge uploads plus scheduled captdriver/fcitx5/veyon jobs | Before source publication, disable or explicitly guard inherited build/release/upload/scheduled jobs for the NOVIRA repository. No tags/ISO release/upload or upstream-service activity is authorized by source-push permission. Missing secrets alone is not an adequate policy guard. |

Private-key match paths (public upstream test/documentation content):

- `packages/caramos-business/agent/vendor/ed25519-dalek/src/lib.rs`
- `packages/caramos-business/agent/vendor/ed25519/src/pkcs8.rs`
- `packages/caramos-business/agent/vendor/ed25519/tests/examples/pkcs8-v1.pem`
- `packages/caramos-business/agent/vendor/ed25519/tests/examples/pkcs8-v2.pem`
- `packages/caramos-business/agent/vendor/ureq/tests/https-agent.rs`
- `packages/caramos-ota/tests/test_redaction.py`

## License and attribution assessment

| Component / material | Source evidence | Boundary |
|---|---|---|
| CaramOS source | Root GNU GPL v3 text; README GPL-3.0 notice; `packages/caramos-ota/debian/copyright` GPL-3+ with Vietnam Linux Family copyright/source URL | Preserve license/history/notices and identify NOVIRA as a derivative. A top-level license does not relicense every bundled dependency/asset. |
| App Center | Its LICENSE/debian copyright declares GPL-3+; icons have separate owners/trademarks, including proprietary application logos | Preserve gitlink/provenance, component notices and icon exceptions. Source publication is not blanket permission to redistribute proprietary applications/icons as new NOVIRA identity. |
| Dark theme | OTA copyright explicitly credits DrMcC0y/Mint-Relaxed/Cinnamon-Delight under GPL-3+ and upstream dark re-tint | Retain credits. `CaramOS-Light` source/license provenance and any later Windows-inspired theme still need an asset-specific inventory; do not assume the B00merang reference theme was imported. |
| Vendored Rust/Python packages | Numerous MIT/Apache/BSD/Unicode/GPL and other component license files remain in tree; pyHanko vendor notices are present | Preserve component license files; complete dependency inventory before ISO redistribution. Do not replace them with a single NOVIRA license. |
| Downloaded icons/cursors/fonts | Existing hooks fetch Tela, Bibata and Be Vietnam Pro; earlier security audit records mutable sources/license-retention gaps and Microsoft font-EULA preseed | Scripts being public does not complete binary/font/ISO redistribution compliance. Pin/review dependencies and retain their notices before a release; no Microsoft commercial assets in NOVIRA branding. |
| ArtCraft / Mister | Integration requires their own upstream audits. Existing ArtCraft audit identifies separate brand/trademark terms | Plain application naming/generic icons until logo rights verified. Do not claim root GPL relicenses an upstream launcher or logo. |
| Supplied NOVIRA materials | README explicitly identifies raster/AI concepts, reconstructed approximate layers, unverified historical accuracy; no independent material-license/provenance declaration found | **OPEN rights/provenance item for publishing these materials.** Preserve locally. Resolve rights/license or exclude from the actual published branch/history; removing only a HEAD file is insufficient if it is ancestral. Current audited HEAD does not contain these materials. |
| New NOVIRA source/assets | We intend to publish open source and credit upstream contributors | State an explicit license for project-owned code/original assets and preserve all third-party exceptions. We cannot grant rights to third-party material beyond the terms of its license. Do not assert a full ISO license-compliance PASS from this source audit. |

## Publication gates

1. The release coordinator verifies the approved destination and exact source revision. Never push all branches or tags or rewrite upstream history.
2. Guard inherited automation so source publication cannot release/upload ISOs or invoke upstream operational services.
3. Add clear derivative attribution and project-owned license notices; preserve all upstream/component exceptions. Exclude unresolved materials from the actual source history being published or document a valid rights/license resolution.
4. Scan final tracked/staged/history content and large blobs again after integration, confirm ignored artifacts remain outside the public ref, then publish only the authorized source.

Status: audit executed for the snapshot above; final-ref publication preflight, workflow guards and unresolved material licensing remain **OPEN**. No public repository creation/push was performed by this audit agent.

## Publication verification after source checkpoint

Public fork nguyenphong88/NOVIRA-OS created and verified isFork=true with parent
VN-Linux-Family/CaramOS; Actions disabled before NOVIRA source push. Default branch
codex/novira-desktop, source6216d5e. No tags/allrefs/mirror pushed. Root README,
LICENSES, original README copy, preserved GPL text and source-specific Commons
provenance are present. Staged preflight scanned57paths: no private-key/token
markers or files over10MB. artifacts and novira_materials were absent from index;
unresolved concepts remain local/ignored. These checks establish scoped source
publication, not full downloaded ISO/license compliance or absence of all possible
secret forms. Later source checkpoints must keep the same publication boundaries.
