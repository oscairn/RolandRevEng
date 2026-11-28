"""Fixture routings that run the same way in the native tick (native_tick.py) and in
the Python tick model (tick.py). The routing is the fixture's own, standing in for
CSimDSP4Routing/CSimDSP5Routing; what is compared is everything around it:
VProcSync's order, DramioProc, the four memory steps and the Mxm swap.

Fixture data path, per frame:
  DSP4 routing: host frame (L, R) -> tag2 cells 0x16/0x17; the effect (FDRV, or a
  pass-through) reads 0x16/0x17 and writes 0x18/0x19; the routing copies 0x18/0x19
  to drm cells 0x2d8/0x2d9 (the cell CSimDSP4Routing itself stores to).
  DSP4 DRAM-IO writes drm 0x2d8/0x2d9 to DRAM 0x100/0x101; DSP5 DRAM-IO reads DRAM
  0x101/0x102 into its drm 0x10/0x11 (DSP4 has stepped the shared DRAM ring by then).
  DSP5 routing: drm 0x10/0x11 -> Mxm mix side 0/1. The host reads Mxm out side 0/1.
"""
import ctypes
import struct

import bmc_native_tick as nt

DSP4_WRITES = [(0x2d8, 0x100), (0x2d9, 0x101)]
DSP5_READS = [(0x101, 0x10), (0x102, 0x11)]


# ---- Python model side -------------------------------------------------------------

def model_routing4(effect):
    def routing(chip, dsp, inputs):
        dsp.tag2.write(0x16, inputs[0]); dsp.tag2.write(0x17, inputs[1])
        effect(dsp)
        dsp.drm_now()[0x2d8] = dsp.tag2.read(0x18)
        dsp.drm_now()[0x2d9] = dsp.tag2.read(0x19)
    return routing


def model_routing5(chip, dsp, inputs):
    chip.wr_mix(0, dsp.drm_now()[0x10]); chip.wr_mix(1, dsp.drm_now()[0x11])


def passthrough_effect(dsp):
    dsp.tag2.write(0x18, dsp.tag2.read(0x16)); dsp.tag2.write(0x19, dsp.tag2.read(0x17))
    dsp.tag0.write(0x40 + dsp.base, dsp.tag2.read(0x16))   # also leave a trace in the tag0 ring


def model_chip(effect, policy='native', tag0=None, coefficients=None):
    import bmc_tick as tick
    chip = tick.Chip(model_routing4(effect), model_routing5, policy, tag0)
    chip.dsp4.writes, chip.dsp5.reads = list(DSP4_WRITES), list(DSP5_READS)
    for slot, value in (coefficients or {}).items():
        chip.dsp4.set_coefficient(slot, value)
    return chip


# ---- native side ---------------------------------------------------------------------

class NativeFixture:
    """Builds a NativeTick whose routing callbacks implement the same data path."""

    def __init__(self, frames, inputs, effect=None, tag0=None):
        self.frames, self.inputs, self.effect, self.tag0 = frames, inputs, effect, tag0
        self.state = {}
        self.tick = nt.NativeTick(self._routing4, self._routing5, frames)

    def _cell(self, dsp, ring, address):
        o = self.state['o']
        desc, array = o[f'{ring}_desc{dsp}'], o[f'{ring}{dsp}']
        return array, (address - nt.origin(desc)) & 0x7ff

    def _routing4(self, obj, inputs, outputs):
        o = self.state['o']
        pointers = ctypes.cast(inputs, ctypes.POINTER(ctypes.c_void_p))
        for channel, cell in ((0, 0x16), (1, 0x17)):
            array, index = self._cell(4, 'tag2', cell)
            array[index] = ctypes.cast(pointers[channel], ctypes.POINTER(ctypes.c_double))[0]
        if self.effect is None:
            for src, dst in ((0x16, 0x18), (0x17, 0x19)):
                a, i = self._cell(4, 'tag2', src); b, j = self._cell(4, 'tag2', dst)
                b[j] = a[i]
            a, i = self._cell(4, 'tag2', 0x16); t, k = self._cell(4, 'tag0', 0x40)
            t[k] = a[i]
        else:
            self.effect(self)
        drm = o['drm4_' + nt.drm_current(o, 4)]
        for src, index in ((0x18, 0x2d8), (0x19, 0x2d9)):
            a, i = self._cell(4, 'tag2', src)
            drm[index] = a[i]

    def _routing5(self, obj, inputs, outputs):
        o = self.state['o']
        drm = o['drm5_' + nt.drm_current(o, 5)]
        mxm = ctypes.addressof(o['mxm'])
        self.state['wr'](mxm, 0, drm[0x10]); self.state['wr'](mxm, 1, drm[0x11])

    def setup(self, base):
        o = self.tick.build(base, self.tag0)
        self.state['o'] = o
        for frame, (left, right) in enumerate(self.inputs):
            o['channels'][0][frame], o['channels'][1][frame] = left, right
        self.tick.set_records(o, 4, writes=DSP4_WRITES)
        self.tick.set_records(o, 5, reads=DSP5_READS)
        self.state['wr'] = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_ushort, ctypes.c_double)(
            self.tick.address(base, nt.SYMBOLS['wr_mix']))
        self.state['rd'] = ctypes.CFUNCTYPE(ctypes.c_double, ctypes.c_void_p, ctypes.c_ushort)(
            self.tick.address(base, nt.SYMBOLS['rd_out']))
        return o

    def run(self):
        """Yield per frame: host outputs (via native RdOutSide) and the objects."""
        for frame, o in self.tick.run(self.setup, self.frames):
            mxm = ctypes.addressof(o['mxm'])
            yield frame, (self.state['rd'](mxm, 0), self.state['rd'](mxm, 1)), o


