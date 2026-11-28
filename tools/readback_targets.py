"""Expected answers for a bmc0 program-RAM readback (plan step S2); no device IO.

Reads the boot verify routine's own list pointers (literal pool 0x610014d4..dc
in b0c1a), follows each boot program list to its segment record, and prints
the stored bytes a CPU read of the program aperture must return after boot,
with their SHA-256. The verify routine compares aperture words with exactly
these stored words, so they are the stock image's own expectation.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from core1 import Core1
from program_slot_census import frame_lists

B0C1A_SHA256 = '6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154'
# (name, DSP index, verify-routine pool word holding the list pointer)
BOOT_LISTS = (('DSP0', 0, 0x610014d4), ('DSP2', 2, 0x610014d8), ('MDSP', 6, 0x610014dc))
APERTURES = {0: 0x41480000, 2: 0x41680000, 6: 0x41260000}
WINDOWS = (0x20, 0x3c)  # word-aligned, under ReadDspProg's 64-byte DMA threshold


def targets(core):
    result = []
    for name, dsp, pool in BOOT_LISTS:
        list_address = core.u32(pool)
        kind, list_dsp, count, _pad, table = struct.unpack_from(
            '<BBBBI', core.data, core.offset(list_address))
        if (kind, list_dsp, count) != (0, dsp, 1):
            raise ValueError(f'{name}: list {list_address:#x} is {kind}/{list_dsp}/{count}')
        base, length, capacity, source = struct.unpack_from(
            '<4I', core.data, core.offset(table))
        start = core.offset(source)
        whole = core.data[start:start + (length & ~3)]
        entry = dict(name=name, dsp=dsp, aperture=f'{APERTURES[dsp]:#x}',
                     list=f'{list_address:#x}', base=f'{base:#x}', length=f'{length:#x}',
                     capacity=f'{capacity:#x}', source=f'{source:#x}',
                     whole_word_aligned=dict(count=f'{len(whole):#x}',
                                             sha256=hashlib.sha256(whole).hexdigest()))
        for size in WINDOWS:
            window = core.data[start:start + size]
            entry[f'window_{size:#x}'] = dict(address=f'{base:#x}', count=f'{size:#x}',
                                              bytes=window.hex(),
                                              sha256=hashlib.sha256(window).hexdigest())
        result.append(entry)
    return result


def low_base_lists(core):
    """Framed program lists with a segment below byte 0x20 (the windows' range)."""
    return sorted(f"{item['list_address']:#x}" for item in frame_lists(core)
                  if any(s['base'] < 0x20 for s in item['segments']))


def core0_check(core, path):
    """Does a decrypted CORE0 image carry any boot program's first 64 stored bytes?

    Also counts the seven-word program-aperture table CORE1 uses. A miss is a
    bounded negative (prefix and table only), not proof CORE0 never writes DSPs.
    """
    data = Path(path).read_bytes()
    prefixes = {}
    for name, _dsp, pool in BOOT_LISTS:
        table = struct.unpack_from('<I', core.data, core.offset(core.u32(pool)) + 4)[0]
        source = struct.unpack_from('<I', core.data, core.offset(table) + 12)[0]
        start = core.offset(source)
        prefixes[name] = data.find(core.data[start:start + 64])
    table = struct.pack('<7I', *[0x41480000 + 0x100000 * d for d in range(6)], 0x41260000)
    return dict(path=str(path), sha256=hashlib.sha256(data).hexdigest(),
                boot_program_prefix_offsets=prefixes,
                aperture_table_offset=data.find(table))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?', default=Path('local') / 'b0c1a.bin', type=Path)
    parser.add_argument('--core0', nargs='*', default=[], type=Path,
                        help='decrypted CORE0 images to search for the boot programs')
    args = parser.parse_args()
    core = Core1(args.image)
    digest = hashlib.sha256(core.data).hexdigest()
    if digest != B0C1A_SHA256:
        raise SystemExit(f'Unexpected payload SHA-256 {digest}')
    print(json.dumps(dict(payload_sha256=digest, targets=targets(core),
                          lists_writing_below_0x20=low_base_lists(core),
                          core0=[core0_check(core, path) for path in args.core0]), indent=2))


if __name__ == '__main__':
    main()
