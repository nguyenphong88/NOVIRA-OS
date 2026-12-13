"""Read offline APT metadata in the installed VM. Do not refresh or install packages."""
import json
import os
from pathlib import Path
import subprocess
import sys


def main():
    if os.geteuid() == 0 or os.uname().nodename != 'customos-qa':
        raise SystemExit('Expected a non-root QA guest account')
    import apt
    import apt_pkg
    cache = apt.Cache(memonly=True)
    report = {}
    for name, threshold in json.loads(Path(sys.argv[1]).read_text()).items():
        pkg = cache[name]
        current = pkg.installed
        candidate = pkg.candidate
        report[name] = {
            'installed': current.version if current else None,
            'source': current.source_name if current else None,
            'candidate': candidate.version if candidate else None,
            'meets_threshold': bool(candidate and threshold and
                                    apt_pkg.version_compare(candidate.version, threshold) >= 0),
            'origins': sorted({(o.origin, o.archive, o.trusted) for o in candidate.origins
                               if o.origin}) if candidate else [],
        }
    audit = subprocess.run(['dpkg', '--audit'], capture_output=True, check=True)
    print(json.dumps({'kernel': os.uname().release, 'dpkg_clean': not audit.stdout.strip(),
                      'packages': report}, separators=(',', ':')))


if __name__ == '__main__':
    main()
