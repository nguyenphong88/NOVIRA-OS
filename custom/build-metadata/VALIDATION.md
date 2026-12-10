# Inventory helper validation — 2026-12-10

Status: source prepared and tested, **not integrated** into the ISO build.
No baseline rootfs/ISO metadata was changed. No package or host tool installed.

Executed on existing isolated Ubuntu24.04 builder via SSH58222, unprivileged
`builder`, directory `/home/builder/customos-metadata-validation/source`:

`python3 -m unittest discover -s tests -v`: **7 tests PASS**,0.214s.
Fixtures use actual Linux dpkg-query with held/installed multiarch packages,
epoch/prerelease versions, residual-config and unpacked stanzas. Checks include
deterministic repeated bytes, removal-byte preservation, no desktop creation,
mode0644, dry-run absence of output, unsupported policy rejection, symlink refusal,
malformed/empty/duplicate/error-state rejection, output-inside-rootfs rejection,
and failed real dpkg-query preserving prior manifest without temporary residue.

`python3 tests/validate_baseline.py`: **PASS** actual read-only inventory query
against `/home/builder/src/CaramOS/build/squashfs`. Output exists only in
`/home/builder/customos-metadata-validation/baseline-casper`; report in sibling
`baseline-validation.json`.

- Installed entries2066; independent parsing of actual DPKG status equals generated
  package/version map exactly; actual LibreOffice installed entries0.
- Repeated generated manifest SHA256:
  `2d23240a8e960d3e2d5e6baac8373149a288ca0e5050f719cdb6b87bf28c594f`.
- Removal policy copied byte-for-byte and unchanged SHA256:
  `82f08134d51095444fdcf061447e12c9d1203fa30e7f3c8004ee886b89418f0d`.
- Baseline original full manifest remains unchanged SHA256:
  `f1bc9b3661365f4d0e6fecc19aba043e75569ab2ff88395b82bdc840dc5f9a36`.
- Baseline DPKG status remains unchanged SHA256:
  `23e7c9b2e73031052fe0289e700a4b6ed2b4b86d70bbe78d58d37c6a6c1c9471`.
- Desktop/minimal policy files remained absent. Original baseline is still stale;
  successful output in validation directory does not retroactively fix that ISO.

Linux LF source SHA256:

| File | SHA256 |
|---|---|
| manifest.py | 0f4e06201d9181e730f96a276cefc72bdcc6ac4d03534a9d2793bb7f446e0e0d |
| tests/test_manifest.py | 43d837fd1e65c6c054c378b96258b47cdb36602a211d71f103c7451b472bb39a |
| tests/validate_baseline.py | b769a091de8f39c2c76b0654644de4a4ffe8f7805b0a17ea382ba614bbc5fbc4 |

Root integration must run after final rootfs package changes and before md5sum /
xorriso, preserving reviewed removal policy, then compare packed/ISO inventory and
complete VM installation/reboot. All new CustomOS ISO/installer runtime checks
remain **NOT RUN** by this module. Concurrent APT/DPKG operations are unsupported;
run only after build transactions stop. Legacy desktop/minimal policy semantics
are intentionally unsupported and rejected, rather than guessed.
