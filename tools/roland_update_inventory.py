"""Inventory an official Roland BMC-family system update offline.

Usage:
    python3 -I tools/roland_update_inventory.py <update.zip | *_UPA*.bin> [--windows] [--out NEW.json]

Accepts the ZIP downloaded from Roland's support page or the update tar inside
it (FANTOM-0, JUNO-D, JUNO-X, V-STAGE and similar layouts). Reads everything in
memory: nothing is extracted to disk and nothing from the update is executed.
Reports, per member: size, SHA-256, first bytes, the App1_Main (CORE0) header
fields, the QSPI wrapper fields, a Cortex-M vector table if one is present, the
plain-text Roland trailer, whole-file entropy, and the offsets of known Linux,
filesystem and compression magics. It then groups members into BMC image sets
(`bmc0_`, `bmc1_`, ... or unprefixed) and into identical-content groups.

A magic found inside high-entropy data can be chance. Each hit therefore carries
the number of such hits expected by chance in random data of that size.
"""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import PurePosixPath
import re
import struct
import sys
import tarfile
import zipfile

WINDOW = 64 * 1024

MAGICS = {
    'elf': b'\x7fELF',
    'fdt': b'\xd0\x0d\xfe\xed',
    'uimage': b'\x27\x05\x19\x56',
    'arm64-image': b'ARM\x64',
    'linux-banner': b'Linux version',
    'gzip': b'\x1f\x8b\x08',
    'xz': b'\xfd7zXZ\x00',
    'zstd': b'\x28\xb5\x2f\xfd',
    'lz4-frame': b'\x04\x22\x4d\x18',
    'lzop': b'\x89LZO\x00\r\n\x1a\n',
    'bzip2': b'BZh91AY&SY',
    'squashfs': b'hsqs',
    'cramfs': b'\x45\x3d\xcd\x28',
    'ubi': b'UBI#',
    'ubifs': b'\x31\x18\x10\x06',
    'cpio-newc': b'070701',
    'ustar': b'ustar',
    'zip': b'PK\x03\x04',
    'android-sparse': b'\x3a\xff\x26\xed',
    'openpgp-symmetric': b'\x8c\x0d\x04',
    'busybox': b'BusyBox',
    'go.sh': b'go.sh',
    '#!/bin/sh': b'#!/bin/sh',
}
MAX_HITS = 8
ROLE = re.compile(r'^(?:(bmc\d+)_)?([A-Z0-9]+)_(C0A|C0C|C1A|C1C|SUB|WV\d)_up\.bin$', re.I)


def entropy(data):
    if not data:
        return 0.0
    counts = [data.count(bytes([value])) for value in range(256)]
    n = len(data)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


def magic_hits(data):
    hits = {}
    for name, magic in MAGICS.items():
        offsets, at = [], data.find(magic)
        count = 0
        while at != -1:
            count += 1
            if len(offsets) < MAX_HITS:
                offsets.append(hex(at))
            at = data.find(magic, at + 1)
        if count:
            chance = max(len(data) - len(magic) + 1, 0) / 256 ** len(magic)
            hits[name] = {'count': count, 'first': offsets, 'expected_by_chance': round(chance, 3)}
    return hits


def app1_main(data):
    """CORE0 header: name at 0, date text at 0x10, version text at 0x20, words at 0x40."""
    if data[:9] != b'App1_Main' or len(data) < 0x60:
        return None
    words = struct.unpack_from('<8I', data, 0x40)
    return {
        'date': data[0x10:0x20].decode('latin1'),
        'version': data[0x20:0x30].split(b'\0')[0].decode('latin1'),
        'words_0x40': [f'{w:#010x}' for w in words],
        'crypto_control': f'{words[5]:#010x}',
    }


def qspi(data):
    """QSPI wrapper: a 32-byte prefix, then 'QSPI' and three words and a first file name."""
    if data[0x20:0x24] != b'QSPI' or len(data) < 0x40:
        return None
    a, b, count = struct.unpack_from('<III', data, 0x24)
    return {'words': [a, b], 'entries': count,
            'first_name': data[0x30:0x40].split(b'\0')[0].decode('latin1')}


def vector_table(data):
    """A Cortex-M vector table at offset 0 or 4: initial SP in SRAM, Thumb reset in flash."""
    for base in (0, 4):
        if len(data) < base + 8:
            continue
        sp, reset = struct.unpack_from('<II', data, base)
        if 0x20000000 <= sp <= 0x20100000 and sp % 4 == 0 and reset & 1 \
                and 0x08000000 <= reset < 0x08200000:
            return {'offset': base, 'initial_sp': f'{sp:#010x}', 'reset': f'{reset:#010x}'}
    return None


def trailer(data):
    """Plain-text trailer: 'Roland <name>' then version and build or date, 16 bytes each."""
    tail = data[-96:]
    at = tail.rfind(b'Roland ')
    if at < 0:
        return None
    text = tail[at:at + 48]
    fields = [text[i:i + 16].split(b'\0')[0].decode('latin1') for i in range(0, len(text), 16)]
    return fields if all(c == 0 or 32 <= c < 127 for c in text) else None


