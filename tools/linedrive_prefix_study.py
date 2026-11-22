"""LINEDRIVE quantized nonlinear prefix 00e..13e: per-word study + 20th admission.

Admits the exact LINEDRIVE input-mix/store slice 004..038 (native 2df884..2df8e4)
as profile `line_input_mix_store`, and inventories every word of the remaining
prefix 038..13e with an exact-context meaning or an explicit unresolved note.

Source: prepared ZENOLOGY arm64 SHA-256
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`, LINEDRIVE
logical program SHA-256
`a7306c45ee503e60061261f9fa0fde3f8dfc708e6c245b3868e917e6a7d3ea02` (bank A, base
0x4020). Only offline Capstone + the existing study kernels and pinned fixture
records are used; no vendor function, plugin, device or updater is executed.

The mix fragment computes, from independent channel inputs and the two
constructor-owned live mix coefficients M=field14 (object double 0x58) and
S=field24 (object double 0x78), the two mono-mixed values
  L' = fma(L, S, fma(L, M, R*M))   = M*(L+R) + S*L
  R' = fma(R, S, fma(L, M, R*M))   = M*(L+R) + S*R
and stores them through the afe0/bfe2 co-issued stores to ring cells 1 and 2,
while loading live coefficient C2 (float32) into port 5. The emulator computes this
itself; `study(execute_native=True)` compares it with the `native_stereo_mix` oracle
and with the native instructions 2df888..2df8a4 run on this CPU, on ORDER_CASES,
where every order in ALTERNATIVE_ORDERS gives a different result.

Fields 17/27 are the un-backreferenced second literal slots (equal to 14/24 in the
pinned bytes) with no separate constructor record; they are not separately acted on
by native and remain an explicit unresolved note rather than being silently
collapsed. The 2424/3467 double control carries one native R-mix; the exact split
of which control holds the arithmetic versus the coefficient reference is not
independently resolvable, so both re-derive the bit-identical right value (port 3
is unchanged by the packet). The observable cells 1/2 are compared with executed native instructions.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

from bmc_dsp import command_count, literal, packets
from bmc_emulator import execute_fragment
from bmc_subset import (DEFAULT_INPUT_ADDRESSES, assemble_line_input_mix_store,
                        disassemble_fragment)
from line_shaping_study import native_stereo_mix
from line_state_study import study as _state_study

NATIVE_SHA256 = 'b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30'
FIRMWARE_SHA256 = '6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154'
PROGRAM_SHA256 = 'a7306c45ee503e60061261f9fa0fde3f8dfc708e6c245b3868e917e6a7d3ea02'

# Controls whose exact-context DSP semantics the prior studies did not assign.
UNRESOLVED_CONTROLS = frozenset((
    0x5562, 0x7065, 0x2485, 0xfe10, 0xb9b2, 0xac99, 0xaed2, 0x1e10, 0x2490,
    0xaeda, 0x0e8b, 0x5424, 0x643e, 0x5464, 0x647e, 0xceae, 0x4086, 0x0044,
    0x1044))
ADMITTED_CONTROLS = frozenset((0x4822, 0x2424, 0x3467))


def native_mix_window(md, data):
    """Assert native 2df884..2df8e4 is exact and matches native_stereo_mix's order."""
    expected = [
        (0x2df888, 'ldr', 'd0, [x12]'), (0x2df88c, 'ldr', 'd1, [x11]'),
        (0x2df890, 'ldr', 'd2, [x8, #0x58]'), (0x2df894, 'fmul', 'd3, d1, d2'),
        (0x2df898, 'fmadd', 'd2, d0, d2, d3'),
        (0x2df89c, 'ldr', 'd3, [x8, #0x78]'),
        (0x2df8a0, 'fmadd', 'd0, d0, d3, d2'),
        (0x2df8a4, 'fmadd', 'd1, d1, d3, d2'),
        (0x2df8c4, 'str', 'd0, [x9, w14, uxtw #3]'),
        (0x2df8d8, 'str', 'd1, [x9, w13, uxtw #3]'),
    ]
    for address, mnemonic, operands in expected:
        ins = next(md.disasm(data[address:address + 4], address), None)
        if ins is None or (ins.mnemonic, ins.op_str) != (mnemonic, operands):
            raise ValueError(f'Native mix window differs at {address:#x}')
    return True


