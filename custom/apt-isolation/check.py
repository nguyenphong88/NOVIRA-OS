"""NOV-001. Inspect standard APT source paths in an offline staging tree."""

import argparse
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


def inherited(uri):
    parsed = urlsplit(uri)
    if not parsed.hostname:
        raise ValueError
    host = parsed.hostname.lower().rstrip(".")
    path = unquote(parsed.path).lower().strip("/").split("/")
    return (host in {"ppa.launchpadcontent.net", "ppa.launchpad.net"}
            and path[:2] == ["vietnamlinuxfamily", "caram-os"])


def entries(source):
    lines = source.read_text(encoding="utf-8").splitlines()
    if source.suffix == ".list":
        for line in lines:
            line = line.partition("#")[0].strip()
            if line:
                match = re.fullmatch(r"deb(?:-src)?\s+(?:\[[^]]+\]\s+)?(\S+)\s+.+", line)
                if not match:
                    raise ValueError
                yield match[1]
        return

    fields = {}
    key = None
    for line in lines + [""]:
        if line.startswith("#"):
            continue
        if not line.strip():
            if fields:
                enabled = fields.get("enabled", "yes").strip().lower()
                if enabled not in {"yes", "no"}:
                    raise ValueError
                if enabled == "yes":
                    if not all(fields.get(k, "").strip() for k in ("types", "uris", "suites")):
                        raise ValueError
                    yield from fields["uris"].split()
                fields.clear()
                key = None
        elif line[0].isspace() and key:
            fields[key] += " " + line.strip()
        else:
            key, sep, value = line.partition(":")
            key = key.lower()
            if not sep or not key or key in fields or key.strip() != key:
                raise ValueError
            fields[key] = value.strip()


def source_files(root):
    apt = root / "etc" / "apt"
    parts = apt / "sources.list.d"
    main = apt / "sources.list"
    if any(p.is_symlink() for p in (root, root / "etc", apt, parts, main)):
        raise ValueError
    sources = [main] if main.exists() else []
    if parts.exists():
        sources.extend(p for p in parts.iterdir() if p.suffix in {".list", ".sources"})
    for source in sources:
        if source.is_symlink() or not source.is_file():
            raise ValueError
        yield source


def check(root):
    seen = False
    for source in source_files(root):
        for uri in entries(source):
            seen = True
            if inherited(uri):
                return 1
    return 0 if seen else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    try:
        status = check(parser.parse_args().root)
    except (OSError, ValueError):
        status = 2
    print(("NOV-001 no matching active URI in standard paths",
           "NOV-001 BLOCK inherited PPA enabled",
           "NOV-001 UNKNOWN empty, unreadable or unsupported sources")[status])
    raise SystemExit(status)
