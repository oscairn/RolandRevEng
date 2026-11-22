"""The field-level decoder (tools/bmc_isa.py): each claim against our native-run pairs.

Facts under test came from an external study (docs/bmc-isa-decoder.md says which and how
each is checked here). Every test below can fail: the native comparisons are bit-exact, and
each has a wrong alternative that is shown to differ.
"""
import math
import os
from pathlib import Path
import platform
import random
import sys
import unittest
from fractions import Fraction
from unittest import mock

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
sys.path.insert(0, str(HERE / 'tests'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE = (CORPUS / 'zen_arm64').exists() and hasattr(math, 'fma')
NATIVE = HAVE and platform.system() == 'Darwin' and platform.machine() == 'arm64'
import bmc_isa as isa  # noqa: E402
from bmc_dsp import assemble, command_count, literal, packets  # noqa: E402


class Memory:
    def __init__(self, cells=None):
        self.cells = dict(cells or {})

    def load(self, address):
        return self.cells.get(address, 0.0)

    def store(self, address, value):
        self.cells[address] = value


def native_words():
    """(packet words, op) for every A/B/M word of the packets interp.native_runs() names."""
    import bmc_interp as interp
    for programs in interp.native_runs().values():
        for program in programs:
            for _, words in packets(program):
                for op in isa.decode(words)['ops']:
                    yield words, op


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class NativePairs(unittest.TestCase):
    def test_native_sets_are_recomputed(self):
        import bmc_interp as interp
        variants, classes = set(), set()
        for programs in interp.native_runs().values():
            for program in programs:
                for _, words in packets(program):
                    dec = isa.decode(words)
                    classes.add(dec['cls'])
                    self.assertEqual(dec['core'], command_count(words[0]))   # template = our header count
                    variants |= {op.variant for op in dec['ops']}
        self.assertEqual(variants, set(isa.NATIVE_VARIANTS))
        self.assertEqual(classes, set(isa.NATIVE_CLASSES))

    def compare(self, semantics, trials=200):
        """Count words whose decoded sim-mode result differs from interp's native-checked one."""
        import bmc_interp as interp
        rng, bad = random.Random(5), set()
        for words, op in native_words():
            if op.letter not in 'ABM' or op.variant in ('F.save', 'F.restore') or op.word in interp.KEYED3:
                continue
            n = command_count(words[0])
            pool = words[1 + n:]
            data = b''.join(w.to_bytes(2, 'big') for w in pool) + bytes(4)
            for _ in range(trials):
                r = [rng.uniform(-1, 1) for _ in range(8)]
                want = interp.arithmetic(op.word, words[0], pool, lambda k: r[k],
                                         lambda i, key=False, raw=False: literal(data[i:i + 3]))
                (d, v, _), = semantics(op, lambda k: r[k], lambda b, w, key=False: literal(data[b:b + w]),
                                       isa.Sim, 'sim', words[0], r)
                if (d, v) != want:
                    bad.add(f'{words[0]:04x}/{op.word:04x}')
        return bad

    def test_every_native_word_bit_exact(self):
        self.assertEqual(self.compare(isa._execute), set())

    def test_sum_mode_without_the_product_fails_our_pairs(self):
        """The external probe's rule (op2 = 000, op1 6/7: no product) applied to our words with
        Y bit 3 set disagrees with the native pairs; our reconciliation keeps the product there."""
        def no_product(op, reg, imm, N, mode, header, old):
            if op.variant.startswith('M.sum.yb1'):
                n = op.n
                z = -reg(n >> 12 & 7) if n >> 15 else reg(n >> 12 & 7)
                w = -reg(n & 7) if n & 8 else reg(n & 7)
                x = reg((op.word >> 6) & 7)
                yield (op.word >> 12) & 7, (-x if op.word >> 9 & 1 else x) + z + w, None
                return
            yield from isa._execute(op, reg, imm, N, mode, header, old)
        bad = self.compare(no_product, trials=20)
        self.assertTrue(bad)
        self.assertTrue(all(w.split('/')[1] in ('1c4b', '5d4f', '1c8b', '5d8f') for w in bad), bad)

    def test_r7_words_read_r7(self):
        """The fixed interp bug: 5d4f, 5d8f, 454f read r7 (Y = 0xf), 49c6 reads X = r7. With r3 != r7
        the old hard-coded r3 would give another value."""
        import bmc_interp as interp
        r = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, -0.9]
        cases = {(0x5d4f, (0x1002, 0x5006)): 0.6 * -0.9 + 0.6 + 0.7, (0x454f, (0, 4)): 0.6 * -0.9 + 0.5,
                 (0x49c6, ()): 0.5 * -0.9 + 0.7}
        for (word, pool), want in cases.items():
            d, got = interp.arithmetic(word, 0, list(pool), lambda k: r[k], None)
            self.assertAlmostEqual(got, want, places=12)
            self.assertNotAlmostEqual(got, want - r[7] * (0.6 if word != 0x49c6 else 0.5) + r[3] *
                                      (0.6 if word != 0x49c6 else 0.5), places=6)

    @unittest.skipUnless(NATIVE, 'macOS ARM64 for the native runs')
    def test_native_tests_pass_with_the_decoder_in_place_of_the_table(self):
        import unittest as u
        import bmc_interp
        with mock.patch.object(bmc_interp, 'FIELDS', True):
            suite = u.defaultTestLoader.loadTestsFromNames(
                ['test_bmc_interp.NativeKernels', 'test_bmc_tick.NativeTickFdrv', 'test_bmc_programs'])
            result = u.TestResult()
            suite.run(result)
        self.assertEqual((result.testsRun > 10, result.failures, result.errors), (True, [], []))


class Execution(unittest.TestCase):
    def test_exact_runs_external_needs_the_flag_and_is_reported(self):
        exact = assemble([[0x0902, 0x3c01]])                         # A: r3 = r0 + r1
        ports = isa.run(exact, Memory(), ports=[0.5, 0.25, 0, 0, 0, 0, 0, 0])
        self.assertEqual(ports[3], 0.75)
        external = assemble([[0x0903, 0x1050, 0x2800]])               # A op 0 sub 1: r1 = imm16 0.5
        with self.assertRaises(isa.Refused):
            isa.run(external, Memory(), ports=[0.0] * 8)
        info = {}
        ports = isa.run(external, Memory(), ports=[0.0] * 8, external=True, result=info)
        self.assertEqual((ports[1], info['non_exact']), (0.5, ['A.mov.i (EXTERNAL)']))

    def test_unknown_and_conflict_never_run(self):
        self.assertEqual(isa.evidence_of('M.sum.yb1', resolved=False), isa.CONFLICT)
        with self.assertRaises(isa.Refused):
            isa.run(assemble([[0x0b02, 0x00f8]]), Memory(), ports=[0.0] * 8, external=True)   # slot end: UNKNOWN
        with self.assertRaises(isa.Refused):
            isa.run(assemble([[0x0f42, 0x1234]]), Memory(), ports=[0.0] * 8, external=True)   # no template

    def test_forward_jump_and_landing_check(self):
        skip = [[0x0b03, 0x0090, 3], [0x0903, 0x1050, 0x2800], [0x0902, 0x3c01]]
        ports = isa.run(assemble(skip), Memory(), ports=[0.5, 0.25, 0, 0, 0, 0, 0, 0], external=True)
        self.assertEqual((ports[1], ports[3]), (0.25, 0.75))           # the mov was jumped over
        ports = isa.run(assemble([[0x0b03, 0x0090, 0]] + skip[1:]), Memory(), ports=[0.5, 0.25] + [0] * 6,
                        external=True)
        self.assertEqual(ports[1], 0.5)                                # offset 0 = no jump
        with self.assertRaises(isa.Refused):
            isa.run(assemble([[0x0b03, 0x0090, 2]] + skip[1:]), Memory(), ports=[0.0] * 8, external=True)

    def test_backward_loop_with_flags_and_condition(self):
        """A counted loop: r0 -= 0.25 until it is <= 0, with a compare into flag group 3 and a
        conditional backward jump (class 0x0e0 CC holds no transfer, so flags come from a
        B-compare + x9bx instruction one packet earlier)."""
        # r0 starts at 1.0; r0 = r0 - 0.25; compare r0 + 0 into flag group 3; one spacer (flag
        # latency); jump back unless cond 12 (!Z, r0 != 0) is false.
        body = [[0x0903, 0x0c10, 0xa400],             # r0 = r0 + (-0.25)          (A.add.i)
                [0x1b04, 0x8e10, 0xb9b1, 0x0000],     # cmp r0 + 0.0, flags of unit 1 -> group 3 (class 0xd8 BTR)
                [0x0001],                             # flag latency: one instruction
                [0x1c04, 0x0090, 0x1801, 0x0000]]     # cond 12 false: skip unit 1 (the jump)
        program = bytearray(assemble(body))
        # backward offset to the start: from the end of the last packet
        offset = -(len(program) // 2)
        program[-2:] = (offset & 0xffff).to_bytes(2, 'big')
        info = {}
        ports = isa.run(bytes(program), Memory(), ports=[1.0] + [0.0] * 7, external=True, result=info)
        self.assertEqual(ports[0], 0.0)
        self.assertEqual(info['steps'], 16)                         # four passes of four packets


class Numerics(unittest.TestCase):
    def test_raw_rule(self):
        self.assertEqual(isa.raw_trunc(Fraction(1, 3)), Fraction(math.floor(2 ** 28 / 3), 2 ** 28))
        self.assertEqual(isa.raw_trunc(-Fraction(1, 3)), -Fraction(math.floor(2 ** 28 / 3), 2 ** 28))
        self.assertEqual(isa.raw_trunc(600), 88)                     # 300 + 300 wraps to 88
        self.assertEqual(isa.raw_trunc(-600), -88)
        self.assertEqual(isa.raw_trunc(1022), 510)                   # 511 * 2
        self.assertEqual(isa.raw_trunc(Fraction(1, 10)), Fraction(math.floor(2 ** 32 / 10), 2 ** 32))

    def test_chip_and_sim_modes_differ_only_where_they_should(self):
        gain = assemble([[0x0902, 0x3c01]])
        for mode in ('sim', 'chip'):
            p = isa.run(gain, Memory(), mode=mode, ports=[1.5, 0.375, 0, 0, 0, 0, 0, 0])
            self.assertEqual(float(p[3]), 1.875)                     # no clip at 1.0 in either
        big = assemble([[0x0902, 0x3c01]])
        sim = isa.run(big, Memory(), mode='sim', ports=[300.0, 300.0] + [0.0] * 6)
        chip = isa.run(big, Memory(), mode='chip', ports=[300.0, 300.0] + [0.0] * 6)
        self.assertEqual((sim[3], chip[3]), (600.0, 88))
        third = assemble([[0x0902, 0x2401]])                         # r2 = r0 * r1
        sim = isa.run(third, Memory(), mode='sim', ports=[1 / 3, 1 / 3] + [0.0] * 6)
        chip = isa.run(third, Memory(), mode='chip', ports=[1 / 3, 1 / 3] + [0.0] * 6)
        self.assertNotEqual(float(chip[2]), sim[2])
        self.assertLess(abs(float(chip[2]) - sim[2]), 2 ** -28)   # inputs and result on the 2^-28 grid


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import bmc_survey as survey
        cls.streams = [p['stream'] for p in survey.corpus()]

    def test_coverage_before_and_after(self):
        before, after = isa.coverage(self.streams, resolved=False), isa.coverage(self.streams)
        self.assertEqual(before['packets'], 61334)
        self.assertGreater(before['by_class']['CONFLICT'], 0)
        self.assertEqual(after['by_class']['CONFLICT'], 0)
        self.assertGreater(after['by_class']['EXACT'], 2568)          # the shape-gated interp's count

    def test_count_conflicts_fit_our_count(self):
        result = isa.count_conflicts(self.streams)
        self.assertEqual(sum(v['packets'] for v in result.values()), 265)
        self.assertEqual(sum(v.get('unexplained', 0) for v in result.values()), 2)
        self.assertEqual(sum(v.get('jump misses (our count)', 0) for v in result.values()), 0)
        self.assertEqual(set(int(k.split()[0], 16) for k in result), set(isa.COUNT_FIX))

    def test_jumps_land_on_packet_starts(self):
        landed = missed = 0
        for stream in self.streams:
            try:
                rows = packets(stream)
            except ValueError:
                continue
            starts = {o for o, _ in rows} | {len(stream)}
            for off, words in rows:
                dec = isa.decode(words)
                for op in dec.get('ops', []):
                    if op.variant == 'C.jump' and (op.word & 15) >> 1 < len(dec['slots']):
                        o = dec['slots'][(op.word & 15) >> 1]
                        o = o - 0x10000 if o & 0x8000 else o
                        if off + 2 * (len(words) + o) in starts:
                            landed += 1
                        else:
                            missed += 1
        self.assertEqual(missed, 0)
        self.assertGreater(landed, 1300)


if __name__ == '__main__':
    unittest.main()
