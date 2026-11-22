"""Per-sample tick model of the BMC render DSPs, as the plug-in's native model runs it.

One host frame (TICK.md has the evidence for every step):
  1. CBMCMxm::VProcSync: the mix/out banks swap (mix side written this frame,
     out side = last frame's mix side; first RdMixSide of a cell in a frame reads 0).
  2. DSP4: routing program (fixture callback here), DramioProc, then slot 0 of its four
     memory objects: tag0 ring origin+1, tag2 ring origin+1, DRAM ring origin+1, drm swap.
  3. DSP5: routing program, DramioProc, tag0 +1, tag2 +1, drm swap (it does not step
     the DRAM ring, which DSP4 and DSP5 share).
  4. The host reads Mxm out side cells 0/1.

Addresses: a tag-0 operand a reads cell (a + P - O0) & 0x7ff, a tag-2 operand reads
((a & 0xfff) - O2) & 0x7ff (the routing writes 0x16..0x19 that way), a DRAM-IO
address d reads (d - Od) & 0x3fffff, drm indices are direct. Coefficients are binary32.
"""
import struct

RING, DRAM = 2048, 0x400000


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


class Ring:
    def __init__(self, size, cells=None):
        self.size, self.mask, self.origin = size, size - 1, 0
        self.cells = list(cells) if cells is not None else ([0.0] * size if size <= RING else {})

    def index(self, address):
        return (address - self.origin) & self.mask

    def read(self, address):
        cells = self.cells
        return cells[self.index(address)] if isinstance(cells, list) else cells.get(self.index(address), 0.0)

    def write(self, address, value):
        self.cells[self.index(address)] = value

    def step(self):
        self.origin = (self.origin + 1) & self.mask


class Dsp:
    def __init__(self, number, tag0=None):
        self.number = number
        self.tag0, self.tag2 = Ring(RING, tag0), Ring(RING)
        self.drm, self.current = [[0.0] * 0x600, [0.0] * 0x600], 0
        self.writes, self.reads = [], []   # (drm index, DRAM address), (DRAM address, drm index)
        self.base = 0                      # P: the wrapper base added to tag-0 operands
        self.coefficients = {}
        self.iomd = {}                     # tag-6 (IOMD, 60xx) stores: kept for inspection, never read

    def drm_now(self):
        return self.drm[self.current]

    def load(self, address):
        tag = address >> 12
        if tag == 0:
            return self.tag0.read(address + self.base)
        if tag == 2:
            return self.tag2.read(address & 0xfff)
        if tag == 0xc:
            if (address & 0xfff) not in self.coefficients:
                raise ValueError(f'Missing coefficient {address & 0xfff:#x}')
            return self.coefficients[address & 0xfff]
        raise ValueError(f'Unsupported load tag {tag:x} ({address:#06x})')

    def store(self, address, value):
        tag = address >> 12
        if tag == 0:
            self.tag0.write(address + self.base, value)
        elif tag == 2:
            self.tag2.write(address & 0xfff, value)
        elif tag == 6:
            self.iomd[address] = value
        else:
            raise ValueError(f'Unsupported store tag {tag:x} ({address:#06x})')

    def set_coefficient(self, slot, value):
        self.coefficients[slot] = f32(value)  # the live-coefficient record holds a float32


class Chip:
    """Policies other than the default exist so tests can show they give other results."""
    POLICIES = ('native', 'advance_before', 'no_advance', 'dram_after_step', 'no_drm_swap',
                'dsp5_steps_dram', 'no_mxm_swap', 'dsp5_first')

    def __init__(self, dsp4_routing, dsp5_routing, policy='native', tag0_dsp4=None):
        if policy not in self.POLICIES:
            raise ValueError(policy)
        self.policy = policy
        self.dsp4, self.dsp5 = Dsp(4, tag0_dsp4), Dsp(5)
        self.dram = Ring(DRAM)
        self.mxm = [[0.0] * 0x200, [0.0] * 0x200]
        self.flags = [[0] * 0x200, [0] * 0x200]
        self.mix = self.out = 0
        self.routing = {4: dsp4_routing, 5: dsp5_routing}

    # CBMCMxm accessors (0x2a808..0x2a8a4)
    def wr_mix(self, index, value):
        self.mxm[self.mix][index] = value

    def rd_mix(self, index):
        if not self.flags[self.mix][index]:
            self.flags[self.mix][index] = 1
            return 0.0
        return self.mxm[self.mix][index]

    def rd_out(self, index):
        return self.mxm[self.out][index]

    def _mxm_sync(self):
        if self.policy != 'no_mxm_swap':
            self.out, self.mix = self.mix, self.mix ^ 1
        self.flags[self.mix] = [0] * 0x200

    def _dramio(self, dsp):
        other = dsp.drm[dsp.current ^ 1] if self.policy != 'no_drm_swap' else dsp.drm[dsp.current]
        for index, address in dsp.writes:
            self.dram.write(address, other[index])
        for address, index in dsp.reads:
            other[index] = self.dram.read(address)

    def _steps(self, dsp, dram):
        if self.policy == 'no_advance':
            return
        dsp.tag0.step(); dsp.tag2.step()
        if dram:
            self.dram.step()
        if self.policy != 'no_drm_swap':
            dsp.current ^= 1

    def _dsp(self, dsp, inputs):
        dram = dsp.number == 4 or self.policy == 'dsp5_steps_dram'
        if self.policy == 'advance_before':
            self._steps(dsp, dram)
        if self.policy == 'dram_after_step':
            self.routing[dsp.number](self, dsp, inputs)
            self._steps(dsp, dram)
            self._dramio(dsp)
            return
        self.routing[dsp.number](self, dsp, inputs)
        self._dramio(dsp)
        if self.policy != 'advance_before':
            self._steps(dsp, dram)

    def frame(self, inputs):
        """One host frame; returns the host output pair (Mxm out side 0/1)."""
        self._mxm_sync()
        order = (self.dsp5, self.dsp4) if self.policy == 'dsp5_first' else (self.dsp4, self.dsp5)
        for dsp in order:
            self._dsp(dsp, inputs if dsp.number == 4 else None)
        return self.rd_out(0), self.rd_out(1)
