"""Catalogue of how every stock program segment is entered and left (work item 3).

For every nonempty segment of every program list the repo's analyze.py finds (ZENOLOGY
inventory and both Fantom CORE1 images: boot lists for DSP0/DSP2/MDSP, table-2 lists for
DSP1/3/4/5, effect lists), record the first and last packets, the packet that carries the
final `00f8`, the mute-family words (`ff70`/`ff71`, `ff75`), and a class.

  python -I framing.py        # writes out/framing.csv, prints the class counts and rule result

The framing rule checked here: **exactly one packet follows the packet with the segment's
last `00f8`**. Exceptions are listed by (image, source address), never hidden.
"""
import collections
import csv
import json

import bmc_survey as survey
import lib
from analyze import core_lists
from bmc_dsp import command_count, packets, swap_words
from core1 import Core1

STUB = bytes.fromhex('0b0200f80001')
RETURN = 0x00f8


def lists(core, max_count):
    """analyze.core_lists with a configurable segment-count bound (it uses 16)."""
    import struct
    if max_count == 16:
        return core_lists(core)
    data, result = core.data, []
    for offset in range(0, len(data) - 8, 4):
        kind, dsp, count, pad, pointer = struct.unpack_from('<BBBBI', data, offset)
        if kind or dsp > 6 or not 1 <= count <= max_count or pad or pointer % 4:
            continue
        try:
            table = core.offset(pointer)
        except ValueError:
            continue
        if table + 16 * count > len(data):
            continue
        segs = []
        for index in range(count):
            base, length, capacity, source = struct.unpack_from('<4I', data, table + 16 * index)
            if base > 0x20000 or length % 2 or not 0 <= length <= capacity <= 0x10000 or not capacity or source % 4:
                break
            try:
                source_offset = core.offset(source)
            except ValueError:
                break
            if source_offset + ((length + 3) & ~3) > len(data):
                break
            segs.append([base, length, capacity, source_offset])
        if len(segs) == count:
            result.append(dict(payload_offset=offset, dsp=dsp, segments=segs))
    return result


def segments(max_count=16):
    inventory = json.loads((lib.BASE / 'zenology_inventory.json').read_text())
    for offset, kind, packed, segs in inventory['lists']:
        if kind:
            continue
        for index, (base, length, capacity, source) in enumerate(segs):
            if length:
                stream = swap_words(lib.Z[source:source + ((length + 3) & ~3)])[:length]
                yield dict(image='zen_arm64', list=offset, segment=index, dsp=packed & 255, base=base,
                           capacity=capacity, length=length, source=source, stream=stream)
    for name in ('b0c1a.bin', 'b1c1a.bin'):
        core = Core1(lib.BASE / name)
        for row in lists(core, max_count):
            for index, (base, length, capacity, offset) in enumerate(row['segments']):
                if length:
                    stream = swap_words(core.data[offset:offset + ((length + 3) & ~3)])[:length]
                    yield dict(image=name, list=core.address(row['payload_offset']), segment=index,
                               dsp=row['dsp'], base=base, capacity=capacity, length=length,
                               source=core.address(offset), stream=stream)


def controls(words):
    return words[1:1 + command_count(words[0])] if words[0] >= 32 else []


def shape(words):
    return ' '.join(f'{w:04x}' for w in [words[0], *controls(words)])


def describe(stream):
    rows = [w for _, w in packets(stream)]
    returns = [i for i, w in enumerate(rows) if RETURN in controls(w)]
    first = controls(rows[0])
    mute_first = [f'{w:04x}@{i}' for i, w in enumerate(first) if w & 0xfffc == 0xff70]
    voice_first = [f'{w:04x}@{i}' for i, w in enumerate(first) if w == 0xff75]
    mute_elsewhere = sum(1 for w in rows[1:] for c in controls(w) if c & 0xfffc == 0xff70)
    after = len(rows) - 1 - returns[-1] if returns else None
    if stream == STUB:
        cls = 'stub'
    elif not returns:
        cls = 'no-return'
    elif voice_first:
        cls = 'parent (ff75 entry)'
    elif mute_first:
        cls = 'effect, mute-word entry'
    else:
        cls = 'effect, plain entry'
    return dict(packets=len(rows), cls=cls, first=shape(rows[0]), mute_first=' '.join(mute_first),
                voice_first=' '.join(voice_first), returns=len(returns), after_final_return=after,
                return_packet=shape(rows[returns[-1]]) if returns else '',
                last=shape(rows[-1]), ends_with_stub=stream.endswith(STUB) and len(rows) >= 2,
                mute_words_later=mute_elsewhere)


def catalogue(max_count=16):
    table = []
    for seg in segments(max_count):
        row = {k: v for k, v in seg.items() if k != 'stream'}
        try:
            row.update(describe(seg['stream']))
        except ValueError as error:   # wider scans can pick up non-program records
            row.update(cls='unparsed', after_final_return=None, error=str(error))
        row['name'] = survey.NAMED.get((seg['image'], seg['source']), '')
        table.append(row)
    return table


def rule_exceptions(table):
    return [r for r in table if r['after_final_return'] != 1]


def main(max_count=16):
    table = catalogue(max_count)
    fields = ['image', 'list', 'segment', 'dsp', 'base', 'capacity', 'length', 'source', 'name', 'packets',
              'cls', 'first', 'mute_first', 'voice_first', 'returns', 'after_final_return', 'return_packet',
              'last', 'ends_with_stub', 'mute_words_later']
    name = 'framing.csv' if max_count == 16 else f'framing-count{max_count}.csv'
    with open(survey.HERE / 'out' / name, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in table:
            w.writerow({k: (hex(v) if k in ('list', 'base', 'capacity', 'source') else v) for k, v in r.items()})
    counts = collections.Counter(r['cls'] for r in table)
    exceptions = rule_exceptions(table)
    print(json.dumps(dict(segments=len(table), classes=dict(counts),
                          rule_holds=len(table) - len(exceptions),
                          exceptions=[(r['image'], hex(r['source']), r['dsp'], hex(r['base']), r['length'],
                                       r['cls'], r['returns'], r['after_final_return']) for r in exceptions]),
                     indent=1) if max_count == 16 else json.dumps(dict(
                         segments=len(table), classes=dict(counts), rule_holds=len(table) - len(exceptions),
                         exception_classes=dict(collections.Counter(r['cls'] for r in exceptions))), indent=1))
    return table


if __name__ == '__main__':
    main()


ENTRY = bytes.fromhex('0a02ff71')            # 332 stock effect entries
EXIT = bytes.fromhex('0b0200f80a02ff70')     # 71 stock effect exits: return, then the trailing ff70 packet


def wrap(body):
    """Frame a body like a stock mute-word effect, every framing byte copied from stock."""
    return ENTRY + body + EXIT


PARENT_ENTRY = bytes.fromhex('0a02ff75')     # the boot programs' first packet (bmc0 DSP0/DSP2/MDSP)


def wrap_parent(body):
    """Frame a body like a whole-DSP boot program at address 0 (a parent): the boot programs'
    entry packet, the body, then the stub every non-MDSP parent ends with."""
    return PARENT_ENTRY + body + STUB


def stored(program):
    """Logical program bytes -> the stored LE32 words StackWriteDspProg copies (odd halfword
    count padded with one zero halfword)."""
    return swap_words(program + b'\0' * (len(program) & 2))
