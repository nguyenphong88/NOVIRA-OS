# Windows Bridge 0.1~lab1

Build with bash build.sh on Linux. Install only on an offline disposable child disk. Enable i386 in that guest first. Simulate the transaction against the actual installed status and verify packages before applying. The builder simulation used the Preview 3 rootfs status and Noble main, universe, restricted and multiverse including updates and security. It needs 138 upgrades including libc6 and systemd, 110 new packages and no removals. Never apply directly to the installed reference or host.

As the regular desktop user run novira-bridge-associations enable to test Nemo double click. Use novira-bridge-associations restore before removal. Preserve existing user overrides. Check all six MIME handlers, cancellation, malformed inputs, trusted EXE and MSI, then reboot and restore. No implicit activation at package install.

This prototype reads PE machine flags and checks only the compound-file header for MSI. It does not verify publisher, classify EXE installers or support multi-file installers. Confirmation binds to a temporary copy. Prefixes are keyed by exact file hash, so a new version gets a different prefix. No installed-app shortcuts yet. The launcher requests isolated namespaces and no network via bwrap. X11 remains shared and the desktop session is sensitive. Use only trusted samples in an isolated VM. Do not disable AppArmor or host restrictions if namespaces fail. Verify Wine child lifetime, actual X11 access and MSI handling before integration.

Tests cover argument construction, basic identification and mocked association rollback only. The earlier successful 7-Zip tests ran Wine directly.
