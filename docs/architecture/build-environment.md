# Build environment

Use a dedicated project-local Ubuntu 24.04 VM, not the Windows checkout for rootfs builds. Windows checkout currently has CRLF conversion and symlink placeholders. Linux must clone Git objects afresh with core.autocrlf=false and native symlink support.

Portable QEMU 10.2.0 was extracted without running its installer from cached official Stefan Weil installer qemu-w64-setup-20251224.exe. Its SHA512 matches https://qemu.weilnetz.de/w64/2025/qemu-w64-setup-20251224.sha512 :

`f37d9ee8f498879b7ca92a9959d30ce7971f9894f584de574f2ac6f5ba925a7265e9d8556d0f56bc75e4e384fc7cac6baed78a89c2e42cdbef109724f01ec16c`

This is a verified existing toolchain, not a claim it is the latest QEMU. WHPX initialization succeeded outside the restricted sandbox; sandbox probe returned access denied. No host feature was enabled. A paused accelerator probe alone does not establish a booting VM.

Ubuntu cloud base and manifest verification: [record](../upstream/customos-ubuntu-image-verification.md). pycdlib 1.16.0 was installed from PyPI into ignored artifacts/toolchain/python solely to author cloud-init seed media. It is a build-host helper, not a distribution runtime dependency.

Preparation: generate a unique project-only ed25519 SSH key under artifacts/vm (no hardcoded secret), run `python tools/customos/prepare-build-vm.py`, then `./tools/customos/start-build-vm.ps1`. The sparse virtual disk is 80 GiB logical, the VM uses 8 GiB RAM/4 vCPUs. This is the builder configuration, not the future 4 GiB reference desktop. Credentials and media remain ignored. Guest builder has guest-only passwordless sudo; SSH accepts the generated key only. Forwarded SSH/QMP bind loopback only. No physical disk, host share, clipboard or token passthrough.

Access from project root:

```powershell
ssh -i artifacts/vm/build_ed25519 -p 58222 -o UserKnownHostsFile=artifacts/vm/known_hosts builder@127.0.0.1
```

Record first SSH host fingerprint from VM serial console before accepting it. Graceful stop inside guest: `sudo poweroff`; preserve the sparse disk for continuation. Start script refuses another process using the same project QEMU executable.

Before build: clone the pinned CaramOS commit/submodule in guest, authenticate Mint ISO, inspect all downloaded executable installers, install guest build dependencies, record package/source/key manifests. Run original baseline with CI=1 and Cinnamon only; retain log and output checksum. No custom overlay is applied until original baseline builds. Installer QA later uses a separate clearly named virtual disk, not this builder disk.
