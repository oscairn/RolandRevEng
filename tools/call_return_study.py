"""Implicit call/return contract and saved-continuation evidence (W6).

Static file/Capstone analysis, no target or REA execution. Pins the prepared
ZENOLOGY arm64 native image and the Fantom-0 bmc0 CORE1 payload, reuses the
existing packet/stream/header readers (no second decoding convention), and
emits a deterministic JSON report to local/call-return-study.json.

Established elsewhere and independently re-checked here:
  * CORE1 label writer converts an even byte target to a halfword value
    (logical right shift by one) before counted field writes
    (label-target-encoding-study).
  * The JDMLT_B sequence setter, descriptor, dispatch table and four callee
    regions, and the terminal standalone 00f8 packet (jdmlt_sequence_study).

This study resolves only the control-flow *addressing* boundary: which family-3
operation carries a halfword program-address operand, where that operand points,
and that the 00f8 return placeholder carries no explicit operand in any observed
packet. It does not identify a numbered BMC register, condition bitfield, saved
return stack, or transfer delay; that exact unresolved boundary is the report's
final section and the study doc's conclusion.
"""
import hashlib
import json
import struct
from pathlib import Path

from bmc_dsp import command_count, packets
from condition_return_study import return_inventory
from header_study import UnsupportedLayout, families, reference

# Prepared ZENOLOGY arm64 native image.
NATIVE_SHA256 = 'b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30'
# Fantom-0 CORE1 MI078 C1A v1.08 header-stripped payload.
CORE1_SHA256 = '6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154'

JDMLT_B = 'SIM_MFX_JDMLT_B'
BRANCH_PACKET = 0x11c