def float32_inputs(frames):
    """Distinct per frame and per channel, exactly representable after float->double."""
    import math
    f = lambda v: struct.unpack('<f', struct.pack('<f', v))[0]
    return [(f(.08 * math.sin(2 * math.pi * 220 * n / 48000) + 1e-3 * n / frames),
             f(-.06 * math.cos(2 * math.pi * 337 * n / 48000) - 2e-3 * n / frames)) for n in range(frames)]


def snapshot_native(o):
    """Comparable state: rings, origins, drm buffers in current/other order, Mxm banks."""
    cur4, cur5 = nt.drm_current(o, 4), nt.drm_current(o, 5)
    other = {'a': 'b', 'b': 'a'}
    mix, out = nt.mxm_banks(o)
    raw = bytes(o['mxm'])
    bank = lambda k: struct.unpack_from('<512d', raw, 0x20 + 0x1200 * k)
    return dict(
        origins=(nt.origin(o['tag0_desc4']), nt.origin(o['tag2_desc4']), nt.origin(o['dram_desc']),
                 nt.origin(o['tag0_desc5']), nt.origin(o['tag2_desc5'])),
        tag0_4=bytes(o['tag04']), tag2_4=bytes(o['tag24']), tag0_5=bytes(o['tag05']), tag2_5=bytes(o['tag25']),
        drm4=(bytes(o['drm4_' + cur4]), bytes(o['drm4_' + other[cur4]])),
        drm5=(bytes(o['drm5_' + cur5]), bytes(o['drm5_' + other[cur5]])),
        mxm=(mix, out, struct.pack('<512d', *bank(mix)), struct.pack('<512d', *bank(out))))


def snapshot_model(chip):
    pack = lambda cells: struct.pack(f'<{len(cells)}d', *cells)
    d4, d5 = chip.dsp4, chip.dsp5
    return dict(
        origins=(d4.tag0.origin, d4.tag2.origin, chip.dram.origin, d5.tag0.origin, d5.tag2.origin),
        tag0_4=pack(d4.tag0.cells), tag2_4=pack(d4.tag2.cells), tag0_5=pack(d5.tag0.cells),
        tag2_5=pack(d5.tag2.cells),
        drm4=(pack(d4.drm[d4.current]), pack(d4.drm[d4.current ^ 1])),
        drm5=(pack(d5.drm[d5.current]), pack(d5.drm[d5.current ^ 1])),
        mxm=(chip.mix, chip.out, pack(chip.mxm[chip.mix]), pack(chip.mxm[chip.out])))


def dram_cells_native(o, addresses):
    return [o['dram'][a] for a in addresses]


def dram_cells_model(chip, addresses):
    return [chip.dram.cells.get(a, 0.0) for a in addresses]


# ---- FDRV: the native SIM_MFX_FDRV callback vs the packet interpreter ----------------

def fdrv_native_effect(invoke, fixture):
    """Effect callback for NativeFixture: call the pinned FDRV callback with its input and
    output pointers on tag2 cells 0x16/0x17 and 0x18/0x19, as CSimDSP4Routing passes them."""
    def effect(native):
        cells = [native._cell(4, 'tag2', c) for c in (0x16, 0x17, 0x18, 0x19)]
        ptr = [ctypes.addressof(a) + 8 * i for a, i in cells]
        ins = (ctypes.c_void_p * 2)(ptr[0], ptr[1])
        outs = (ctypes.c_void_p * 2)(ptr[2], ptr[3])
        invoke(ctypes.addressof(fixture.wrapper), ctypes.addressof(ins), ctypes.addressof(outs))
    return effect


def fdrv_legacy_effect(programs, specs):
    """Python effect: the repo's profile-gated execute_fragment per fragment (as
    fdrv_output_study.execute_frame does), with tick-model addressing."""
    from bmc_dsp import packets
    from bmc_emulator import execute_fragment
    from bmc_fdrv_fixture import BRIDGES

    def effect(dsp):
        scratch, io = {}, {0x2016: dsp.tag2.read(0x16), 0x2017: dsp.tag2.read(0x17)}
        stage = None
        for program, spec in zip(programs, specs):
            data = {c: scratch[c] if c in BRIDGES else dsp.load(c) for c in spec['sources']}
            stage = execute_fragment(program, data, dsp.coefficients, io)
            for (_, _), trace in zip(packets(program), stage['trace']):
                for cell, value in trace['writes'].items():
                    if cell in BRIDGES:
                        scratch[cell] = value
                    else:
                        dsp.store(cell, value)
        dsp.store(0x2018, stage['ports'][0]); dsp.store(0x2019, stage['ports'][4])
    return effect


class BridgeMemory:
    """tick.Dsp memory, except the four synthetic bridge cells, which live for one program run."""

    def __init__(self, dsp):
        from bmc_fdrv_fixture import BRIDGES
        self.dsp, self.bridges, self.scratch = dsp, BRIDGES, {}

    def load(self, address):
        return self.scratch[address] if address in self.bridges else self.dsp.load(address)

    def store(self, address, value):
        if address in self.bridges:
            self.scratch[address] = value
        else:
            self.dsp.store(address, value)


def fdrv_interp_effect(program):
    """Python effect: the shape-gated interpreter runs the whole FDRV byte program (eleven
    fragments and the stock output store) in one pass, ports carried across packets."""
    import bmc_interp as interp

    def effect(dsp):
        interp.run(program, BridgeMemory(dsp))
    return effect
