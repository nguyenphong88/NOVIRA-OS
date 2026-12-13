"""Offline Noble USN package threshold triage, not a complete OVAL evaluator.

Use python-debian and the Canonical com.ubuntu.noble.usn.oval.xml.bz2 feed.
No network operations. Supply a two-column package/version inventory.
"""
import argparse
import bz2
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from debian.debian_support import Version


SEVERITY = ('Critical', 'High', 'Medium', 'Low', 'None', 'Unknown')


def source_label(ref):
    # Descriptive feed metadata only. Never infer actual installed provenance.
    label = re.match(r'([a-z0-9+.-]+) source package in ([a-z0-9/.-]+),',
                     ref.get('comment', ''))
    return label.groups() if label else ('unknown', 'unknown')


def kernel_coverage(versions, kernel_rules):
    """Show published ABI bounds for generic images with Noble HWE metadata.

    No uname evaluation or assertion of support. Kernel branch transitions must
    be reviewed separately even if the installed ABI matches a historical USN.
    """
    images = {}
    hwe = any(name.split(':')[0] == 'linux-image-generic-hwe-24.04' for name in versions)
    for name in sorted(versions):
        binary = name.split(':')[0]
        if not re.match(r'linux-image-(unsigned-)?[0-9]', binary):
            continue
        entry = images[name] = {'version': versions[name], 'status': 'unchecked'}
        match = re.fullmatch(r'linux-image-(?:unsigned-)?(\d+\.\d+)\.0-\d+-generic', binary)
        if not match or not hwe:
            continue
        series = 'linux-hwe-' + match[1]
        rows = kernel_rules.get(series, set())
        if rows:
            abi, notice, issued = max(rows, key=lambda row: (Version(row[0]), row[2], row[1]))
            entry.update(status='manual_review', inferred_series=series, highest_feed_abi=abi,
                         notice=notice, issued=issued, thresholds=len(rows))
    return images


def summarize(versions, rules, labels):
    candidates, unmatched = {}, []
    groups = defaultdict(set)
    cover = Counter()
    priority = Counter()
    for name, version in sorted(versions.items()):
        binary = name.split(':')[0]
        thresholds = rules.get(binary)
        if not thresholds:
            unmatched.append(name)
            continue
        installed = Version(version)
        hits = sorted(((v, u) for v, u in thresholds if installed < Version(v)),
                      key=lambda row: (Version(row[0]), row[1]))
        if not hits:
            continue
        channels, levels = set(), set()
        for v, u in hits:
            for source, channel, severity in labels[binary, v, u]:
                groups[channel, source].add((name, v, u, severity))
                channels.add(channel)
                levels.add(severity)
        level = min(levels, key=SEVERITY.index)
        priority[level] += 1
        cover[','.join(sorted(channels))] += 1
        candidates[name] = dict(installed=version, review=hits, advisory_severity=level,
                                feed_channels=sorted(channels))
    sources = []
    for (channel, source), findings in sorted(groups.items()):
        highest = min((row[3] for row in findings), key=SEVERITY.index)
        sources.append(dict(feed_source=source, channel=channel, advisory_severity=highest,
                            binaries=sorted({row[0] for row in findings}),
                            notices=sorted({row[2] for row in findings}),
                            highest_threshold=max(sorted({row[1] for row in findings}), key=Version)))
    sources.sort(key=lambda row: SEVERITY.index(row['advisory_severity']))
    return dict(unmatched=unmatched, candidates=candidates, source_groups=sources,
                coverage=dict(unmatched=len(unmatched), below_threshold=len(candidates),
                              matched_without_hit=len(versions)-len(unmatched)-len(candidates),
                              candidates_by_highest_advisory=priority, candidates_by_channel_set=cover))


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
    labels = defaultdict(set)
    kernel_rules = defaultdict(set)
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
        severity = d.findtext('metadata/advisory/severity')
        if severity not in SEVERITY:
            severity = 'Unknown'
        for ref in d.iter('criterion'):
            test = ids[ref.get('test_ref')]
            if test.tag == 'variable_test' and len(test.findall('state')) == 1:
                state = ids[test.find('state').get('state_ref')]
                series = re.fullmatch(r"'(linux-hwe-\d+\.\d+)' kernel version", state.get('comment', ''))
                bound = state.find("value[@operation='less than']")
                issued = d.find('metadata/advisory/issued')
                if series and bound is not None and issued is not None:
                    kernel_rules[series[1]].add((bound.text, usn.get('ref_id'), issued.get('date', '')))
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
                labels[binary.text, evr.text, usn.get('ref_id')].add((*source_label(ref), severity))
    if not rules:
        raise ValueError('No supported thresholds')
    return dict(scope='Version screening only. Feed labels do not verify origin or applicability. '
                      'Check backports, ESM, running kernel and HWE transitions separately.',
                generated=root.findtext('generator/timestamp'), feed_sha256=hashlib.sha256(feed).hexdigest(),
                inventory_sha256=hashlib.sha256(inventory).hexdigest(), packages=len(versions),
                ignored_references=len(ignored), kernel_images=kernel_coverage(versions, kernel_rules),
                **summarize(versions, rules, labels))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('feed', type=Path)
    parser.add_argument('inventory', type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.feed.read_bytes(), args.inventory.read_bytes()), indent=2))
