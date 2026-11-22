"""The repo's complete-FDRV native fixture (tools/fdrv_filter_study.native_check,
compare_full=True, default parameters), split so a tick loop can drive it.

native(): the pinned SIM_MFX_FDRV callback bytes, its constructor context with live
coefficient records, and a RingFixture (wrapper -> ... -> ring descriptor), set up
exactly as native_check sets them for compare_full (same values, same initial ring).
programs(): the eleven admitted FDRV fragments (1,692 bytes) for the same parameters,
plus the stock output-store packet that follows the FDRV return in every image.
"""
import ctypes
import struct

import bmc_survey as survey  # noqa: F401
import lib

TAPS, DRIVE = (.5, .25, -.125), '0656d2'
DRIVES = ('0656d2', '100000')   # the ZENOLOGY and the Fantom drive literal
CASCADE = (.5, .25, -.125, .75, -.1875, .0625)
OUTPUT = (.125, -.25, .5, .75, -.1875)
BRIDGES = (0x60, 0x61, 0x62, 0x63)   # synthetic stores between profiles; ports in the stock program
STOCK_OUTPUT = (0x1e05, 0x8fe0, 0xcfe2, 0x2018, 0x2019)  # follows `2d04 0403 4503 00f8`


def initial_ring():
    return [((index * 37 % 101) - 50) / 10000 for index in range(2048)]


def coefficient_values():
    from line_shaping_study import _float32
    values = [0.0] * 20
    values[5] = 1.0
    values[10:15] = [-.4973, -.2531, .3737, .1279, -.0623]
    values[5:8] = list(map(_float32, (.7313, .1279, .0623)))
    values[8] = _float32(.3737)
    values[9] = _float32(.6187)
    values[15:20] = list(map(_float32, (-.3813, -.4171, .2937, .1739, -.0823)))
    values[0] = _float32(8192.)
    values[1] = _float32(.7313)
    values[2:5] = list(map(_float32, (.4137, .7313, .8279)))
    return values


def programs(drive=DRIVE):
    from bmc_dsp import assemble
    from bmc_subset import assemble_fragment
    from fdrv_output_study import program_specs
    specs = program_specs(TAPS, drive, CASCADE, OUTPUT)
    return [assemble_fragment(s) for s in specs], specs, assemble([list(STOCK_OUTPUT)])


def native(drive=DRIVE):
    """Return (callback code, keep-alive dict) set up as native_check(compare_full=True)."""
    from coefficient_shift_study import coefficient_context
    from fdrv_filter_study import report
    from fdrv_resample_study import DRIVE_SCALES
    from fdrv_post_cubic_study import POST_SCALES, DRIVE_TO_POST
    from native_callback_fixture import RingFixture
    from transfer_study import constructor_memory
    checked = report()
    _, constructor, pointers, entry, instructions = coefficient_context('SIM_MFX_FDRV')
    if (entry, instructions[-1].address + 4) != tuple(checked['callback']) or pointers != {
            0x820 + 8 * slot: slot for slot in range(20)}:
        raise ValueError('FDRV callback or live pointer layout differs')
    allowed = {'add', 'and', 'cmp', 'csel', 'csinc', 'fadd', 'fcmp', 'fcsel', 'fcvt', 'fmadd',
               'fmin', 'fmov', 'fmsub', 'fmul', 'fnmsub', 'fnmul', 'fsub', 'ldp', 'ldr',
               'mov', 'stp', 'str', 'sub', 'ubfiz'}
    if ([i.address for i in instructions] != list(range(entry, checked['callback'][1], 4))
            or (instructions[-1].mnemonic, instructions[-1].op_str) != ('ret', '')
            or any(i.mnemonic not in allowed for i in instructions[:-1])):
        raise ValueError('Expected the checked call-free position-independent FDRV callback')
    image = bytearray(0x8c0)
    for offset, value in constructor_memory(constructor, lib.Z).items():
        if not 0 <= offset < 0x820:
            raise ValueError('FDRV constructor data overlaps live pointers')
        image[offset] = value
    context = ctypes.create_string_buffer(bytes(image), len(image))
    for offset, value in zip((0x48, 0x58, 0x68), TAPS):
        struct.pack_into('<d', context, offset, value)
    struct.pack_into('<d', context, 0x28, DRIVE_SCALES[drive])
    struct.pack_into('<d', context, 0x38, POST_SCALES[DRIVE_TO_POST[drive]])
    for offset, value in zip((0x78, 0x88, 0x98, 0xa8, 0xb8, 0xc8), CASCADE):
        struct.pack_into('<d', context, offset, value)
    for offset, value in zip((0xe8, 0x108, 0xf8, 0x118, 0xd8), OUTPUT):
        struct.pack_into('<d', context, offset, value)
    values = coefficient_values()
    records = []
    for offset, slot in pointers.items():
        record = ctypes.create_string_buffer(0x48)
        struct.pack_into('<f', record, 0x28, values[slot])
        records.append(record)
        struct.pack_into('<Q', context, offset, ctypes.addressof(record))
    fixture = RingFixture(context)
    for bank in (0x80, 0x100):
        struct.pack_into('<3dI', fixture.owner, bank, -11, 23, -37, 0)
    for index, value in enumerate(initial_ring()):
        fixture.ring[index] = value
    code = lib.Z[entry:checked['callback'][1]]
    return code, dict(context=context, records=records, fixture=fixture, values=values)
