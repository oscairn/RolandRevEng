"""The bmc0 CORE1 DSP loader diagnostic, executed in Unicorn on the real images.

The stock CORE1 image (and the bmc1 twin for READ) runs at its real addresses: the
stock SysEx wrapper 0x6102d604 and dispatcher, the patched trampoline, our code, the
stock ReadDspProg / StackWriteDspProg and the stock packetizer and enqueue. Modelled:
the DSP program apertures as plain RAM filled by the test, the scheduler signal
(returns at once), and nothing else. Every other peripheral, the literal ports and the
flash controllers are unmapped, so any access to them stops the run with an error.
"""
import hashlib
from pathlib import Path
import shutil
import struct
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tests'))
import fantom_core1_dsp_probe as probe
import test_fantom_core1_rom_reader as rom_reader_tests

STOCK = ROOT / 'local/fantom-07-core1-marker-v108/restore/FNTM0_UPA.BIN'
APERTURE = {0: 0x41480000, 1: 0x41580000, 2: 0x41680000, 4: 0x41880000, 5: 0x41980000, 6: 0x41260000}
SPAN = 0x10000
# docs/readback-targets.md targets 1-3 and 5 (stored order, from the image's boot lists).
DSP0_FIRST_32 = '75ff020a01001f00020b01000100fd00f02f030c020b8ea5020c0240020c800c'
SHA = dict(dsp0_32='eedfa425088a6d6c582ef49c019ccec8f77e73762e7c7bb01ac1e350ce66ed97',
           dsp2_32='2c354fe61741742a41e861eba44bc0aa46303314fe42920614e10f816c2aa3d3',
           mdsp_32='81733758ccd94c2ae2c786ef5355e7e56ec7af46e8ad5b95ee89096f4edbc6e2',
           dsp0_all='9ea0a83380af78bdc3ea0833c757f2e2acabd850623c6d858e0761ea35f1d4a6')
BOOT = {0: (0x610849d0, 0x13e4), 2: (0x61085ee4, 0xce4), 6: (0x61086bfc, 0xc954)}
WRAPPER, SCRATCH, QUEUE, WORDS, SP, RET, MSG = (0x6102d604, 0x2009f330, 0x2008203c, 0x20095f0c,
                                                 0x200a1000, 0x10000000, 0x10010000)
FILL = 0xee


def have_tools():
    return STOCK.exists() and shutil.which('arm-none-eabi-as')


