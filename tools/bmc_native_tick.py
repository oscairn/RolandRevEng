"""Run the plug-in's own per-sample tick natively on this Mac (macOS ARM64).

Maps the pinned zen_arm64 bytes of
  CBMCSysRoutingMuseMaster::SendSyncDirectDSP45   0x32649c  (one host frame)
  CEfctPrm::VProcSync(float**)                    0x166278  (DSP4 then DSP5)
  CSimDSP4_Core::VProcSync(float**) / DramioProc  0x16c050 / 0x16c1e8
  CSimDSP5_Core::VProcSync() / DramioProc         0x29260c / 0x292674
  memory-object slot 0 bodies                     0x2ac55c..0x2ac580, 0x2ac5a0..0x2ac5b0
  CBMCMxm::VProcSync and Rd/Wr accessors          0x2a808..0x2a960
into one executable page, relinks their direct branches to each other, binds
new[]/delete[] to libc malloc/free, and routes every other direct branch to a
trap that records the call (a test asserts none happens). The routing objects
(CSimDSP4Routing / CSimDSP5Routing in the plug-in) are replaced by Python
callbacks: the fixture's own routing, not Roland's.

Objects are built from the layouts the code itself uses (offsets in TICK.md).
Nothing here touches a device; vendor bytes are read from the local corpus only.
"""
import ctypes
import struct

import bmc_survey as survey  # noqa: F401  (corpus path, repo tools on sys.path)
import lib
from native_callback_fixture import executable_mapping

TRAMPOLINE = bytes.fromhex('5000005800021fd6')  # LDR X16, #8; BR X16; .quad target
RANGES = ((0x32649c, 0x3264f8), (0x166278, 0x1662a0), (0x16c050, 0x16c3ec),
          (0x29260c, 0x292770), (0x2ac55c, 0x2ac584), (0x2ac5a0, 0x2ac5b4), (0x2a808, 0x2a960))
NEW_ARRAY, DELETE_ARRAY = 0x6d8608, 0x6d85f0          # __Znam, __ZdaPv (xcrun otool -Iv)
SYMBOLS = dict(send_sync=0x32649c, mxm_vprocsync=0x2a8b4, wr_mix=0x2a860, rd_out=0x2a878,
               ring_step=0x2ac570, dram_step=0x2ac5a0, drm_swap=0x2ac55c)
EXPECTED_SHA256 = 'b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30'


