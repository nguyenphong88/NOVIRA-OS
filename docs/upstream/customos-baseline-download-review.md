# Baseline downloaded installer review

Date: 2026-12-09. CaramOS source commit: `0da43babd28467a667dfd05e55ad8fff3ac862c6`.

## Scope and result

Read the complete current hooks `0100-caramos-setup` and `0170-cinnamon-task17-spices`, and searched all build hooks for remote fetch/execute sites. Hook `0100` executes exactly one downloaded installer: Tela's `./install.sh standard` inside the rootfs chroot. Hook `0170` shallow-clones Cinnamon Delight theme/icon repositories and copies their contents; it does not run a theme installer. The Spice archives are copied as code/data; Cinnamon applets and Nemo actions may execute later during desktop QA, which needs a separate runtime review. The Lotus hook downloads an APT key and installs authenticated repository packages, not a remote shell script. APT package and key review is tracked separately.

Official source repositories inspected:

- <https://github.com/vinceliuice/Tela-circle-icon-theme>
- <https://github.com/DrMcC0y/Cinnamon-Delight>
- <https://github.com/DrMcC0y/Cinnamon-Delight-Icons>

Sparse clones are retained under `artifacts/upstream-audit/build-deps/`. Recursive Git tree-name inspection found no `AGENTS.md` in these three trees. No downloaded script or installer was executed during this review.

## Exact reviewed bytes

| Input | Identity |
| --- | --- |
| Tela repository HEAD | `ee3cf47bcb05c3d99a0860b54254d2ff3d1d2c69` |
| Tela `install.sh` Git blob/LF SHA256 | `9ccdd4c0b7141574dc894d6f7f060ddb9d446b2e8ba068e31ef108e9b8fba49c` |
| Cinnamon Delight HEAD | `85f5d21e53662213f2dc83d1a86672883ae50aa5` |
| Cinnamon Delight Icons HEAD | `65fdf32e45ee45f1cbf946e3f5b6c65b7ddf0467` |
| Tela master ZIP SHA256 | `9734020f5eb46d5f7f8c1f10165189ce1c49f583f19dc0444e3a1e69f7947c37` |
| Tela commit ZIP SHA256 | `264a4f9c150cb0599089cc7b1c2ba6ea880d3e01a5451a54173a362370ba4b41` |

The master ZIP was downloaded from the **exact hook URL**, <https://github.com/vinceliuice/Tela-circle-icon-theme/archive/refs/heads/master.zip>, and retained as `artifacts/upstream-audit/build-deps/tela-master-reviewed.zip`. It is 13,238,321 bytes, with 27,905 entries. No member had an absolute path or `..` path component. Its `Tela-circle-icon-theme-master/install.sh` exactly matches the reviewed LF hash. The other shell file is `release/make-release.sh`; it is not called by the installer or CaramOS hook.

The commit ZIP is retained as `tela-reviewed-ee3cf47.zip`. Its top-level directory differs from the hook's expected `...-master`, so it is not a direct replacement for that URL without adapting the build environment. SHA256 values above are local integrity records, not upstream signatures.

The Windows checkout converts `install.sh` to CRLF; its checkout hash `0a6b1191898ce1c3af75f5b577430e5de5c851c12a55400499ba5b6bd1cfbbce` must **not** be used to gate Linux/ZIP bytes. Exact reviewed LF bytes are separately retained as `tela-install-reviewed.sh`.

## Installer behavior reviewed

Tela's 312-line `install.sh` was read in full. With root and the fixed `standard` argument used by CaramOS, it selects `/usr/share/icons`, uses the fixed name `Tela-circle`, and creates/replaces `Tela-circle`, `Tela-circle-light`, and `Tela-circle-dark`. It copies local icon data, adjusts theme metadata/colors using sed, creates relative symlinks and runs the installed `gtk-update-icon-cache`. Existing same-name theme directories are removed with `rm -r`. Other configurable destination/name arguments exist but are not passed by CaramOS.

No `curl`, `wget`, `eval`, sourced subordinate script or recursive script execution appears in this installer. It uses system Bash/coreutils/lsb_release/icon-cache tools. The installer itself has no network operation. This review supports running **those exact installer bytes** inside the disposable guest build rootfs; it does not certify every icon/font file, dependency license, future master revision or every desktop runtime component.

## Keeping upstream source unchanged

Pre-reading a mutable master branch does not guarantee that a later download contains reviewed bytes. `tools/customos/guest-wget-guard.sh` provides a temporary guest-only build-tool guard. It forwards arguments to `/usr/bin/wget`; for the exact Tela master URL it requires the exact `/tmp/tela-icons.zip` output path, hashes the actual downloaded ZIP and requires the exact reviewed master ZIP hash above, extracts `install.sh` via `unzip -p`, and also compares its SHA256 to the reviewed LF hash **before wget returns success to the hook**. A mismatch deletes the known temporary output and records rejection. This prevents that hook from executing an unreviewed installer or extracting different archive content; the hook otherwise handles failed downloads nonfatally, so the master must independently require a verified audit marker and no rejection before repacking. A failed audit write also rejects the download.

The guard is intended only as a temporary `/usr/local/bin/wget` inside the guest rootfs during the staged upstream `--customize-only` invocation. It must be removed before `--repack-only`, along with its audit evidence from the payload after copying the evidence out. Root source and submodule Git identities must remain unchanged. `--prepare`, `--boot-only`, `--customize-only`, and `--repack-only` are inspected upstream modes, not replacement build implementations.

**Audit-file lifecycle:** hooks and customization clean `/tmp/*`, so the guard writes both temporary files and durable `/var/log/customos-build-download-audit.txt` / `/var/log/customos-download-rejected`. The master must copy durable evidence outside the rootfs, require the expected VERIFIED hashes and no durable rejection, then remove the guard and all its temporary/durable evidence from the rootfs before repack. A missing marker is a failed review gate, not PASS. Audit content includes only known URL labels, fixed output path, hashes and fixed rejection reasons; forwarded wget arguments are not logged.

This is an **unchanged-source baseline with a disclosed download review guard**. It is not a reproducible or fully dependency-pinned baseline: other master archives, theme HEADs and APT inputs remain mutable. Before release, establish a complete lock/cache manifest and runtime code/license review. No baseline build or ISO test result is asserted by this document.

## Verification of the guard

`bash -n tools/customos/guest-wget-guard.sh` passed using Git for Windows Bash. Real network acceptance/rejection tests subsequently passed in the builder guest; see [guard integration tests](customos-download-guard-tests.md). Actual chroot invocation and removal from the final ISO payload remain the master's baseline harness checks.
