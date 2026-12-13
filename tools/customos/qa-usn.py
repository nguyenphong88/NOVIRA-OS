"""Offline Noble USN package threshold triage, not a complete OVAL evaluator.

Use python-debian and the Canonical com.ubuntu.noble.usn.oval.xml.bz2 feed.
No network operations. Supply a two-column package/version inventory.
"""
import argparse
import bz2
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from debian.debian_support import Version


def evaluate(feed, inventory):
    root = ET.fromstring(bz2.decompress(feed))
    for node in root.iter():
        node.tag = node.tag.split('}')[-1]
    versions = {}
    for line in inventory.decode().splitlines():
        name, version = line.split()
        if name in versions:
            raise ValueError('Duplicate package ' + name)
        versions[name] = version
    if not versions:
        raise ValueError('Empty inventory')
    ids = {n.get('id'): n for n in root.iter() if n.get('id')}
    rules = {}
    ignored = set()
    for d in root.findall('definitions/definition'):
        if d.get('class') != 'patch' or d.get('deprecated') == 'true':
            continue
        if not d.get('id').startswith('oval:com.ubuntu.noble:'):
            raise ValueError('Expected Ubuntu Noble feed')
        usn = d.find("metadata/reference[@source='USN']")
        if usn is None:
            ignored.add(d.get('id'))
            continue
        for ref in d.iter('criterion'):
            test = ids[ref.get('test_ref')]
            if test.tag != 'dpkginfo_test' or len(test.findall('state')) != 1:
                ignored.add(test.get('id'))
                continue
            evr = ids[test.find('state').get('state_ref')].find('evr')
            obj = ids[test.find('object').get('object_ref')].find('name')
            if (evr is None or evr.get('operation') != 'less than'
                    or obj is None or obj.get('operation', 'equals') != 'equals'):
                ignored.add(test.get('id'))
                continue
            names = ids[obj.get('var_ref')].findall('value') if obj.get('var_ref') else [obj]
            for binary in names:
                rules.setdefault(binary.text, set()).add((evr.text, usn.get('ref_id')))
    if not rules:
        raise ValueError('No supported thresholds')
    candidates, unmatched = {}, []
    for name, version in sorted(versions.items()):
        thresholds = rules.get(name.split(':')[0])
        if not thresholds:
            unmatched.append(name)
            continue
        hits = sorted(((v, u) for v, u in thresholds if Version(version) < Version(v)),
                      key=lambda row: (Version(row[0]), row[1]))
        if hits:
            candidates[name] = dict(installed=version, review=hits)
    return dict(scope='Version screening only. Check Ubuntu origin, applicability, backports and ESM.',
                generated=root.findtext('generator/timestamp'), feed_sha256=hashlib.sha256(feed).hexdigest(),
                inventory_sha256=hashlib.sha256(inventory).hexdigest(), packages=len(versions),
                ignored_references=len(ignored), unmatched=unmatched, candidates=candidates)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feed', type=Path)
    parser.add_argument('inventory', type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.feed.read_bytes(), args.inventory.read_bytes()), indent=2))