def relocate(ranges, externals):
    """Concatenate code ranges; relink B/BL; trampolines for externals and traps."""
    import capstone
    z = lib.Z
    layout, code = {}, bytearray()
    for start, end in ranges:
        layout[start] = (len(code), end)
        code += z[start:end]

    def mapped(target):
        for start, (offset, end) in layout.items():
            if start <= target < end:
                return offset + target - start
        return None
    tramps, traps = {}, []
    patches = []
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    for start, (offset, end) in layout.items():
        decoded = list(md.disasm(z[start:end], start))
        if [i.address for i in decoded] != list(range(start, end, 4)):
            raise ValueError(f'Incomplete decoding in {start:#x}..{end:#x}')
        for ins in decoded:
            word = struct.unpack_from('<I', z, ins.address)[0]
            if ins.mnemonic in ('adr', 'adrp') or (ins.mnemonic.startswith('ldr') and '[' not in ins.op_str):
                raise ValueError(f'PC-relative instruction at {ins.address:#x}')
            here = offset + ins.address - start
            if word >> 26 in (0x05, 0x25):  # B / BL imm26
                imm = word & 0x3ffffff
                target = ins.address + 4 * (imm - (1 << 26) if imm & (1 << 25) else imm)
                patches.append((here, word & 0xfc000000, target))
            elif ins.mnemonic.startswith(('b.', 'cbz', 'cbnz', 'tbz', 'tbnz')):
                target = int(ins.op_str.split('#')[-1], 16)
                if not start <= target < end:
                    raise ValueError(f'Conditional branch leaves its range at {ins.address:#x}')
    code += b'\x1f\x20\x03\xd5' * ((-len(code) % 16) // 4)
    for here, opcode, target in patches:
        destination = mapped(target)
        if destination is None:
            if target not in tramps:
                tramps[target] = len(code)
                code += TRAMPOLINE + struct.pack('<Q', 0)  # address filled below
                if target not in externals:
                    traps.append(target)
            destination = tramps[target]
        delta = (destination - here) // 4
        struct.pack_into('<I', code, here, opcode | (delta & 0x3ffffff))
    return code, layout, tramps, traps


class NativeTick:
    """One native host frame per call of `frame()`; objects live as long as self."""

    def __init__(self, dsp4_routing, dsp5_routing, frames, nch=2):
        import hashlib
        if hashlib.sha256(lib.Z).hexdigest() != EXPECTED_SHA256:
            raise ValueError('Expected the pinned zen_arm64 image')
        self.trap_calls = []
        libc = ctypes.CDLL(None)
        self._keep = []
        externals = {NEW_ARRAY: ctypes.cast(libc.malloc, ctypes.c_void_p).value,
                     DELETE_ARRAY: ctypes.cast(libc.free, ctypes.c_void_p).value}
        code, layout, tramps, traps = relocate(RANGES, externals)
        trap_type = ctypes.CFUNCTYPE(None)
        for target in traps:
            fn = trap_type(lambda t=target: self.trap_calls.append(t))
            self._keep.append(fn)
            externals[target] = ctypes.cast(fn, ctypes.c_void_p).value
        for target, at in tramps.items():
            struct.pack_into('<Q', code, at + 8, externals[target])
        self.code, self.layout = bytes(code), layout
        self.routing_type = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)
        self.cb4, self.cb5 = self.routing_type(dsp4_routing), self.routing_type(dsp5_routing)
        self.frames, self.nch = frames, nch

    def address(self, base, source):
        for start, (offset, end) in self.layout.items():
            if start <= source < end:
                return base + offset + source - start
        raise ValueError(f'{source:#x} not mapped')

    def build(self, base, tag0_dsp4=None):
        """Allocate the object graph; return a dict of ctypes buffers and arrays."""
        B = ctypes.create_string_buffer
        put = lambda buf, off, value: struct.pack_into('<Q', buf, off, value)
        addr = ctypes.addressof
        o = {}

        def vtable(*entries):
            table = B(8 * max(len(entries), 6))
            for k, e in enumerate(entries):
                put(table, 8 * k, e)
            self._keep.append(table)
            return table

        ring_vt = vtable(self.address(base, SYMBOLS['ring_step']))
        dram_vt = vtable(self.address(base, SYMBOLS['dram_step']))
        drm_vt = vtable(self.address(base, SYMBOLS['drm_swap']))
        o['dram'] = (ctypes.c_double * 0x400000)()
        o['dram_desc'] = B(0x28)
        put(o['dram_desc'], 0, addr(dram_vt)); put(o['dram_desc'], 0x18, addr(o['dram']))
        for dsp, cb in ((4, self.cb4), (5, self.cb5)):
            core = B(0x280)
            o[f'core{dsp}'] = core
            for name, off in (('tag0', 0x10), ('tag2', 0x18)):
                if name == 'tag0' and dsp == 4 and tag0_dsp4 is not None:
                    desc, array = tag0_dsp4  # an existing 0x28-byte descriptor (callback fixture ring)
                else:
                    desc, array = B(0x28), (ctypes.c_double * 2048)()
                    put(desc, 0x18, addr(array))
                put(desc, 0, addr(ring_vt))
                o[f'{name}_desc{dsp}'], o[f'{name}{dsp}'] = desc, array
                put(core, off, addr(desc))
            put(core, 0x20, addr(o['dram_desc']))
            drm = B(0x28)
            a, b = (ctypes.c_double * 0x600)(), (ctypes.c_double * 0x600)()
            put(drm, 0, addr(drm_vt)); put(drm, 0x18, addr(a)); put(drm, 0x20, addr(b))
            o[f'drm{dsp}'], o[f'drm{dsp}_a'], o[f'drm{dsp}_b'] = drm, a, b
            put(core, 0x28, addr(drm))
            routing = B(8)
            put(routing, 0, addr(vtable(0, 0, 0, 0, ctypes.cast(cb, ctypes.c_void_p).value)))
            o[f'routing{dsp}'] = routing
            put(core, 0x230, addr(routing))
        o['mxm'] = B(0x2428)
        put(o['mxm'], 0, addr(vtable(self.address(base, SYMBOLS['mxm_vprocsync']))))
        struct.pack_into('<i', o['mxm'], 0x2420, 6)
        o['container'] = B(0x20)
        put(o['container'], 0x10, addr(o['core4'])); put(o['container'], 0x18, addr(o['core5']))
        o['efct'] = B(8); put(o['efct'], 0, addr(o['container']))
        o['h'] = B(0x30); put(o['h'], 0x28, addr(o['efct']))
        o['g'] = B(0x120); put(o['g'], 0x78, addr(o['mxm'])); put(o['g'], 0x118, addr(o['h']))
        o['master'] = B(0x18); put(o['master'], 0x10, addr(o['g']))
        o['channels'] = [(ctypes.c_float * self.frames)() for _ in range(self.nch)]
        o['inputs'] = (ctypes.c_void_p * self.nch)(*map(addr, o['channels']))
        return o

    @staticmethod
    def set_records(objects, dsp, writes=(), reads=()):
        """DRAM-IO records as DramioProc reads them: writes {+8 drm index, +0x18 DRAM address}
        (32-byte stride), reads {+0x10 DRAM address, +0x14 drm index} (24-byte stride)."""
        core = objects[f'core{dsp}']
        wbuf = ctypes.create_string_buffer(max(1, 32 * len(writes)))
        for k, (drm_index, dram_address) in enumerate(writes):
            struct.pack_into('<I', wbuf, 32 * k + 8, drm_index)
            struct.pack_into('<I', wbuf, 32 * k + 0x18, dram_address)
        rbuf = ctypes.create_string_buffer(max(1, 24 * len(reads)))
        for k, (dram_address, drm_index) in enumerate(reads):
            struct.pack_into('<II', rbuf, 24 * k + 0x10, dram_address, drm_index)
        objects[f'records{dsp}'] = (wbuf, rbuf)
        for off, buf, n, size in ((0x238, wbuf, len(writes), 32), (0x250, rbuf, len(reads), 24)):
            struct.pack_into('<QQ', core, off, ctypes.addressof(buf), ctypes.addressof(buf) + n * size)

    def run(self, setup, frames):
        """Map the code, build objects, call `setup(objects, base)`, then run frames.
        Yields (frame, objects) after each native SendSyncDirectDSP45 call."""
        with executable_mapping(self.code) as base:
            objects = setup(base)
            send = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int)(
                self.address(base, SYMBOLS['send_sync']))
            for frame in range(frames):
                send(ctypes.addressof(objects['master']), ctypes.addressof(objects['inputs']), self.nch, frame)
                yield frame, objects


def drm_current(objects, dsp):
    """The drm buffer that GetMemoryAdrs(enum 2) returns now: the pointer at +0x18."""
    pointer = struct.unpack_from('<Q', objects[f'drm{dsp}'], 0x18)[0]
    return 'a' if pointer == ctypes.addressof(objects[f'drm{dsp}_a']) else 'b'


def origin(desc):
    return struct.unpack_from('<I', desc, 0x20)[0]


def mxm_banks(objects):
    return struct.unpack_from('<ii', objects['mxm'], 0x18)
