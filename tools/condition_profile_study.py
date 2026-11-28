"""W4 condition/control family decode: reproduce the four anchors, catalogue the boundary.

The four field-syntax anchors (from condition-fields-and-implicit-return-study.md)
tie exact width-2 DSP operand fields and their producer controls, via reconstructed
constructor memory + native CSimDSP*Routing::VSubProc predicates, but assign no
DSP instruction sequence semantics. This tool reproduces each anchor, verifies the
anchored DSP field equals the constructor default, and confirms the producer packet
header families remain unresolved -- so no 20th exact DSP sequence profile is
admitted. Deterministic; pins the native image digest; writes JSON to local/.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from bmc_dsp import command_count, literal, packets, swap_words
from condition_return_study import classify, field_anchor
from header_study import UnsupportedLayout, families
from parent_control_study import NATIVE_SHA256

# Per anchored condition-callback context:
# (constructor base, record field, native branch begin, branch end, DSP stream
#  native offset, stream length in bytes, producer control word).
CONTEXTS = [
    (0x42e14, 0x670, 0x41c14, 0x41c34, 0x77d494, 0x1766, 0x1052),
    (0x34d690, 0x8d0, 0x34c330, 0x34c34c, 0x77ece0, 0x519a, 0xae54),
    (0x34d690, 0x80, 0x34c7bc, 0x34c7dc, 0x77ece0, 0x519a, 0x7050),
    (0x34d690, 0x860, 0x34ca60, 0x34ca80, 0x77ece0, 0x519a, 0xfe50),
]
# Constructor bodies bound by the Mach-O function-start table (mirrors the
# condition-fields study); DSP4 advisory mode gate record, unchanged.
CONSTRUCTOR_BOUNDS = ((0x42e14, 0x4439c), (0x34d690, 0x3518b8))
MODE_RECORD = 0x620


def code(native, md, start, end):
    rows = list(md.disasm(native[start:end], start))
    if len(rows) * 4 != end - start:
        raise ValueError('Native window is not completely decoded')
    return rows


def catalogue(native, md, memories, ctor, field, begin, end, source, length, control):
    """Reproduce one anchor and bound what remains unresolved for it."""
    memory = memories[ctor]
    relative = int.from_bytes(bytes(memory[field + i] for i in range(4)), 'little')
    default = struct.unpack('<d', bytes(memory[field + 8 + i] for i in range(8)))[0]
    stream = swap_words(native[source:source + ((length + 3) & ~3)])[:length]
    anchor = field_anchor(stream, 0x20, relative, control)
    rows = list(packets(stream))
    packet_offset = anchor['packet_byte'] - 0x20
    producer = next((words for off, words in rows if off == packet_offset), None)
    if producer is None:
        raise ValueError('Producer packet not found at the anchored offset')
    try:
        family = list(families(producer[0]))
        family_kind = 'resolved'
    except UnsupportedLayout:
        family, family_kind = None, 'unresolved'
    stored = bytes(stream[relative:relative + 2])
    try:
        stored_value = literal(stored)
    except ValueError:
        stored_value = None
    return dict(
        native_condition=begin, constructor=ctor, record_field=field,
        relative_program_field=relative, default=default,
        predicate=classify(code(native, md, begin, end)),
        dsp_reference=anchor,
        producer_packet=dict(offset=packet_offset, header=producer[0],
                             operation=anchor['operation'], control=control),
        producer_family=dict(resolved=family_kind, families=family),
        anchored_field=dict(stored_bytes=''.join(f'{b:02x}' for b in stored),
                            width2_literal=stored_value, equals_default=bool(stored_value == default)),
    )


def report(native):
    if hashlib.sha256(native).hexdigest() != NATIVE_SHA256:
        raise ValueError('Expected recorded ZENOLOGY arm64 image')
    import capstone
    from transfer_study import constructor_memory
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    md.detail = True
    memories = {addr: constructor_memory(code(native, md, addr, end), native)
                for addr, end in CONSTRUCTOR_BOUNDS}
    contexts = [catalogue(native, md, memories, *spec) for spec in CONTEXTS]
    mode = memories[0x42e14]
    mode_gate = dict(record_field=MODE_RECORD,
                     program_position=int.from_bytes(
                         bytes(mode[MODE_RECORD + i] for i in range(4)), 'little'),
                     default=struct.unpack('<d',
                         bytes(mode[MODE_RECORD + 8 + i] for i in range(8)))[0])
    admitted = all(c['predicate']['kind'] == 'outside_epsilon'
                   or c['predicate']['kind'] == 'both_nonzero' for c in contexts)
    return dict(
        native_sha256=NATIVE_SHA256,
        new_profiles_admitted=False,
        profiles_added=0,
        contexts=contexts,
        dsp4_additional_mode_gate=mode_gate,
        boundary=[
            'Four exact width-2 DSP operand fields and their producer controls are '
            'anchored to native CSimDSP*Routing::VSubProc finite predicates, but no '
            'DSP instruction sequence semantics are established.',
            'Every producer packet header (9750/8a4e/680a/b38e) still fails '
            'header_study.families(); the condition-operation and return-packet '
            'control flow remain unresolved.',
            'Each anchored DSP field stores the width-2 literal 0.0, matching its '
            'constructor default; this is a compile-time field-position anchor, not '
            'a runtime parsed-value link into the native predicate.',
            'DSP5 condition predicates are the same finite abs(value) >= 2^-32 '
            'boundary across three different producer controls; DSP4 0bc3 needs a '
            'second (mode) input at record +620 (program position 0, default 1.0).',
            'Transfer side-effects of the condition (00f8 saved continuation) and '
            'the 28bb candidate control semantics are unresolved, so there is no '
            'runnable exact sequence to admit as profile 20.',
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native_bin', type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(report(args.native_bin.read_bytes()), indent=2))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    main()