class Machine:
    """One CORE1 image in Unicorn; `run` sends one SysEx message through the stock wrapper."""

    def __init__(self, image, eram_offset, apertures, *, code_at=None, code=b'', entry=WRAPPER):
        self.image, self.split, self.entry = image, eram_offset, entry
        self.apertures = {dsp: bytearray(data) for dsp, data in apertures.items()}
        self.code_at, self.code = code_at, code
        self.sram = {}

    def run(self, message, *, hooks=None, budget=3_000_000):
        import unicorn as uc
        from unicorn import arm_const as a
        u = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_THUMB | uc.UC_MODE_MCLASS)
        u.ctl_set_cpu_model(a.UC_CPU_ARM_CORTEX_M7)
        for base, data in ((0x01100000, self.image[:self.split]), (0x61000000, self.image[self.split:])):
            u.mem_map(base, (len(data) + 4095) & ~4095, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
            u.mem_write(base, data)
        u.mem_protect(0x6102d000, 4096, uc.UC_PROT_ALL)
        if self.code_at is not None:
            u.mem_map(self.code_at & ~0xfff, 0x2000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
            u.mem_write(self.code_at, self.code)
            u.mem_write(self.code_at + 0x1000, bytes.fromhex('7047'))   # bx lr: packetizer stand-in
        u.mem_map(0x20080000, 0x30000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        for address, value in self.sram.items():
            u.mem_write(address, bytes([value]))
        u.mem_map(0x40001000, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        u.mem_write(0x40001000, struct.pack('<I', 0x80000000))
        u.mem_map(0xe000e000, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        u.mem_write(0xe000ed00, struct.pack('<I', 0x410fc241))
        for dsp, data in self.apertures.items():
            u.mem_map(APERTURE[dsp], SPAN, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
            u.mem_write(APERTURE[dsp], bytes(data))
        u.mem_map(RET, 4096, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        u.mem_map(MSG, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        u.mem_write(MSG, message)
        u.mem_write(QUEUE, struct.pack('<6I', 0, 0, 512, 512, 0, 0))
        regs = [getattr(a, f'UC_ARM_REG_R{i}') for i in range(4, 12)]
        for i, reg in enumerate(regs):
            u.reg_write(reg, 0x12340000 + i)
        u.reg_write(a.UC_ARM_REG_SP, SP)
        u.reg_write(a.UC_ARM_REG_LR, RET | 1)
        if self.entry == WRAPPER:
            u.reg_write(a.UC_ARM_REG_R0, MSG)
            u.reg_write(a.UC_ARM_REG_R1, len(message))
        else:   # straight into our code, as the dispatcher would leave the scratch object
            body = message[5:]
            u.mem_write(SCRATCH, struct.pack('<I', len(body)) + body)
            u.reg_write(a.UC_ARM_REG_R0, SCRATCH)
        u.reg_write(a.UC_ARM_REG_PRIMASK, 0)
        before = bytes(u.mem_read(0x20080000, 0x30000)), bytes(u.mem_read(0x6102d000, 4096))
        state = dict(done=False, packets=[], reads=[], signals=0)
        packetizer = 0x0111f0be if self.code_at is None else self.code_at + 0x1000

        def stop(cpu, pc, size, _):
            state['done'] = True
            cpu.emu_stop()

        def signal(cpu, pc, size, _):
            state['signals'] += 1
            cpu.reg_write(a.UC_ARM_REG_PC, cpu.reg_read(a.UC_ARM_REG_LR))

        def packet(cpu, pc, size, _):
            pointer, count = cpu.reg_read(a.UC_ARM_REG_R0), cpu.reg_read(a.UC_ARM_REG_R1)
            assert cpu.reg_read(a.UC_ARM_REG_SP) % 8 == 0, 'packetizer called with a misaligned stack'
            state['packets'].append(bytes(cpu.mem_read(pointer, count)))

        def read(cpu, access, address, size, value, _):
            state['reads'].append((address, size))

        u.hook_add(uc.UC_HOOK_CODE, stop, begin=RET, end=RET)
        u.hook_add(uc.UC_HOOK_CODE, signal, begin=0x011020c0, end=0x011020c0)
        u.hook_add(uc.UC_HOOK_CODE, packet, begin=packetizer, end=packetizer)
        for dsp in self.apertures:
            u.hook_add(uc.UC_HOOK_MEM_READ, read, begin=APERTURE[dsp], end=APERTURE[dsp] + SPAN - 1)
        for address, action in (hooks or {}).items():
            address &= ~1
            u.hook_add(uc.UC_HOOK_CODE, lambda cpu, pc, size, _, f=action: f(cpu), begin=address, end=address)
        u.emu_start(self.entry | 1, RET + 2, count=budget)
        if not state['done']:
            raise AssertionError('Instruction budget exhausted')
        if u.reg_read(a.UC_ARM_REG_SP) != SP or [u.reg_read(r) for r in regs] != [0x12340000 + i for i in range(8)]:
            raise AssertionError('Callee-saved registers or stack not restored')
        if u.reg_read(a.UC_ARM_REG_PRIMASK) != 0:
            raise AssertionError('PRIMASK not restored')
        after = bytes(u.mem_read(0x20080000, 0x30000)), bytes(u.mem_read(0x6102d000, 4096))
        allowed = ((SP - 4096, SP), (SCRATCH, SCRATCH + 0x104), (QUEUE, QUEUE + 24), (WORDS, WORDS + 2048))
        changed = [0x20080000 + i for i, (x, y) in enumerate(zip(*[b[0] for b in (before, after)])) if x != y]
        state['sram_outside'] = [hex(x) for x in changed if not any(lo <= x < hi for lo, hi in allowed)]
        state['eram_page_changed'] = before[1] != after[1]
        state['aperture_writes'] = {}
        for dsp in self.apertures:
            new = bytes(u.mem_read(APERTURE[dsp], SPAN))
            state['aperture_writes'][dsp] = [i for i, (x, y) in enumerate(zip(self.apertures[dsp], new)) if x != y]
            self.apertures[dsp][:] = new
        state['replies'] = []
        for reply in state['packets']:
            try:
                state['replies'].append(probe.decode(reply))
            except ValueError:      # not a loader reply (marker, stock read reply)
                pass
        return state


def boot_bytes(image, split, dsp):
    source, length = BOOT[dsp]
    offset = source - 0x61000000 + split
    return image[offset:offset + length]


def aperture_with(program):
    return program + bytes([FILL]) * (SPAN - len(program))


@unittest.skipUnless(have_tools(), 'Pinned stock corpus and GNU Arm tools required')
class Images(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import build_fantom_core1_dsp_loader as loader
        import build_fantom_core1_rom_reader as reader
        from build_fantom_core1_marker import read_upa
        from core1 import Core1
        members = read_upa(STOCK.read_bytes())
        cls.stock = members[1][1][32:]
        cls.split = Core1(ROOT / 'local/b0c1a.bin').eram_offset
        cls.entry, cls.code, cls.symbols = loader.assemble()
        cls.patched = reader.patch_c1a(members[1][1], cls.entry, cls.code, loader.CODE_SIZE)[32:]
        r_entry, r_code, _ = reader.assemble()
        cls.rom_reader = reader.patch_c1a(members[1][1], r_entry, r_code)[32:]
        cls.boot = {dsp: boot_bytes(cls.stock, cls.split, dsp) for dsp in BOOT}

    def machine(self, image=None, **apertures):
        return Machine(self.patched if image is None else image, self.split,
                       {0: aperture_with(self.boot[0]), **{int(k[3:]): v for k, v in apertures.items()}})

    def read(self, m, dsp, address, count):
        replies = []
        for packet in probe.read_plan(dsp, address, count):
            state = m.run(packet)
            self.assertEqual(state['sram_outside'], [])
            self.assertFalse(state['eram_page_changed'])
            self.assertEqual(state['aperture_writes'], {d: [] for d in m.apertures})
            replies += state['replies']
        return probe.read_bytes(replies, address, count)


class Readback(Images):
    def test_dsp0_first_32_bytes_through_stock_read_dsp_prog(self):
        m = self.machine()
        state = m.run(probe.read_request(0, 0, 32))
        self.assertEqual([r['chunk'] for r in state['replies']], [0, 1])
        self.assertTrue(all(r['complete'] for r in state['replies']))
        data = probe.read_bytes(state['replies'], 0, 32)
        self.assertEqual(data.hex(), DSP0_FIRST_32)
        self.assertEqual(hashlib.sha256(data).hexdigest(), SHA['dsp0_32'])
        # The CPU copy path: each requested word read once, as a word, nothing else in the aperture.
        self.assertEqual(sorted(state['reads']), [(APERTURE[0] + 4 * i, 4) for i in range(8)])

    def test_whole_dsp0_program_in_chunks(self):
        data = self.read(self.machine(), 0, 0, 0x13e4)
        self.assertEqual(hashlib.sha256(data).hexdigest(), SHA['dsp0_all'])

    def test_reply_follows_the_buffer(self):
        changed = bytearray(aperture_with(self.boot[0]))
        changed[0x16] ^= 0x40                       # the pool halfword inside the first window
        m = Machine(self.patched, self.split, {0: changed})
        data = self.read(m, 0, 0, 32)
        self.assertNotEqual(hashlib.sha256(data).hexdigest(), SHA['dsp0_32'])
        self.assertEqual([i for i in range(32) if data[i] != bytes.fromhex(DSP0_FIRST_32)[i]], [0x16])
        other = Machine(self.patched, self.split, {0: aperture_with(self.boot[2])})
        self.assertEqual(hashlib.sha256(self.read(other, 0, 0, 32)).hexdigest(), SHA['dsp2_32'])

    def test_dsp_index_selects_the_aperture(self):
        m = self.machine(dsp2=aperture_with(self.boot[2]), dsp6=aperture_with(self.boot[6]))
        self.assertEqual(hashlib.sha256(self.read(m, 2, 0, 32)).hexdigest(), SHA['dsp2_32'])
        self.assertEqual(hashlib.sha256(self.read(m, 6, 0, 32)).hexdigest(), SHA['mdsp_32'])
        self.assertEqual(hashlib.sha256(self.read(m, 0, 0, 32)).hexdigest(), SHA['dsp0_32'])

    def test_bad_parameters_get_status_11_and_touch_nothing(self):
        m = self.machine()
        for dsp, address, count in ((7, 0, 4), (0, 2, 4), (0, 0, 6), (0, 0, 0), (0, 0, 124), (0, 0xfff8, 12)):
            state = m.run(probe.message(probe.READ, dsp, address, count))
            self.assertEqual([(r['status'], r['complete']) for r in state['replies']], [(11, False)])
            self.assertEqual(state['reads'], [])
        for name, packet in self.malformed():
            state = m.run(packet)
            self.assertEqual((name, state['packets'], state['reads']), (name, [], []))

    def malformed(self):
        good = bytearray(probe.read_request(0, 0, 8))
        yield 'checksum', bytes(good[:-2] + bytes([(good[-2] + 1) & 127, 0xf7]))
        yield 'terminator', bytes(good[:-1] + b'\xf6')
        nonzero = bytearray(good); nonzero[12] = 1; nonzero[-2] = (nonzero[-2] - 1) & 127
        yield 'count field', bytes(nonzero)
        high = bytearray(good); high[15] |= 0x80
        yield 'eight-bit byte', bytes(high)

    def test_new_requests_are_inert_on_stock_and_on_the_rom_reader(self):
        for name, image in (('stock', self.stock), ('rom reader', self.rom_reader)):
            m = self.machine(image)
            for packet in (probe.read_request(0, 0, 32), probe.write_request(0, bytes(range(8))),
                           probe.restore_request()):
                state = m.run(packet)
                self.assertEqual((name, state['packets'], state['reads']), (name, [], []))
                self.assertEqual(state['aperture_writes'], {0: []})
                self.assertEqual(state['sram_outside'], [])

    def test_bmc1_twin_reads_the_same_way(self):
        import build_fantom_core1_dsp_loader as loader
        from build_fantom_core1_marker import read_upa
        from core1 import Core1
        image = read_upa(STOCK.read_bytes())[4][1][32:]
        split = Core1(ROOT / 'local/b1c1a.bin').eram_offset
        code_at = 0x10020000
        _, code, _ = loader.assemble(defsyms=(('READ_PROG', 0x0112f395), ('PACKETIZE', code_at + 0x1001)))
        boot = image[0x61083ea0 - 0x61000000 + split:][:0x1c44]
        m = Machine(image, split, {0: aperture_with(boot)}, code_at=code_at, code=code, entry=code_at)
        state = m.run(probe.read_request(0, 0, 32))
        self.assertEqual(probe.read_bytes(state['replies'], 0, 32), boot[:32])
        self.assertEqual(sorted(state['reads']), [(APERTURE[0] + 4 * i, 4) for i in range(8)])
        # bmc1's DSP0 program first differs from bmc0's at byte 952: read across it.
        state = m.run(probe.read_request(0, 0x3a0, 48))
        self.assertEqual(probe.read_bytes(state['replies'], 0x3a0, 48), boot[0x3a0:0x3d0])
        self.assertNotEqual(boot[0x3a0:0x3d0], self.boot[0][0x3a0:0x3d0])


class Loader(Images):
    def program(self):
        import bmc_framing
        import bmc_programs
        body = bmc_programs.sine()[0]
        return body, bmc_framing.stored(bmc_framing.wrap_parent(body))

    def upload(self, m, stored, chunks=None):
        replies = []
        for packet in probe.upload_plan(stored)[:chunks]:
            state = m.run(packet)
            self.assertEqual(state['sram_outside'], [])
            self.assertFalse(state['eram_page_changed'])
            replies += state['replies']
            address = replies[-1]['address']
            self.assertTrue(all(address <= i < address + replies[-1]['count'] for i in state['aperture_writes'][0]))
        return replies

    def test_sine_upload_readback_and_interpretation(self):
        import bmc_framing
        import bmc_programs
        import bmc_tick
        from bmc_dsp import swap_words
        body, stored = self.program()
        m = self.machine()
        replies = self.upload(m, stored)
        order = [0] + list(range(8, len(stored), 60)) + [0]                         # stub, body, head last
        self.assertEqual([(r['status'], r['first_difference']) for r in replies], [(1, 0xffffffff)] * len(order))
        self.assertEqual([r['address'] for r in replies], order)
        self.assertTrue(all(r['sum_sent'] == r['sum_read_back'] for r in replies))
        back = self.read(m, 0, 0, 0x13e4)
        self.assertEqual(back[:len(stored)], stored)
        self.assertEqual(back[len(stored):], self.boot[0][len(stored):])   # the rest stays stock
        logical = swap_words(back[:len(stored)])
        self.assertTrue(logical.startswith(bmc_framing.PARENT_ENTRY) and logical.endswith(bmc_framing.STUB))
        uploaded = logical[len(bmc_framing.PARENT_ENTRY):-len(bmc_framing.STUB)]

        def run(program):
            dsp = bmc_tick.Dsp(4)
            dsp.set_coefficient(1, bmc_tick.f32(8 * 440 / 48000))
            return [float(left).hex() for left, _ in bmc_programs.run(dsp, program, [(0.0, 0.0)] * 3000)]
        before = run(body)
        self.assertEqual(run(uploaded), before)
        broken = bytearray(uploaded); broken[uploaded.index(bytes.fromhex('2c06')) + 11] ^= 1  # literal c's low byte
        self.assertNotEqual(run(bytes(broken)), before)

    def test_chunk_checks_write_nothing(self):
        body, stored = self.program()
        m = self.machine()
        good = probe.write_request(0, stored[:8])
        bad_sum = bytearray(good); bad_sum[23] ^= 1; bad_sum[-2] = (bad_sum[-2] - 1 if bad_sum[23] & 1 else bad_sum[-2] + 1) & 127
        bad_nibble = bytearray(good); bad_nibble[30] |= 0x10; bad_nibble[-2] = (bad_nibble[-2] - 0x10) & 127
        cases = [(bytes(bad_sum), 12), (bytes(bad_nibble), 11),
                 (probe.message(probe.WRITE, 1, 0, 4, probe.nibbles(1) + probe.nibbles(1)), 11),
                 (probe.message(probe.WRITE, 0, 0x13e4, 4, probe.nibbles(1) + probe.nibbles(1)), 11),
                 (probe.message(probe.WRITE, 0, 0, 8, probe.nibbles(1) + probe.nibbles(1)), 11)]
        for packet, status in cases:
            state = m.run(packet)
            self.assertEqual([r['status'] for r in state['replies']], [status])
            self.assertEqual(state['aperture_writes'], {0: []})
        self.assertEqual([r['status'] for r in m.run(good)['replies']], [1])

    def test_write_windows(self):
        blank = bytes([FILL]) * SPAN
        m = self.machine(dsp1=blank, dsp2=blank, dsp4=blank, dsp5=blank)
        data = bytes(range(8))
        for dsp, address, status in ((4, 0x4544, 1), (5, 0x8040, 1), (1, 0x3020, 1), (4, 0xbff8, 1),
                                     (2, 0x4544, 11), (6, 0x4544, 11), (3, 0x4544, 11),
                                     (4, 0x2ffc, 11), (4, 0xbffc, 11), (0, 0x13e0, 11)):
            words = struct.unpack('<2I', data)
            packet = probe.message(probe.WRITE, dsp, address, 8,
                                   probe.nibbles(sum(words)) + b''.join(probe.nibbles(w) for w in words))
            state = m.run(packet)
            self.assertEqual([r['status'] for r in state['replies']], [status], (dsp, hex(address)))
            written = {d: w for d, w in state['aperture_writes'].items() if w}
            self.assertEqual(written, {dsp: list(range(address, address + 8))} if status == 1 else {})

    def test_busy_driver_or_manager_refuses(self):
        _, stored = self.program()
        for cell, value, busy in ((0x200847f0, 2, 2), (0x200847f0, 1, 1), (0x2008480c, 1, 0x100)):
            m = self.machine()
            m.sram = {cell: value}
            for packet in (probe.write_request(0, stored[:8]), probe.restore_request()):
                state = m.run(packet)
                self.assertEqual([(r['status'], r['busy']) for r in state['replies']], [(13, busy)])
                self.assertEqual(state['aperture_writes'], {0: []})

    def test_read_back_catches_a_lost_write(self):
        _, stored = self.program()
        m = self.machine()

        def lose(cpu):
            cpu.mem_write(APERTURE[0] + 12, b'\0')
        state = m.run(probe.write_request(0, stored[:20]), hooks={self.symbols['write_done']: lose})
        self.assertEqual([(r['status'], r['first_difference']) for r in state['replies']], [(14, 12)])

    def test_abort_puts_the_stock_program_back(self):
        _, stored = self.program()
        m = self.machine()
        self.upload(m, stored, chunks=2)
        self.assertNotEqual(bytes(m.apertures[0][:len(stored)]), self.boot[0][:len(stored)])
        state = m.run(probe.restore_request())
        r, = state['replies']
        self.assertEqual((r['status'], r['differing_words'], r['bytes_written'], r['length'], r['source']),
                         (1, 0, 0x13e4, 0x13e4, 0x610849d0))
        self.assertEqual(state['sram_outside'], [])
        self.assertTrue(all(i < 0x13e4 for i in state['aperture_writes'][0]))
        self.assertEqual(hashlib.sha256(bytes(m.apertures[0][:0x13e4])).hexdigest(), SHA['dsp0_all'])
        self.assertEqual(bytes(m.apertures[0][0x13e4:]), bytes([FILL]) * (SPAN - 0x13e4))

    def test_restore_reports_a_mismatch(self):
        m = self.machine()

        def lose(cpu):
            cpu.mem_write(APERTURE[0] + 0x100, b'\0\0\0\0')
        r, = m.run(probe.restore_request(), hooks={self.symbols['restore_written']: lose})['replies']
        self.assertEqual((r['status'], r['differing_words']), (14, 1))


class Protocol(unittest.TestCase):
    def test_requests_refuse_what_the_stub_would_reject(self):
        for args in ((7, 0, 4), (0, 2, 4), (0, 0, 6), (0, 0, 0), (0, 0, 124)):
            with self.assertRaises(ValueError):
                probe.read_request(*args)
        for address, data, dsp in ((2, bytes(4), 0), (0, bytes(6), 0), (0, bytes(64), 0), (0x13e0, bytes(8), 0),
                                   (0, b'', 0), (0x4544, bytes(8), 2), (0x2ffc, bytes(8), 4), (0xbffc, bytes(8), 5)):
            with self.assertRaises(ValueError):
                probe.write_request(address, data, dsp)
        self.assertEqual([len(p) for p in probe.upload_plan(bytes(164))], [47, 151, 151, 103, 47])   # whole SysEx messages; payloads < 256

    def test_upload_order_empty_program_body_head_last(self):
        try:
            import bmc_framing
            import bmc_programs
        except FileNotFoundError:
            self.skipTest('Pinned local corpus required')
        from bmc_dsp import swap_words
        stored = bmc_framing.stored(bmc_framing.wrap_parent(bmc_programs.sine()[0]))
        memory = bytearray(b'\xee' * 0x13e4)
        plan = probe.upload_plan(stored)
        for step, packet in enumerate(plan):
            body = packet[5:-2]
            address = sum(b << (7 * (3 - i)) for i, b in enumerate(body[10:14]))
            count = (body[14] << 7) | body[15]
            nib = body[16 + 8:16 + 8 + 2 * count]
            words = [int(''.join('%x' % n for n in nib[i:i + 8]), 16) for i in range(0, len(nib), 8)]
            memory[address:address + count] = struct.pack(f'<{len(words)}I', *words)
            head = swap_words(bytes(memory[:8]))
            if step < len(plan) - 1:     # while anything else is being written the DSP sees the stub
                self.assertEqual(head, bmc_framing.STUB + bytes(2), step)
        self.assertEqual(bytes(memory[:len(stored)]), stored)
        self.assertEqual(len(probe.upload_plan(stored[:8])), 1)
        self.assertEqual(len(probe.read_plan(0, 0, 0x13e4)), 43)
        packet = probe.write_request(0, bytes(range(8)))
        self.assertEqual((len(packet), packet[-1], sum(packet[5:-1]) & 127), (5 + 26 + 16, 0xf7, 0))
        self.assertTrue(all(b < 128 for b in packet[1:-1]))


class StockMmioService(Images):
    """Unmodified CORE1, no flash: its own SysEx MMIO service (dispatcher 0x6102d4ac) reads
    and writes 0x41100000 + offset, and DSP0's program window is offset 0x380000. Shown here
    in emulation only; whether the instrument forwards command 0x12 is not shown anywhere."""

    def stock_message(self, command, offset, tail):
        body = probe.groups(offset, 4) + tail
        return bytes.fromhex('f041104e') + bytes([command]) + body + bytes([-sum(body) & 127, 0xf7])

    def test_stock_read_of_dsp0_program_window(self):
        m = self.machine(self.stock)
        packet = probe.stock_read_request(0, 0, 32)
        self.assertEqual(packet, self.stock_message(0x11, 0x380000, probe.groups(32, 4)))
        state = m.run(packet)
        reply, = state['packets']
        address, data = probe.stock_read_bytes(reply)
        self.assertEqual((len(reply), address), (75, 0x41480000))
        self.assertEqual(hashlib.sha256(data).hexdigest(), SHA['dsp0_32'])
        self.assertEqual(sorted(state['reads']), [(APERTURE[0] + 4 * i, 4) for i in range(8)])
        for args in ((0, 0, 36), (0, 2, 8), (7, 0, 8), (0, 0, 0)):
            with self.assertRaises(ValueError):
                probe.stock_read_request(*args)

    def test_stock_write_reaches_dsp0_program_window(self):
        m = self.machine(self.stock)
        words = (0x11223344, 0x55667788)
        state = m.run(self.stock_message(0x12, 0x380010, b''.join(probe.nibbles(w) for w in words)))
        self.assertEqual(state['packets'], [])
        self.assertEqual(state['aperture_writes'][0], list(range(0x10, 0x18)))
        self.assertEqual(bytes(m.apertures[0][0x10:0x18]), struct.pack('<2I', *words))


DPC = 16                       # test-only aperture key: 0x41110000..0x4111ffff (DPCM, DPC0..2 views)
APERTURE[DPC] = 0x41110000
DPC0_RAW = 0x41116000 - APERTURE[DPC]


class SingleStepProbe(Images):
    """The probe build (PROBE=1; the flash kit is built without it): PEEK/POKE on a DSP's bank-5
    RAW view, and a whole single-step measurement whose DSP side is our interpreter."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        import build_fantom_core1_dsp_loader as loader
        import build_fantom_core1_rom_reader as reader
        from build_fantom_core1_marker import read_upa
        entry, code, cls.probe_symbols = loader.assemble(defsyms=(('PROBE', 1),))
        cls.probe_image = reader.patch_c1a(read_upa(STOCK.read_bytes())[1][1], entry, code, loader.CODE_SIZE)[32:]

    def probe_machine(self, image=None):
        return Machine(self.probe_image if image is None else image, self.split,
                       {0: aperture_with(self.boot[0]), DPC: bytes([FILL]) * SPAN})

    def test_peek_and_poke_bank5_views(self):
        m = self.probe_machine()
        words = [probe.raw_word(v) for v in (0.5, -0.25, 3.0, 1 / 3, -511.5, 0.0)]
        for dsp, view in ((0, DPC0_RAW), (6, 0x2000), (1, 0xa000)):
            state = m.run(probe.poke_request(dsp, 0x400, words))
            r, = state['replies']
            self.assertEqual((r['op'], r['status'], r['first_difference'], r['sum_read_back']),
                             ('K', 1, 0xffffffff, sum(words) & 0xffffffff))
            self.assertEqual(state['aperture_writes'][DPC], list(range(view + 0x400, view + 0x418)))
            self.assertEqual(state['sram_outside'], [])
            r, = m.run(probe.peek_request(dsp, 0x400, 24))['replies']
            self.assertEqual((r['op'], r['complete'], r['words'][:6]), ('P', True, words))
        self.assertEqual(probe.raw_value(words[3]), literal_third())

    def test_probe_refusals(self):
        m = self.probe_machine()
        for dsp, address, count in ((7, 0, 4), (0, 2, 4), (0, 0, 28), (0, 0xffc, 8), (0, 0, 0)):
            state = m.run(probe.message(probe.PEEK, dsp, address, count))
            self.assertEqual([r['status'] for r in state['replies']], [11])
            self.assertEqual(state['reads'], [])
        bad = bytearray(probe.poke_request(0, 0, [1, 2]))
        bad[23] ^= 1
        bad[-2] = (bad[-2] - 1 if bad[23] & 1 else bad[-2] + 1) & 127
        state = m.run(bytes(bad))
        self.assertEqual([r['status'] for r in state['replies']], [12])
        self.assertEqual(state['aperture_writes'][DPC], [])
        # the kit's build (no PROBE) answers PEEK/POKE with status 11 and touches nothing
        kit = self.probe_machine(self.patched)
        for packet in (probe.peek_request(0, 0, 8), probe.poke_request(0, 0, [1])):
            state = kit.run(packet)
            self.assertEqual([r['status'] for r in state['replies']], [11])
            self.assertEqual((state['reads'], state['aperture_writes']), ([], {0: [], DPC: []}))

    def test_single_step_measurement_end_to_end(self):
        import bmc_framing
        import bmc_isa
        from bmc_dsp import swap_words
        m = self.probe_machine()
        instruction = [0x0902, 0x3c01]                      # unit A: r3 = r0 + r1 (EXACT)
        registers = [0.5, 0.25, 0.125, -0.375, 0.0625, -0.75, 0.875, -0.0625]
        plan = probe.step_plan(instruction, registers)
        replies = []
        for packet in plan[:-2]:
            replies += m.run(packet)['replies']
        self.assertTrue(all(r['complete'] for r in replies))
        logical = swap_words(bytes(m.apertures[0][:len(bmc_framing.stored(bmc_framing.wrap_parent(
            probe.step_program(instruction))))]))
        body = logical[len(bmc_framing.PARENT_ENTRY):].split(bmc_framing.STUB)[0]
        self.assertEqual(body, probe.step_program(instruction))
        view = m.apertures[DPC]

        class Bank5:                                      # the DSP side: our interpreter on bank 5
            def load(self, address):
                assert address >> 12 == 0xa
                i = DPC0_RAW + 4 * (address & 0xfff)
                return probe.raw_value(int.from_bytes(view[i:i + 4], 'little'))

            def store(self, address, value):
                i = DPC0_RAW + 4 * (address & 0xfff)
                view[i:i + 4] = probe.raw_word(float(value)).to_bytes(4, 'little')
        before = probe.step_result([dict(op='P', complete=True, address=a, words=w) for a, w in (
            (4 * probe.STEP_RESULTS, [probe.SENTINEL] * 6), (4 * probe.STEP_RESULTS + 24, [probe.SENTINEL] * 2))])
        self.assertEqual(before, [None] * 8)
        info = {}
        bmc_isa.run(body, Bank5(), mode='chip', external=True, result=info)
        self.assertEqual(info['non_exact'], ['X.nop (CONSISTENT)'])     # the spacer 0001
        with self.assertRaises(bmc_isa.Refused):
            bmc_isa.run(body, Bank5(), mode='chip')                     # not without the flag
        for packet in plan[-2:]:
            replies += m.run(packet)['replies']
        got = probe.step_result(replies)
        want = list(registers)
        want[3] = registers[0] + registers[1]
        self.assertEqual(got, want)


def literal_third():
    from bmc_dsp import encode_literal, literal
    return literal(encode_literal(1 / 3, 4))


class ReaderRequestsUnchanged(rom_reader_tests.ExecutionTests):
    """The ROM reader's own execution tests (marker, snapshots, self-test, ROM windows,
    every DMA error path) run on the loader build: its five requests behave as before."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        import build_fantom_core1_dsp_loader as loader
        import build_fantom_core1_rom_reader as reader
        from build_fantom_core1_marker import read_upa
        from core1 import Core1
        cls.stock = read_upa(STOCK.read_bytes())[1][1]
        cls.entry, cls.code, cls.symbols = loader.assemble()
        cls.patched = reader.patch_c1a(cls.stock, cls.entry, cls.code, loader.CODE_SIZE)
        cls.tmp = tempfile.TemporaryDirectory()
        image = Path(cls.tmp.name) / 'loader.bin'
        image.write_bytes(cls.patched)
        cls.core = Core1(image)

    def test_patch_crc_and_protected_initializer(self):
        import build_fantom_core1_dsp_loader as loader
        import build_fantom_core1_rom_reader as reader
        from build_fantom_core1_marker import check_flat_c1a
        from core1 import Core1
        crc, _ = check_flat_c1a(self.patched)
        allowed = ((reader.OFFSET, reader.OFFSET + reader.END - reader.ENTRY),
                   (reader.CODE_OFFSET, reader.CODE_OFFSET + loader.CODE_SIZE), (crc, crc + 4))
        self.assertTrue(all(a == b or any(lo <= i < hi for lo, hi in allowed)
                            for i, (a, b) in enumerate(zip(self.stock, self.patched))))
        self.assertEqual(self.stock[0x3cf28:0x3cf60], self.patched[0x3cf28:0x3cf60])
        loader.check_placement(Core1(ROOT / 'local/b0c1a.bin'))
        with self.assertRaises(ValueError):
            reader.patch_c1a(self.stock, self.entry, bytes(loader.CODE_SIZE + 1), loader.CODE_SIZE)


if __name__ == '__main__':
    unittest.main()
