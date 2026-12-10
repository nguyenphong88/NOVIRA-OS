# Final Casper package inventory

Standalone Linux build helper; not integrated into upstream repack scripts yet.
Run after all rootfs package operations have completed and before ISO md5sum/ISO
creation. Rootfs must be quiescent; this helper does not lock or repair APT/DPKG.

```sh
python3 manifest.py --rootfs /path/to/build/squashfs --casper /path/to/build/custom/casper
python3 -m unittest discover -s tests -v
```

Uses the host `dpkg-query --admindir=...` against the actual final rootfs database,
without chroot or target code execution. Only installed packages with an `ok`
error state enter the inventory; held installed packages remain. DPKG's
`binary:Package` supplies multiarch-qualified names. ASCII names and versions are
validated, duplicate or empty maps fail, and output is sorted deterministically.
Status/removal bytes are checked again after querying to detect concurrent edits.

Only `filesystem.manifest` is replaced, atomically through a same-directory file,
with mode0644 and fsync. Existing removal bytes are required and preserved exactly.
No desktop inventory is invented. Existing desktop/minimal removal policies fail
closed until their semantics have been explicitly implemented/reviewed. Symlink
status/output/removal and a symlinked DPKG admin path are refused. Casper output
must be outside rootfs, preventing accidental writes into the source filesystem.
`--check` performs the real query and validation without writing inventory.

This tool fixes inventory reporting; it neither installs/uninstalls packages nor
establishes installer, ISO checksum or boot acceptance. Those remain integration
checks. Baseline ISO/rootfs must remain unchanged; validate copies first.
