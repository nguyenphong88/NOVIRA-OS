# Installer bridge validation

**DRAFT / NOT INTEGRATED.** Subsequent security review blocked the first revision: absent live-only enforcement and privileged GTK reading user HOME/config. Master added fail-closed boot=casper enforcement, root-owned privileged configuration, literal-path trust checks, original wrapper exec and removed the package's NOPASSWD grant. These subsequent changes are syntax-checked only; the 12-test result below applies to the prior revision. Updated Linux tests, sudoers validation, independent review and VM runtime remain required. Do not build/ship this as accepted functionality.

2026-12-09: headless Python unit tests executed as unprivileged `builder` in a separate directory on Ubuntu 24.04. No package installed, no guest/host system configuration changed, no UI or Ubiquity process launched by these tests. Root integration owns DEB build, sudoers validation and live VM acceptance.

The suite checks valid fixed-command user dispatch and environment sanitization; missing/remote/malformed display; explicit or LightDM fallback authentication; invalid owner/permissions/type/symlink; foreign bus/private runtime requirements; root SUDO identity/extra arguments; untrusted code ownership; and failed GDK probe preventing any installer execution. Mocked root tests never call real exec or change UID.

Run: `python3 -m unittest discover -s tests -v`.

Result: **12 tests passed** in 0.181 seconds on the final source/test revision. Headless success does not validate real GTK display, sudo command restrictions, package install/removal, installer completion or installed boot. Those remain NOT RUN for this package.
