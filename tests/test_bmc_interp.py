"""Item 2: the shape-gated interpreter (interp.py).

Native evidence per shape (the runs `interp.native_runs()` names):
  fdrv-native-tick       tests/test_tick.py runs the whole FDRV byte program through
                         interp.run inside the tick model against the native tick with the
                         native SIM_MFX_FDRV callback (both drive literals), 4,096 frames;
  line/fetdrive-tail-kernel, line-allpass-a/b-kernel
                         below: Roland's floating-point instructions of those windows
                         (native_kernel.py) on random inexact inputs, against interp;
  osc-native-check       below: the repo's own native OSC check with interp substituted
                         for bmc_emulator.execute_fragment.
"""
import math
import os
from pathlib import Path
import platform
import random
import struct
import sys
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE = (CORPUS / 'zen_arm64').exists() and hasattr(math, 'fma')
NATIVE = HAVE and platform.system() == 'Darwin' and platform.machine() == 'arm64'
if HAVE:
    import bmc_interp as interp
    from bmc_dsp import assemble, packets


def f32(v):
    return struct.unpack('<f', struct.pack('<f', v))[0]


def tail_program():
    from bmc_subset import assemble_fragment
    return assemble_fragment(dict(kind='dry_wet_tail', wet_addresses=[0x29, 0x2a], coefficient_slots=[0, 1, 2, 3]))


def allpass_program():
    from bmc_subset import assemble_fragment
    return assemble_fragment(dict(kind='allpass4', sources=[1, 3, 5, 7, 9, 11, 13], targets=[2, 4, 6, 8, 10, 12]))


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class Table(unittest.TestCase):
    def test_92_shapes_and_classes(self):
        self.assertEqual(len(interp.SHAPE_TABLE), 92)
        self.assertEqual(interp.evidence_counts(), {'exact': 87, 'assumed': 3, 'context': 2})

    def test_every_variant_of_an_exact_shape_ran_natively(self):
        ran = {}
        for programs in interp.native_runs().values():
            for program in programs:
                for _, words in packets(program):
                    ran.setdefault(interp.control_shape(words), set()).add(interp.fixed_words(words))
        for shape, entry in interp.SHAPE_TABLE.items():
            if entry['class'] == 'exact' and not entry['evidence'][0].startswith('transfer rule'):
                self.assertEqual(entry['variants'] - ran[shape], set(), shape)