def study():
    import lib
    from emulator_target_study import segment_stream, verify_list

    native = lib.Z
    if hashlib.sha256(native).hexdigest() != NATIVE_SHA256:
        raise ValueError('Expected recorded ZENOLOGY arm64 image')

    defaults, driver, lists = lib.pairs()[JDMLT_B]
    render = [item for item in lists or [] if item[1] == 0]
    if len(render) != 1:
        raise ValueError('Expected one JDMLT_B render list')
    verify_list(native, render[0])
    segment = max(render[0][3], key=lambda item: item[1])
    base, length, _, source = segment
    if (base, length) != (0x8000, 0x78a):
        raise ValueError('Unexpected JDMLT_B primary segment')
    stream = segment_stream(native, segment)
    rows = dict(packets(stream))

    # --- 0080 family-3 call/jump anchor -----------------------------------
    words = rows[BRANCH_PACKET]
    if families(words[0]) != (1, 1, 3) or words[3] != 0x0080:
        raise ValueError('Unexpected 0080 packet at JDMLT_B 0x11c')
    payload_size = 2 * (len(words) - 1 - len(families(words[0])))
    uses = [reference(word & 63, payload_size) for word in words[1:3]]
    if [(u['offset'], u['width']) for u in uses] != [(2, 3), (5, 3)]:
        raise ValueError('Family-1 literals changed their pool offsets')
    operand = words[4]                     # first pool halfword, bytes 0-1
    doubled = 2 * operand
    if doubled != 0x8784:
        raise ValueError('0080 operand no longer doubles to the terminal 00f8')
    relative = doubled - base
    if relative != 0x784 or rows[relative] != [0x0b02, 0x00f8]:
        raise ValueError('0080 operand no longer names the terminal 00f8')
    if rows[relative + 4] != [0x0001]:
        raise ValueError('Terminal 00f8 successor compact NOP changed')
    # Undoubled readings of the operand: as a segment-relative byte offset it is past
    # the segment's end, and as an absolute byte address it is below the base.
    undoubled = dict(direct_relative=operand, direct_relative_in_segment=operand < length,
                     direct_absolute=operand, direct_absolute_in_segment=base <= operand < base + length)
    if undoubled['direct_relative_in_segment'] or undoubled['direct_absolute_in_segment']:
        raise ValueError('An undoubled 0080 operand reading lands inside the segment')

    # 0080 is unique across all primary render streams (family-3 with this word).
    occurrences = []
    primary_streams = primary_packets = 0
    for cls, item in _primary_streams(native):
        s = item['stream']
        primary_streams += 1
        primary_packets += len(packets(s))
        for offset, w in packets(s):
            n = command_count(w[0])
            if 0x0080 in w[1:1 + n]:
                occurrences.append(dict(cls=cls, offset=offset))
    if [o['cls'] for o in occurrences] != [JDMLT_B]:
        raise ValueError('0080 appears outside the single JDMLT_B context')

    # --- 00f8 no-operand property across primary render streams -------------
    # return_inventory already scans 00f8 base words. Here we assert the two
    # concrete proven forms carry no dedicated 00f8 operand: the standalone
    # 0b02 00f8 packet has an empty pool, and the LINEDRIVE/FETDRIVE
    # co-issued suffix packet 3d06 00f8 8fe0 cfe2 2018 2019 has all four pool
    # bytes accounted for by the two indexed-transfer address fields.
    standalone = 0
    coissued = 0
    residual = []
    for cls, item in _primary_streams(native):
        s = item['stream']
        for offset, w in packets(s):
            n = command_count(w[0])
            ctrls = w[1:1 + n]
            if 0x00f8 not in ctrls:
                continue
            try:
                fams = families(w[0])
            except UnsupportedLayout:
                continue
            pool = w[1 + n:]
            if w[0] == 0x0b02 and len(pool) == 0:
                standalone += 1
            elif (fams[0] == 3 and fams[1:] == (4, 4)
                  and len(pool) == 2 and ctrls[0] == 0x00f8
                  and all(c & 0xff1 == 0xfe0 for c in ctrls[1:])):
                # The two pool halfwords are the indexed-transfer address fields
                # for the sibling 8fe0/cfe2 operations, so 00f8 takes no operand.
                coissued += 1
            else:
                residual.append(dict(cls=cls, offset=offset, header=w[0] & 0xffff,
                                     pool=[x & 0xffff for x in pool]))
    if not standalone or not coissued:
        raise ValueError('Expected both the standalone and co-issued 00f8 forms')

    # --- SetExeMode caller vs render CALL/RETURN ----------------------------
    exe = trace_setexemode(lib.BASE / 'b0c1a.bin')

    inventory = return_inventory(native, lib.pairs())
    ff70_headers = [o['successor'][0] for o in inventory['occurrences']
                    if o['successor'] and 0xff70 in o['successor']]
    following_ff70 = len(ff70_headers)
    following_ff70_by_header = {f'{h:04x}': ff70_headers.count(h) for h in sorted(set(ff70_headers))}

    return dict(native_sha256=NATIVE_SHA256,
                source=source,
                terminal_packet=dict(relative=relative, absolute=doubled,
                                     words=[0x0b02, 0x00f8], successor=[0x0001]),
                call_anchor=dict(packet=BRANCH_PACKET, header=words[0] & 0xffff,
                                 families=list(families(words[0])),
                                 family1_controls=[w & 0xffff for w in words[1:3]],
                                 literal_pool_offsets=[u['offset'] for u in uses],
                                 family3_control=0x0080, operand=operand,
                                 doubled_target_byte=doubled,
                                 halfword_scaled='operand == doubled_target_byte >> 1',
                                 undoubled_readings_rejected=undoubled,
                                 unique_primary_sites=occurrences,
                                 primary_streams=primary_streams,
                                 primary_packets=primary_packets),
                return_placeholder=dict(
                    family='Family 3',
                    explicit_operand='absent in every observed packet',
                    standalone_no_operand=rows[relative] == [0x0b02, 0x00f8],
                    standalone_00f8_packets=standalone,
                    coissued_suffix_00f8_packets=coissued,
                    other_00f8_pool_shapes=len(residual),
                    corpus_00f8_occurrences=inventory['occurrences'],
                    primary_streams=inventory['primary_streams'],
                    following_ff70_count=following_ff70,
                    following_ff70_by_successor_header=following_ff70_by_header),
                setexemode=exe,
                resolution=dict(
                    proven=[
                        'halfword label-target encoding (even byte target >> 1)',
                        '0080 occurs as a control word once in the primary render streams',
                        '0080 operand 0x43c2 doubles to 0x8784 = terminal standalone 00f8',
                        '00f8 has no explicit packet operand in the standalone and '
                        '3d06 suffix forms'],
                    hypotheses=[
                        '0080 owns the unclaimed pool halfword 0x43c2 (assumes no padding)',
                        'SetExeMode is CORE1 per-DSP schedule control, distinct from '
                        'render CALL/RETURN'],
                    unresolved=[
                        'numbered BMC register holding the saved continuation',
                        'condition bitfield or comparison-selector for 00f8/0080',
                        'saved return stack existence and nesting',
                        'transfer/issue delay and the number of packets per return',
                        'whether 0080 is CALL (saves continuation) or JUMP (no save)']),
                conclusion='00f8 can only return via implicit architectural '
                           'saved-continuation state; its exact register/stack/'
                           'delay remain unidentified.')


