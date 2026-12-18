#!/usr/bin/env python3
"""Build an isolated policy DEB without installing it or editing upstream."""
import argparse
import pathlib
import subprocess

PACKAGE = "customos-update-isolation"
VERSION = "0.1.2~dev1"
COMMANDS = ("caramos-ota", "caramos-ota-update", "caramos-ota-notifier",
            "caramos-ota-notices", "caramos-daily-wallpaper")
CINNAMON_MODULE = "/usr/lib/python3/dist-packages/caramos_ota_update/cinnamon_patches.py"
DIVERSION_PATHS = tuple("/usr/bin/" + name for name in COMMANDS) + (CINNAMON_MODULE,)
SYSTEM_UNITS = ("caramos-ota-check.timer", "caramos-ota-check.service",
                "caramos-ota-auto-update.service", "caramos-ota-boot-update.service")
USER_UNITS = ("caramos-ota-notices.timer", "caramos-ota-notices.service",
              "caramos-ota-auto-update-notify.path", "caramos-ota-auto-update-notify.service",
              "caramos-daily-wallpaper.timer", "caramos-daily-wallpaper.service")
CONDITION = "[Unit]\n# CustomOS owns distribution updates; package presence disables this upstream unit.\nConditionPathExists=!/usr/share/customos-update-isolation/active\n"


def write(root, name, data, mode=0o644):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8", newline="\n")
    path.chmod(mode)


def stage(root):
    root = pathlib.Path(root)
    write(root, "DEBIAN/control", f"""Package: {PACKAGE}
Version: {VERSION}
Architecture: all
Maintainer: CustomOS Project <customos@localhost>
Depends: dpkg (>= 1.19.0), python3, apt, gpgv
Section: admin
Priority: optional
Description: Local CustomOS distribution update isolation policy
 Blocks upstream distribution update entrypoints and optional notices/wallpaper.
 Keeps Mint/Ubuntu update services, APT sources, keyrings and other packages.
""")
    write(root, "usr/share/customos-update-isolation/active", "NOVIRA v0.1 local-only distro update policy\n")
    write(root, "usr/bin/novira-update-check",
          pathlib.Path(__file__).with_name("ota.py").read_text(encoding="utf-8"), 0o755)
    write(root, "usr/share/cinnamon/cinnamon-settings/modules/cs_noviraupdates.py",
          pathlib.Path(__file__).with_name("cs_noviraupdates.py").read_text(encoding="utf-8"))
    write(root, "etc/apt/preferences.d/customos-update-isolation", """# Only the distribution updater and App Center executable are isolated.
# No wildcard CaramOS package/source pin: Lotus and other PPA packages remain available.
Package: caramos-ota caramos-app-center
Pin: version *
Pin-Priority: -1
""")
    write(root, "DEBIAN/conffiles", "/etc/apt/preferences.d/customos-update-isolation\n")
    for unit in SYSTEM_UNITS:
        write(root, f"usr/lib/systemd/system/{unit}.d/50-customos-isolation.conf", CONDITION)
    for unit in USER_UNITS:
        write(root, f"usr/lib/systemd/user/{unit}.d/50-customos-isolation.conf", CONDITION)
    for command in COMMANDS:
        passive = command in COMMANDS[2:]
        write(root, f"usr/bin/{command}", "#!/bin/sh\n"
              "# CustomOS policy wrapper; original retained by package-owned dpkg-divert.\n"
              + ("[ \"${1:-}\" != --autostart ] || exit 0\n" if passive else "")
              + "printf '%s\\n' 'CustomOS: upstream CaramOS distribution updates/notices are disabled. Use Mint/Ubuntu Update Manager for base/security packages.' >&2\n"
              + ("exit 0\n" if passive else "exit 78\n"), 0o755)
    adapter = pathlib.Path(__file__).with_name("cinnamon_adapter.py").read_text(encoding="utf-8")
    write(root, CINNAMON_MODULE.lstrip("/"), adapter)
    paths = " ".join(DIVERSION_PATHS)
    # Preflight ALL diversions before changing any: do not adopt another package/local diversion.
    write(root, "DEBIAN/preinst", f"""#!/bin/sh
set -eu
case "$1" in install|upgrade)
 for path in {paths}; do
  owner=$(dpkg-divert --listpackage "$path")
  if [ -n "$owner" ] && [ "$owner" != {PACKAGE} ]; then
   echo "Refusing foreign diversion: $path ($owner)" >&2; exit 1
  fi
  if [ -z "$owner" ] && {{ [ -e "$path.customos-upstream" ] || [ -L "$path.customos-upstream" ]; }}; then
   echo "Refusing existing backup: $path.customos-upstream" >&2; exit 1
  fi
 done
 for path in {paths}; do
  dpkg-divert --package {PACKAGE} --add --rename --divert "$path.customos-upstream" "$path"
 done
esac
""", 0o755)
    write(root, "DEBIAN/postinst", """#!/bin/sh
set -eu
case "$1" in configure)
 # Never terminate an in-flight APT/DPKG operation. Integration must install offline,
 # before upstream jobs/user sessions start, and reboot before going online.
 if [ -z "${DPKG_ROOT:-}" ] && command -v systemctl >/dev/null 2>&1; then
  systemctl daemon-reload || true
 fi
esac
""", 0o755)
    write(root, "DEBIAN/postrm", f"""#!/bin/sh
set -eu
case "$1" in remove|abort-install)
 for path in {paths}; do
  owner=$(dpkg-divert --listpackage "$path")
  if [ "$owner" = {PACKAGE} ]; then
   dpkg-divert --package {PACKAGE} --remove --rename --divert "$path.customos-upstream" "$path"
  fi
 done
 if [ -z "${{DPKG_ROOT:-}}" ] && command -v systemctl >/dev/null 2>&1; then
  systemctl daemon-reload || true
 fi
esac
""", 0o755)
    readme = pathlib.Path(__file__).with_name("README.md").read_text(encoding="utf-8")
    write(root, "usr/share/doc/customos-update-isolation/README.md", readme)
    write(root, "usr/share/doc/customos-update-isolation/copyright", """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: customos-update-isolation
Source: CustomOS project source, custom/update-isolation

Files: *
Copyright: 2026 CustomOS contributors
License: GPL-3+
 This program is free software: you can redistribute it and/or modify it
 under the terms of the GNU General Public License as published by the Free
 Software Foundation, either version 3 of the License, or any later version.
 .
 On Debian systems, the complete text is in /usr/share/common-licenses/GPL-3.
""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, default=pathlib.Path("build"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    root = args.output / "package-root"
    # Never recursively remove a caller-selected tree: require a fresh stage.
    if root.exists():
        parser.error(f"stage already exists: {root}; use a fresh --output")
    stage(root)
    target = args.output / f"{PACKAGE}_{VERSION}_all.deb"
    subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(root), str(target)], check=True)
    print(target)


if __name__ == "__main__":
    main()