# Inputs for the order check. They are decimals with no exact binary64 value, so
# products and sums round, and the first case separates the reference order from
# every order in ALTERNATIVE_ORDERS (alternative_orders_differ() checks this).
ORDER_CASES = ((0.2, -0.1, 0.3, 0.7), (0.1, 0.7, 0.3, 0.9), (-0.3, 0.6, 0.7, 0.1))
STOCK_CASE = (0.2, -0.1, 0.0, 1.0)


def _shared_outer(shared, outer_fused):
    def mix(left, right, stereo):
        if outer_fused:
            return math.fma(left, stereo, shared), math.fma(right, stereo, shared)
        return left * stereo + shared, right * stereo + shared
    return mix


# Arithmetic orders the native window could have used instead of
# fmul d3,d1,d2 / fmadd d2,d0,d2,d3 / fmadd d0,d0,d3,d2 / fmadd d1,d1,d3,d2.
ALTERNATIVE_ORDERS = {
    'shared operands swapped fma(R,M,L*M)':
        lambda L, R, M, S: _shared_outer(math.fma(R, M, L * M), True)(L, R, S),
    'shared unfused L*M+R*M':
        lambda L, R, M, S: _shared_outer(L * M + R * M, True)(L, R, S),
    'shared factored (L+R)*M':
        lambda L, R, M, S: _shared_outer((L + R) * M, True)(L, R, S),
    'outer unfused L*S+shared':
        lambda L, R, M, S: _shared_outer(math.fma(L, M, R * M), False)(L, R, S),
    'all unfused':
        lambda L, R, M, S: _shared_outer(L * M + R * M, False)(L, R, S),
    'reassociated L*M+(R*M+L*S)':
        lambda L, R, M, S: (L * M + (R * M + L * S), R * M + (L * M + R * S)),
}


def alternative_orders_differ(cases=ORDER_CASES):
    """Name, per alternative order, the cases where it differs from native_stereo_mix."""
    result = {}
    for name, order in ALTERNATIVE_ORDERS.items():
        result[name] = [list(case) for case in cases
                        if order(*case) != native_stereo_mix(case[0], case[1], mono=case[2], stereo=case[3])]
    return result


NATIVE_MIX_START, NATIVE_MIX_END = 0x2df888, 0x2df8a8
# mov x12,x0; mov x11,x1; mov x8,x2 (the window's pointer registers), then the
# native window verbatim, then stp d0,d1,[x3]; ret.
_PROLOGUE = bytes.fromhex('ec0300aa' 'eb0301aa' 'e80302aa')
_EPILOGUE = bytes.fromhex('6004006d' 'c0035fd6')


def native_mix_stub(native_bytes):
    """Wrap the verbatim native bytes 2df888..2df8a4 in a callable stub."""
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    md.detail = True
    native_mix_window(md, native_bytes)
    code = _PROLOGUE + native_bytes[NATIVE_MIX_START:NATIVE_MIX_END] + _EPILOGUE
    listing = [(ins.mnemonic, ins.op_str) for ins in md.disasm(code, 0)]
    if listing[:3] != [('mov', 'x12, x0'), ('mov', 'x11, x1'), ('mov', 'x8, x2')] \
            or listing[-2:] != [('stp', 'd0, d1, [x3]'), ('ret', '')] or len(listing) != 13:
        raise ValueError('Native mix stub does not disassemble as built')
    return code