def _primary_streams(native):
    import lib
    from emulator_target_study import segment_stream, verify_list

    for cls, (defaults, driver, lists) in lib.pairs().items():
        render = [item for item in lists or [] if item[1] == 0]
        if not render or len(render) != 1:
            continue
        verify_list(native, render[0])
        segment = max(render[0][3], key=lambda item: item[1])
        yield cls, dict(stream=segment_stream(native, segment), segment=segment)


def trace_setexemode(core1_path):
    """Read the pinned CORE1 payload and derive the stock SetExeMode caller tuples.

    From the image: the payload digest, the veneer 0x61076aaa's target 0x01130b6c,
    the assertion string naming that function CBmcDspDrv::SetExeMode, and the five
    (dsp, mode, argument, event) calls of routine 0x610016b0 (jupiter_c1_study's
    enable_calls). The register packing is cited from earlier studies, not
    re-derived here.
    """
    from core1 import Core1
    from core1_xrefs import veneer_candidates
    from kernel_abi import read
    from jupiter_c1_study import enable_calls
    core = Core1(Path(core1_path))
    if hashlib.sha256(core.data).hexdigest() != CORE1_SHA256:
        raise ValueError('Expected the pinned Fantom CORE1 payload')
    routine, veneer, setter = 0x610016b0, 0x61076aaa, 0x01130b6c
    if not veneer_candidates(read(core, veneer, 10), veneer, setter):
        raise ValueError('SetExeMode veneer target differs')
    signature = b'void CBmcDspDrv::SetExeMode('
    if read(core, core.u32(setter + 0xb4), len(signature)) != signature:
        raise ValueError('SetExeMode assertion identity differs')
    calls = enable_calls(core, routine, veneer)
    return dict(core1_payload_sha256=CORE1_SHA256,
                routine=routine, veneer=veneer, setter=setter,
                setter_assertion=signature.decode()[:-1],
                calls=calls,
                cited_not_rederived=dict(
                    abi='SetExeMode packs event<<28 | mode<<24 | argument into a per-DSP '
                        'execution-control register (0x4110X310 / 0x41102310)',
                    getexe_reads='GetExeMode (0x01130be6) reads mode bits 25:24',
                    sources=['docs/BMC DSP packet and loader map.md',
                             'docs/jupiter-crossmodel-c1-study.md']),
                mode_enum_unknown='mode 0 = stop and mode 2 = run are not established.')


def main():
    import argparse
    import lib

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default=str(Path(lib.BASE) / 'call-return-study.json'),
                        help='JSON report path (default: local/call-return-study.json)')
    args = parser.parse_args()
    report = study()
    Path(args.out).write_text(json.dumps(report, indent=2, sort_keys=True))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