def describe(name, data, windows=False):
    row = {
        'name': name,
        'size': len(data),
        'sha256': hashlib.sha256(data).hexdigest(),
        'head': data[:16].hex(),
        'entropy': round(entropy(data), 4),
        'magics': magic_hits(data),
    }
    for key, value in (('app1_main', app1_main(data)), ('qspi', qspi(data)),
                       ('vector_table', vector_table(data)), ('trailer', trailer(data))):
        if value:
            row[key] = value
    if windows:
        profile = [round(entropy(data[i:i + WINDOW]), 2) for i in range(0, len(data), WINDOW)]
        row['entropy_windows'] = {'size': WINDOW, 'min': min(profile), 'max': max(profile),
                                  'values': profile}
    return row


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError(f'unsafe member path {name!r}')
    return path.name


def read_tar(data):
    """Regular members of an update tar, by basename; refuses links, devices and unsafe paths."""
    seen = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
        for member in archive.getmembers():
            if member.isdir() and safe_name(member.name) in ('', '.', '_tmp'):
                continue
            if not member.isreg():
                raise ValueError(f'non-regular member {member.name!r}')
            base = safe_name(member.name)
            if base in seen:
                raise ValueError(f'duplicate basename {base!r}')
            seen[base] = (member.name, archive.extractfile(member).read())
    return seen


def openpgp_session_packet(data):
    """First OpenPGP packet is a public-key (tag 1) or symmetric-key (tag 3) session key."""
    if not data or not data[0] & 0x80:
        return False
    tag = data[0] & 0x3f if data[0] & 0x40 else (data[0] >> 2) & 0xf
    return tag in (1, 3)


def tar_listing(data):
    """Names and kinds of a non-UPA tar's members (such as a _DATA_* tar), without reading them."""
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
        members = archive.getmembers()
    kinds = {}
    for member in members:
        kind = 'file' if member.isreg() else 'dir' if member.isdir() else 'link' if member.issym() or member.islnk() else 'other'
        kinds[kind] = kinds.get(kind, 0) + 1
    names = [m.name for m in members if PurePosixPath(m.name).name in ('go.sh',) or m.name.endswith('.sh')]
    return {'member_kinds': kinds, 'shell_scripts': names[:MAX_HITS * 4]}


def bmc_sets(members):
    sets, other = {}, []
    for row in members:
        match = ROLE.match(PurePosixPath(row['name']).name)
        if not match:
            other.append(row['name'])
            continue
        prefix, model, role = match.group(1) or '(unprefixed)', match.group(2), match.group(3).upper()
        if role == 'SUB':
            other.append(row['name'])
            continue
        entry = sets.setdefault(prefix, {'model': model, 'roles': {}})
        entry['roles'][role] = row['sha256']
    with_core = {k: v for k, v in sets.items() if {'C0A', 'C1A'} & set(v['roles'])}
    groups = {}
    for prefix, entry in sorted(with_core.items()):
        key = tuple(sorted(entry['roles'].items()))
        groups.setdefault(key, []).append(prefix)
    return {
        'image_sets': sorted(with_core),
        'count': len(with_core),
        'identical_groups': sorted(groups.values()),
        'roles': {k: sorted(v['roles']) for k, v in sorted(sets.items())},
        'model_codes': sorted({v['model'] for v in sets.values()}),
        'other_members': other,
    }


def inventory(path, windows=False):
    with open(path, 'rb') as stream:
        raw = stream.read()
    report = {'input': os.path.basename(path), 'size': len(raw),
              'sha256': hashlib.sha256(raw).hexdigest()}
    containers = []
    if zipfile.is_zipfile(path):
        report['zip_members'] = []
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                safe_name(info.filename)
                data = archive.read(info)
                row = {'name': info.filename, 'size': len(data),
                       'sha256': hashlib.sha256(data).hexdigest(), 'head': data[:16].hex()}
                if tarfile.is_tarfile(io.BytesIO(data)):
                    row['kind'] = 'tar'
                    containers.append((info.filename, data))
                elif openpgp_session_packet(data):
                    row['kind'] = 'openpgp-like (first packet: session key)'
                elif data[:2] == b'#!':
                    row['kind'] = 'script'
                report['zip_members'].append(row)
    else:
        containers.append((os.path.basename(path), raw))
    report['tars'] = []
    for name, data in containers:
        if 'UPA' not in name.upper():
            report['tars'].append({'name': name, 'size': len(data),
                                   'sha256': hashlib.sha256(data).hexdigest(), **tar_listing(data)})
            continue
        members = [describe(full, body, windows) for full, body in read_tar(data).values()]
        report['tars'].append({'name': name, 'size': len(data),
                               'sha256': hashlib.sha256(data).hexdigest(),
                               'members': members, 'bmc': bmc_sets(members)})
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('update', help='path to a locally downloaded update ZIP or update tar')
    parser.add_argument('--windows', action='store_true', help='include the 64 KiB entropy profile')
    parser.add_argument('--out', help='write JSON to this new path instead of standard output')
    args = parser.parse_args(argv)
    text = json.dumps(inventory(args.update, args.windows), indent=1)
    if args.out:
        with open(args.out, 'x') as stream:
            stream.write(text + '\n')
    else:
        print(text)


if __name__ == '__main__':
    sys.exit(main())