def execute_native_mix(native_bytes, cases):
    """Run the native mix instructions on this CPU; return (L', R') per case.

    Only the pinned window's own fmul/fmadd/ldr bytes do the arithmetic; the
    stub supplies the pointers (x12 -> L, x11 -> R, x8 -> object with M at 0x58
    and S at 0x78) and stores d0/d1, the registers the native code stores to
    ring cells 1 and 2 at 2df8c4/2df8d8.
    """
    import ctypes
    from native_callback_fixture import executable_mapping
    code = native_mix_stub(native_bytes)
    results = []
    with executable_mapping(code) as address:
        function = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p,
                                    ctypes.c_void_p, ctypes.c_void_p)(address)
        for left, right, mono, stereo in cases:
            values = (ctypes.c_double * 2)(left, right)
            obj = (ctypes.c_double * 16)()
            obj[0x58 // 8], obj[0x78 // 8] = mono, stereo
            out = (ctypes.c_double * 2)()
            function(ctypes.addressof(values), ctypes.addressof(values) + 8,
                     ctypes.addressof(obj), ctypes.addressof(out))
            results.append((out[0], out[1]))
    return results


def _classify_word(offset, word, controls, native_access_by_rel, index):
    """Give one word in 00e..13e an exact-context meaning or an unresolved note."""
    if index == 0:
        return dict(role='packet_header', control=word,
                    meaning='Packet header (operation count / length); not an arithmetic word.')
    if offset in native_access_by_rel:
        return native_access_by_rel[offset]
    if word in ADMITTED_CONTROLS:
        return dict(role='admitted_control', control=word,
                    meaning='Input-mix arithmetic in the admitted 004..038 slice (native 2df894..2df8a4).')
    if word & 0xff0 == 0xfe0 and not word & 1:
        return dict(role='transfer', control=word,
                    meaning='Generic data/coefficient transfer handled by the fragment interpreter.')
    if word in controls:
        return dict(role='unresolved_control', control=word,
                    meaning='Exact DSP control semantics not admitted; native-window context only.')
    return dict(role='pool_word', control=word,
                meaning='Shared-pool literal/reference word; width/reference role not individually proven here.')


def study(native_bytes=None, program_bytes=None, *, execute_native=False):
    import capstone
    import lib
    import parse
    if native_bytes is None:
        native_bytes = lib.Z
    if hashlib.sha256(native_bytes).hexdigest() != NATIVE_SHA256:
        raise ValueError('Unsupported native artifact')
    length, stream, *_ = parse.program('SIM_MFX_LINEDRIVE')
    if length != 0x242 or hashlib.sha256(stream[:length]).hexdigest() != PROGRAM_SHA256:
        raise ValueError('Unsupported LINEDRIVE program')
    # Re-use the pinned state study to reproduce the exact native ring access map
    # (object_field -> program relative byte -> logical data cell), fail-closed.
    state = _state_study()
    accesses = state['accesses']  # each: pc, kind, object_field, relative, address
    native_access_by_rel = {}
    for a in accesses:
        native_access_by_rel[a['relative']] = dict(
            role='data_reference',
            relative=f'0x{a["relative"]:04x}',
            cell=f'0x{a["address"]:04x}',
            native_kind=a['kind'],
            native_pc=f'0x{a["pc"]:08x}',
            meaning=f'Logical data-cell reference: native {a["kind"]} at {a["pc"]:#x} to cell {a["address"]:#x}.')

    admitted = stream[4:0x38]  # 004..038, 52 bytes
    spec = disassemble_fragment(admitted)
    if assemble_line_input_mix_store(spec) != admitted:
        raise ValueError('Admitted mix fragment does not round-trip the pinned bytes')
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    md.detail = True
    native_mix_window(md, native_bytes)

    # Fixtures: the stock defaults (M=0, S=1) and the order cases. Each is run three
    # ways: the emulator on the assembled fragment, the native_stereo_mix oracle, and
    # the native instructions themselves on this CPU (execute_native=True).
    cases = (STOCK_CASE, *ORDER_CASES)
    native = execute_native_mix(native_bytes, cases) if execute_native else [None] * len(cases)
    fixtures = []
    for (left, right, mono, stereo), native_pair in zip(cases, native, strict=True):
        fragment = assemble_line_input_mix_store(dict(spec, mono=mono, stereo=stereo))
        c2 = 0.5
        result = execute_fragment(fragment, {}, {2: c2},
                                  {0x2016: left, 0x2017: right}, native_literals=(mono, stereo))
        expected = native_stereo_mix(left, right, mono=mono, stereo=stereo)
        fixtures.append(dict(mono=mono, stereo=stereo, left=left, right=right,
                             cell1=result['data'][1], cell2=result['data'][2],
                             expected_cell1=expected[0], expected_cell2=expected[1],
                             native_cell1=None if native_pair is None else native_pair[0],
                             native_cell2=None if native_pair is None else native_pair[1],
                             coeff_slot2_port=result['ports'][5]))
    if not fixtures or any(f['cell1'] != f['expected_cell1'] or f['cell2'] != f['expected_cell2']
                           or f['coeff_slot2_port'] != fixtures[0]['coeff_slot2_port'] for f in fixtures):
        raise ValueError('Mix fixture disagrees with the native_stereo_mix oracle')
    if execute_native and any((f['native_cell1'], f['native_cell2']) != (f['cell1'], f['cell2'])
                              for f in fixtures):
        raise ValueError('Mix fixture disagrees with the executed native instructions')
    differ = alternative_orders_differ()
    if any(not hits for hits in differ.values()):
        raise ValueError('An alternative arithmetic order is not separated by the order cases')

    # Per-word inventory for 00e..13e.
    per_word = []
    for offset, words in packets(stream[:0x13e]):
        if offset < 0x0e:
            continue
        count = command_count(words[0])
        controls = set(words[1:1 + count])
        for index, word in enumerate(words):
            woff = offset + 2 * index
            entry = dict(offset=f'0x{woff:04x}', word=f'0x{word:04x}', packet=f'0x{offset:04x}')
            entry.update(_classify_word(woff, word, controls, native_access_by_rel, index))
            per_word.append(entry)
    admitted_words = [w for w in per_word if w['role'] in ('admitted_control', 'data_reference', 'transfer')]
    gap_words = [w for w in per_word if w['role'] == 'unresolved_control']
    first_blocking = gap_words[0]['word'] if gap_words else None

    return dict(
        cls='SIM_MFX_LINEDRIVE',
        native_sha256=NATIVE_SHA256,
        program_sha256=PROGRAM_SHA256,
        admittance=dict(profile='line_input_mix_store', region='004..038',
                        logical_bytes=0x38 - 0x04, native_window='2df884..2df8e4',
                        roundtrip_pinned=True,
                        exact_fixtures=fixtures,
                        native_executed=execute_native,
                        alternative_orders_differ=differ,
                        mix_identity=dict(M_field='0x14', M_default=spec['mono'],
                                          S_field='0x24', S_default=spec['stereo'],
                                          M_object_double='0x58', S_object_double='0x78',
                                          coefficient_slot=2),
                        unresolved_within_admission=['fields 17/27 second-slot ownership/tie',
                                                     '2424/3467 per-control arithmetic split'],
                        live_coefficient_float32=True),
        region='00e..13e',
        per_word=per_word,
        admitted_words=len(admitted_words),
        unresolved_control_words=gap_words,
        first_blocking_word=first_blocking,
        remaining_region='038..13e (shaping/drive-gain/quantizer/smoothing/factor)',
        limits=['Fields 17/27 are un-backreferenced second literal slots with no separate',
                'constructor record; native reads only field14/field24 doubles.',
                'The 2424/3467 exact split is not resolvable; the observable cells 1/2 are.',
                'The drive-gain/quantizer controls 5562..1044 remain wholly unadmitted.',
                'No silicon precision, ring advance, cadence or wiring is claimed.'],
        profile_number=20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=None)
    parser.add_argument('--execute-native', action='store_true',
                        help='Also run the pinned native mix instructions on this CPU (macOS ARM64)')
    args = parser.parse_args()
    result = study(execute_native=args.execute_native)
    text = json.dumps(result, indent=2, allow_nan=False)
    if args.out is not None:
        args.out.write_text(text + '\n')
    print(text)


if __name__ == '__main__':
    main()