@unittest.skipUnless(NATIVE, 'macOS ARM64 required for native execution')
class NativeKernels(unittest.TestCase):
    """Roland's own instructions, random inexact inputs, bit for bit."""
    N = 2000

    def setUp(self):
        self.rng = random.Random(4242)

    def legacy(self, program, data, coefficients, io=None):
        """The repo emulator (tools/bmc_emulator.py), now in the native order."""
        from bmc_emulator import execute_fragment
        return execute_fragment(program, data, coefficients, io)

    def unfused(self, program, data, coefficients, io=None):
        """The repo emulator with its FMAs split into a product and an add: for the dry/wet
        tail this is exactly its former order `L*dry + W*wet`. It must differ from native
        on these inputs, or the comparison could not tell the orders apart."""
        import bmc_emulator
        with mock.patch.object(bmc_emulator, '_fma', lambda a, b, c: a * b + c):
            return bmc_emulator.execute_fragment(program, data, coefficients, io)

    def check_tail(self, start, end):
        import bmc_native_kernel as native_kernel
        kernel = native_kernel.Kernel(start, end)
        self.assertEqual([r for _, r in kernel.loads], ['d0', 's1', 'd2', 's3', 'd4', 'd5', 's2', 's3'])
        cases = [[self.rng.uniform(-1, 1) if k not in (1, 3, 6, 7) else f32(self.rng.uniform(-1, 1))
                  for k in range(8)] for _ in range(self.N)]
        native = kernel(cases)
        program, legacy_differs = tail_program(), 0
        for (L, dry, WL, wet, R, WR, post, master), expect in zip(cases, native):
            args = ({0x29: WL, 0x2a: WR}, {0: dry, 1: wet, 2: post, 3: master}, {0x2016: L, 0x2017: R})
            mine = interp.execute_fragment(tail_program(), *args)
            self.assertEqual([mine['ports'][0].hex(), mine['ports'][4].hex()], [v.hex() for v in expect])
            old = self.legacy(program, *args)
            self.assertEqual([old['ports'][0].hex(), old['ports'][4].hex()], [v.hex() for v in expect])
            alt = self.unfused(program, *args)
            legacy_differs += [alt['ports'][0], alt['ports'][4]] != expect
        return legacy_differs

    def test_line_tail(self):
        self.assertGreater(self.check_tail(0x2dfccc, 0x2dfd64), 0)

    def test_fetdrive_tail(self):
        self.assertGreater(self.check_tail(0x2f80fc, 0x2f8194), 0)

    def check_allpass(self, start, end):
        import bmc_native_kernel as native_kernel
        kernel = native_kernel.Kernel(start, end)
        self.assertEqual((len(kernel.loads), len(kernel.stores)), (7, 6))
        cases = [[self.rng.uniform(-1, 1) for _ in range(7)] for _ in range(self.N)]
        native = kernel(cases)
        program, legacy_differs = allpass_program(), 0
        for (a, x, b, k, c, d, e), expect in zip(cases, native):
            data = {1: x, 3: a, 5: b, 7: k, 9: c, 11: d, 13: e}
            mine = interp.execute_fragment(program, data, {})['data']
            self.assertEqual([mine[t].hex() for t in (2, 4, 6, 8, 10, 12)], [v.hex() for v in expect])
            old = self.legacy(program, data, {})['data']
            self.assertEqual([old[t].hex() for t in (2, 4, 6, 8, 10, 12)], [v.hex() for v in expect])
            alt = self.unfused(program, data, {})['data']
            legacy_differs += [alt[t] for t in (2, 4, 6, 8, 10, 12)] != expect
        return legacy_differs

    def test_line_allpass_a(self):
        self.assertGreater(self.check_allpass(0x2dfad8, 0x2dfbcc), 0)

    def test_line_allpass_b(self):
        self.assertGreater(self.check_allpass(0x2dfbd8, 0x2dfccc), 0)

    def test_repo_osc_native_check_with_interp(self):
        import bmc_emulator
        import osc_bias_wrap_study as osc
        rng = random.Random(500)
        cases = [(rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(-1, 1)) for _ in range(128)]
        cases += osc.boundary_cases()
        spec = osc.report()['spec']
        with mock.patch.object(bmc_emulator, 'execute_fragment', interp.execute_fragment):
            self.assertEqual(osc.native_check(iter(cases), spec), len(cases) * 3 * 4)
        # The substitution is live: a broken interpreter fails the same check.
        broken = lambda *a, **k: dict(interp.execute_fragment(*a, **k), trace=[dict(after=[0.] * 8)] * 6)
        with mock.patch.object(bmc_emulator, 'execute_fragment', broken), self.assertRaises(ValueError):
            osc.native_check(iter(cases[:1]), spec)


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class LegacyEquivalence(unittest.TestCase):
    """interp computes what bmc_emulator computes (the corrected forms included since the repo
    emulator took the native order; the native comparison is NativeKernels)."""
    CORRECTED = {0x080b, 0x490b, 0x0e0b}
    # interp reads r7 where these words say r7 (Y = 0xf; 49c6's X); the legacy emulator still
    # reads r3 (indistinguishable in Roland's profiles, which load r3 and r7 from one address)
    R7_FIXED = {0x5d4f, 0x5d8f, 0x454f, 0x49c6}

    def random_inputs(self, program, rng):
        data, coefficients, io = {}, {}, {}
        for _, words in packets(program):
            count = interp.command_count(words[0])
            for word in words[1:1 + count]:
                if interp.is_transfer(word) and word >> 12 < 8:
                    a = words[1 + count + (word & 15) // 2]
                    if a >> 12 == 0:
                        data.setdefault(a, rng.uniform(-1, 1))
                    elif a >> 12 == 2:
                        io.setdefault(a, rng.uniform(-1, 1))
                    else:
                        coefficients.setdefault(a & 0xfff, f32(rng.uniform(-1, 1)))
        return data, coefficients, io

    def test_every_profile_example_bit_identical(self):
        from bmc_emulator import execute_fragment
        from bmc_subset import disassemble_fragment
        rng, compared = random.Random(7), 0
        for kind, program in interp.profile_programs():
            words = {w for _, row in packets(program) for w in row[1:1 + interp.command_count(row[0])]}
            if kind == 'line_input_mix_store' or words & self.CORRECTED:
                continue
            for _ in range(50):
                data, coefficients, io = self.random_inputs(program, rng)
                spec = disassemble_fragment(program)
                if kind == 'cubic_quad':
                    data = {k: v for k, v in data.items()}
                io_keys = spec.get('input_addresses', (0x2016, 0x2017))
                io = {k: io.get(k, 0.5) for k in io_keys} if io else None
                old = execute_fragment(program, data, coefficients, io)
                new = interp.execute_fragment(program, data, coefficients, io)
                self.assertEqual([None if v is None else v.hex() for v in old['ports']],
                                 [None if v is None else v.hex() for v in new['ports']], kind)
                self.assertEqual({k: v.hex() for k, v in old['data'].items()},
                                 {k: float(v).hex() for k, v in new['data'].items()}, kind)
                compared += 1
        self.assertGreater(compared, 800)

    def test_corrected_forms_agree_on_the_repo_dyadic_vectors(self):
        sys.path.insert(0, str(HERE / 'tests'))
        import test_bmc_emulator as repo
        from bmc_emulator import execute_fragment
        for args in (repo.tail_inputs(), repo.allpass_inputs()):
            self.assertEqual(execute_fragment(*args)['ports'], interp.execute_fragment(*args)['ports'])

    def test_random_orders_match_the_legacy_word_semantics(self):
        """Random sequences of exact shapes (no corrected words), run by interp and by the repo
        emulator's packet loop with its profile gate bypassed: the per-word meaning carries
        over to new orders unchanged. This compares two implementations, not native code."""
        import bmc_emulator
        rng = random.Random(11)
        pool = []
        for kind, program in interp.profile_programs():
            for _, words in packets(program):
                shape = interp.control_shape(words)
                entry = interp.SHAPE_TABLE[shape]
                # The repo emulator takes the drive/post-scale key from its profile spec, not the packet.
                if entry['class'] == 'exact' and not set(shape[1:]) & (self.CORRECTED | self.R7_FIXED | set(interp.KEYED3)):
                    pool.append(words)
        loads = [w for w in pool if all(interp.is_transfer(c) and c >> 12 < 8 for c in interp.control_shape(w)[1:])]
        runs = 0
        for trial in range(3000):
            program_rows = [rng.choice(loads) for _ in range(5)] + [rng.choice(pool) for _ in range(6)]
            program = assemble(program_rows)
            data, coefficients, io = self.random_inputs(program, rng)
            fake = dict(kind='dry_wet_tail', input_addresses=sorted(io) or [0x2016, 0x2017],
                        post_scale_literal='628624', drive_literal='0656d2', coefficient_slots=[0])
            with mock.patch.object(bmc_emulator, 'disassemble_fragment', lambda p: fake):
                try:
                    old = bmc_emulator.execute_fragment(program, data, coefficients, io or None)
                except ValueError:
                    with self.assertRaises(ValueError):
                        interp.execute_fragment(program, data, coefficients, io)
                    continue
            new = interp.execute_fragment(program, data, coefficients, io)
            self.assertEqual([None if v is None else float(v).hex() for v in old['ports']],
                             [None if v is None else float(v).hex() for v in new['ports']], trial)
            runs += 1
        self.assertGreater(runs, 500)


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class Refusals(unittest.TestCase):
    def mem(self):
        return interp.DictMemory({1: .5, 2: .25}, {0: .5}, {0x2016: .1, 0x2017: .2})

    def test_unknown_control_word(self):
        with self.assertRaises(interp.UnknownShape):
            interp.run(assemble([[0x1503, 0x0407, 0x4503]]), self.mem())

    def test_unknown_header(self):
        with self.assertRaises(interp.UnknownShape):
            interp.run(assemble([[0x1505, 0x0fe0, 0x1fe2, 1, 2]]), self.mem())

    def test_known_shape_with_other_extension_operand(self):
        ok = assemble([[0x1e05, 0x0fe0, 0x1fe2, 1, 2], [0x3e07, 0x4fe0, 0x5fe2, 0x6fe4, 1, 2, 1],
                       [0x1005, 0x1c4b, 0x5d4f, 0x1002, 0x5006]])
        interp.run(ok, self.mem(), ports=[0.] * 8)
        with self.assertRaises(interp.UnknownShape):
            interp.run(ok[:-2] + b'\x50\x07', self.mem(), ports=[0.] * 8)

    def test_assumed_needs_opt_in_and_context_never_runs(self):
        program = assemble([[0x1804, 0x0403, 0xffe0, 1]])
        with self.assertRaises(interp.UnknownShape):
            interp.run(program, self.mem(), ports=[1.] * 8)
        interp.run(program, self.mem(), ports=[1.] * 8, allow_assumed=True)
        with self.assertRaises(interp.UnknownShape):
            interp.run(assemble([[0x0806, 0x4822, 0x1940, 0, 0, 0]]), self.mem(), ports=[1.] * 8,
                       allow_assumed=True)

    def test_compact_and_uninitialized(self):
        with self.assertRaises(interp.UnknownShape):
            interp.run(bytes.fromhex('001f'), self.mem())
        with self.assertRaises(ValueError):
            interp.run(assemble([[0x1503, 0x0403, 0x4503]]), self.mem())

    def test_unsupported_memory_tags(self):
        with self.assertRaises(ValueError):
            interp.run(assemble([[0x1e05, 0x0fe0, 0x1fe2, 0x4001, 2]]), self.mem())


if __name__ == '__main__':
    unittest.main()
