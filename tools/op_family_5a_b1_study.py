"""Inventory the `5a*`/`b1*` packet-header operation families (and `5d*`/`7d*`
relatives) across the pinned corpus; no new opcode semantics are admitted.

These are the *earlier* packets surrounding the short `5d52` add candidates
(cf. docs/negative-short-add-study.md and the short-add context inventory).
Every observed header in this range fails `header_study.families()` (the
standard structural decoder leaves it unresolved). This pass therefore
catalogues, for each distinct family header, the structural form, the
per-control operand reference binding (recovered via the ordinary six-bit
`reference()` scheme where it fits, otherwise marked unresolved), the class/
image placement, and which controls select the shared `a400 = -0.25` literal.

A matching literal constant never admits an opcode by itself; the `-0.25`
pool references below are catalogued operand references, not source-register
semantics. No exact DSP sequence profile is admitted by this inventory.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

from bmc_dsp import command_count, literal, packets, swap_words
from header_study import reference

NATIVE_SHA256 = 'b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30'
FANTOM_B0_SHA256 = '6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154'
FANTOM_B1_SHA256 = 'c8d150b9cfe13d8e091ed5f3d79786d084bdb7a6ae6d360582f32d5d223268bd'

# Top byte of the structural family prefixes this study inventories.
FAMILY_BYTES = (0x5a, 0xb1, 0x5d, 0x7d)

# The short-add control-base relatives (the `5d40`/`7d40` family that contains
# the `5d52` add candidate). These are catalogued here for context only.
MASKED_BASES = (0x5d40, 0x7d40)


def family_label(header):
    """Structural short/long form: bit 15 clear = short-form header word."""
    return 'short' if not header & 0x8000 else 'long'


def classify_control(control, pool_size):
    """Recover the operand-reference binding of one control word.

    Returns (binding, detail). 'transfer' wins when the control is in the
    established `fe0..fee` indexed-transfer window; otherwise the ordinary
    six-bit reference role is used. A reference that falls outside the common
    pool (or is otherwise not decodable) is 'unresolved'.
    """
    if 0xfe0 <= (control & 0xfff) <= 0xfee and not control & 1:
        return 'transfer', f'addr+{(control & 15)}'
    low = control & 63
    try:
        ref = reference(low, pool_size)
    except ValueError:
        return 'unresolved', f'low={low} out of pool'
    if ref['role'] == 'literal':
        return 'literal', f'w{ref["width"]}@{ref["offset"]}'
    return 'register', str(ref['index'])


def scan(stream, cls_label):
    """Yield per-packet inventory rows for the family headers in one stream."""
    rows = []
    try:
        parsed = packets(stream)
    except ValueError:
        return rows
    for offset, words in parsed:
        header = words[0]
        if header >> 8 not in FAMILY_BYTES:
            continue
        count = command_count(header)
        pool_size = 2 * (len(words) - count - 1)
        pool = b''.join(word.to_bytes(2, 'big') for word in words[1 + count:])
        slots = []
        for operation, control in enumerate(words[1:1 + count]):
            binding, detail = classify_control(control, pool_size)
            slots.append(dict(slot=operation, control=f'{control:04x}',
                              low6=control & 63, binding=binding, detail=detail))
        rows.append(dict(cls=cls_label, offset=offset, header=f'{header:04x}',
                         structural=family_label(header), command_count=count,
                         pool_size=pool_size, pool=pool.hex(), slots=slots))
    return rows


def _render_streams():
    import lib
    for cls, (_, _, lists) in sorted(lib.pairs().items()):
        render = [item for item in lists or [] if item[1] == 0]
        if not render:
            continue
        primary = max(render[0][3], key=lambda segment: segment[1])
        base, length, capacity, source = primary
        yield cls, lib.be(lib.Z[source:source + ((length + 3) & ~3)])[:length]


def _core_streams(path):
    from analyze import core_lists
    from core1 import Core1
    from emulator_target_study import segment_stream
    core = Core1(path)
    streams = []
    for row in core_lists(core):
        for segment in row['segments']:
            if segment[1] == 0:
                continue
            try:
                streams.append((row['dsp'], segment_stream(core.data, segment)))
            except ValueError:
                continue
    return streams


def _masked_bases(streams):
    count = collections.Counter()
    for label, stream in streams:
        try:
            parsed = packets(stream)
        except ValueError:
            continue
        for _, words in parsed:
            for control in words[1:1 + command_count(words[0])]:
                base = control & ~63
                if base in MASKED_BASES:
                    count[(base, label)] += 1
    return count


def inventory():
    import lib
    if hashlib.sha256(lib.Z).hexdigest() != NATIVE_SHA256:
        raise ValueError('Expected the pinned native image')
    b0_data = (lib.BASE / 'b0c1a.bin').read_bytes()
    b1_data = (lib.BASE / 'b1c1a.bin').read_bytes()
    if hashlib.sha256(b0_data).hexdigest() != FANTOM_B0_SHA256:
        raise ValueError('Expected the pinned bmc0 CORE1 image')
    if hashlib.sha256(b1_data).hexdigest() != FANTOM_B1_SHA256:
        raise ValueError('Expected the pinned bmc1 CORE1 image')

    by_header = collections.defaultdict(list)      # header -> rows
    image_counts = collections.Counter()           # (header, image) -> n
    class_counts = collections.defaultdict(collections.Counter)  # header -> cls -> n
    for cls, stream in _render_streams():
        for row in scan(stream, cls):
            by_header[row['header']].append(row)
            class_counts[row['header']][cls] += 1
            image_counts[(row['header'], 'zenology')] += 1
    core_streams = {}
    for name in ('b0c1a', 'b1c1a'):
        streams = _core_streams(lib.BASE / f'{name}.bin')
        core_streams[name] = streams
        for dsp, stream in streams:
            for row in scan(stream, f'dsp{dsp}'):
                by_header[row['header']].append(row)
                image_counts[(row['header'], name)] += 1

    all_streams = [('zenology_render', stream) for _, stream in _render_streams()]
    for name in ('b0c1a', 'b1c1a'):
        all_streams.extend((name, stream) for _, stream in core_streams[name])
    relative_counts = _masked_bases(all_streams)

    families = []
    for header_hex, rows in sorted(by_header.items()):
        header = int(header_hex, 16)
        # Distinct operand-binding patterns (same header, different control sets).
        patterns = collections.Counter()
        for row in rows:
            patterns[tuple(slot['binding'] for slot in row['slots'])] += 1
        pattern_rows = [dict(pattern=list(pattern), placements=n)
                        for pattern, n in sorted(patterns.items(),
                                                 key=lambda kv: (-kv[1], str(kv[0])))]
        binding_counts = collections.Counter()
        for row in rows:
            for slot in row['slots']:
                binding_counts[slot['binding']] += 1
        families.append(dict(
            header=header_hex, structural=family_label(header),
            command_count=rows[0]['command_count'],
            decoder='unresolved',
            classes={cls: n for cls, n in sorted(class_counts[header_hex].items())},
            placements={name: image_counts.get((header_hex, name), 0)
                        for name in ('zenology', 'b0c1a', 'b1c1a')},
            binding_patterns=pattern_rows,
            binding_counts={b: n for b, n in binding_counts.items()},
            pool_size=rows[0]['pool_size'],
            unresolved_slots=[slot for row in rows for slot in row['slots']
                              if slot['binding'] == 'unresolved'][:1]))
    families.sort(key=lambda family: family['header'])

    totals = collections.Counter(family['structural'] for family in families)
    binding_total = collections.Counter()
    for family in families:
        for binding, n in family['binding_counts'].items():
            binding_total[binding] += n

    return dict(native_sha256=NATIVE_SHA256,
                fantom_b0_sha256=FANTOM_B0_SHA256,
                fantom_b1_sha256=FANTOM_B1_SHA256,
                family_count=len(families),
                structural_counts={form: n for form, n in totals.items()},
                binding_class_counts={b: n for b, n in binding_total.items()},
                families=families,
                short_add_relatives={f'{base:04x}':
                    {label: relative_counts[(base, label)]
                     for label in ('zenology_render', 'b0c1a', 'b1c1a')}
                    for base in MASKED_BASES},
                new_profiles_admitted=False,
                earlier_a400_references=earlier_a400(by_header))


def earlier_a400(by_header):
    """Locate the earlier-packet controls that select the shared `a400 = -0.25`
    width-2 literal at pool offset 0 (GASSPH `5a08`, GAMPSIM `b108`, ...)."""
    hits = []
    for header_hex, rows in by_header.items():
        for row in rows:
            pool = bytes.fromhex(row['pool'])
            if pool[:2] != b'\xa4\x00' or len(pool) < 2:
                continue
            for slot in row['slots']:
                if slot['detail'] == 'w2@0':
                    value = literal(pool[:2])
                    hits.append(dict(cls=row['cls'], offset=row['offset'],
                                     header=header_hex, control=slot['control'],
                                     low6=slot['low6'], value=value))
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path,
                        default=Path('local/op-family-5a-b1-study.json'))
    args = parser.parse_args()
    result = inventory()
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(family_count=result['family_count'],
                          structural_counts=result['structural_counts'],
                          binding_class_counts=result['binding_class_counts'],
                          earlier_a400_references=len(result['earlier_a400_references']),
                          new_profiles_admitted=result['new_profiles_admitted']),
                     indent=2))


if __name__ == '__main__':
    main()
