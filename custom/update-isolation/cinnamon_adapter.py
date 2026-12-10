"""CustomOS policy for the pinned CaramOS Cinnamon DPKG-trigger helper.

Retain guarded input privacy, lunar calendar and tray ordering restoration.
Do not restore CaramOS taskbar or wallpaper branding over CustomOS defaults.
The original is retained by a package-owned dpkg diversion. Fail closed on drift.
"""
from __future__ import annotations

import hashlib
import importlib.machinery
import importlib.util
from pathlib import Path
import sys

ORIGINAL_SHA256 = "c5d11b85e99ba4c58199ca54c331bea43d25edbabc4f4152d8f770eb393c4138"
ALLOWED_MIGRATIONS = frozenset({
    "20261120100200_lunar_calendar",
    "20261123120000_hidden_password_typing",
    "20261124180000_tray_icons_keep_their_place",
})


def _load_original():
    path = Path(__file__).with_name("cinnamon_patches.py.customos-upstream")
    if path.is_symlink() or not path.is_file():
        raise RuntimeError("retained Cinnamon helper is missing or a symlink")
    status = path.stat()
    if status.st_uid != 0 or status.st_mode & 0o022:
        raise RuntimeError("retained Cinnamon helper must be root-owned and not group/world writable")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != ORIGINAL_SHA256:
        raise RuntimeError("retained Cinnamon helper differs from the reviewed source pin")
    name = "caramos_ota_update._customos_retained_cinnamon_patches"
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    # Execute the bytes just verified, rather than a stale bytecode cache.
    exec(compile(data, str(path), "exec"), module.__dict__)
    original_restore = module.restore

    def filtered_restore(context, applied=None):
        selected = ALLOWED_MIGRATIONS if applied is None else ALLOWED_MIGRATIONS.intersection(applied)
        return original_restore(context, selected)

    module.restore = filtered_restore
    return module


def restore(context, applied=None):
    """Keep the migration import API, enforcing the same filter as the DPKG CLI."""
    return _load_original().restore(context, applied)


def main():
    try:
        return _load_original().main()
    except Exception as exc:
        print(f"CustomOS: Cinnamon restoration stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
