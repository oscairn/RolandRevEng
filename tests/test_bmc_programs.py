"""Item 2: our own programs, from exact shapes only, in the tick model, against plain Python.

Each program runs 3,000 ticks (past one 2,048-cell ring wrap) on a test signal; every
output sample must equal the model bit for bit. For each, a plausible wrong model (an
off-by-one delay, a fused instead of a rounded product, a missing wrap) must differ, so
the comparison can fail.
"""
import math
import os
from pathlib import Path
import random
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE = (CORPUS / 'zen_arm64').exists() and hasattr(math, 'fma')
if HAVE:
    import bmc_interp as interp
    import bmc_programs as programs
    import bmc_tick as tick
    from bmc_dsp import packets

TICKS = 3000


def signal(n=TICKS, seed=3):
    rng = random.Random(seed)
    return [(0.5 * math.sin(2 * math.pi * 441 * t / 48000) + 0.01 * rng.uniform(-1, 1),
             0.3 * math.cos(2 * math.pi * 97 * t / 48000) + 0.01 * rng.uniform(-1, 1)) for t in range(n)]


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class OwnPrograms(unittest.TestCase):
    def execute(self, program, model, coefficients=None, inputs=None):
        coefficients = coefficients or {}
        dsp = tick.Dsp(4)
        for slot, value in coefficients.items():
            dsp.set_coefficient(slot, value)
        live = {k: tick.f32(v) for k, v in coefficients.items()}
        inputs = inputs or signal()
        got = programs.run(dsp, program, inputs)
        state, want = {}, []
        for left, right in inputs:
            want.append(model(state, left, right, live))
        for t, (g, w) in enumerate(zip(got, want)):
            self.assertEqual(g[0].hex(), w[0].hex(), f'left, tick {t}')
            if w[1] is not None:
                self.assertEqual(g[1].hex(), w[1].hex(), f'right, tick {t}')
        return got, inputs

    def test_only_exact_shapes(self):
        for program in (programs.gain()[0], programs.mix2(.75, -.3)[0], programs.one_pole(.9)[0],
                        programs.delay(100)[0], programs.saw()[0]):
            for _, words in packets(program):
                self.assertEqual(interp.SHAPE_TABLE[interp.control_shape(words)]['class'], 'exact')

    def test_gain(self):
        program, model = programs.gain(0)
        got, _ = self.execute(program, model, {0: 0.7071})
        self.assertNotEqual(got[5][0], 0.0)

    def test_mix2(self):
        program, model, (ka, kb) = programs.mix2(0.6180339887, -0.2718281828)
        got, inputs = self.execute(program, model)
        fused = sum(math.fma(l, ka, r * kb) != g[0] for (l, r), g in zip(inputs, got))
        self.assertGreater(fused, 0)        # a fused multiply-add would be a different program

    def test_one_pole(self):
        program, model, (a, b) = programs.one_pole(0.95)
        got, inputs = self.execute(program, model)
        # Wrong model: the feedback read one sample later (y[n-2]) differs.
        y1 = y2 = 0.0
        wrong = []
        for left, _ in inputs:
            out = left * a + y2 * b
            y2, y1 = y1, out
            wrong.append(out)
        self.assertNotEqual([g[0] for g in got], wrong)
        # And it is a lowpass: the 441 Hz input comes out smaller than it went in.
        self.assertLess(max(abs(g[0]) for g in got[1000:]), 0.5)

    def test_delay(self):
        for samples in (1, 37, 2000):
            program, model = programs.delay(samples)
            got, inputs = self.execute(program, model)
            self.assertEqual(got[samples][0], inputs[0][0])
            self.assertNotEqual(got[samples + 1][0], inputs[0][0])
        with self.assertRaises(ValueError):
            programs.delay(0x7f0)

    def test_saw(self):
        rate, freq = 48000, 440.0
        inc = 8 * freq / rate
        program, model = programs.saw(1)
        got, _ = self.execute(program, model, {1: inc}, [(0.0, 0.0)] * TICKS)
        values = [g[0] for g in got]
        self.assertTrue(all(-1 <= v < 1 for v in values))
        wraps = sum(1 for a, b in zip(values, values[1:]) if b < a)
        self.assertEqual(wraps, int(TICKS * freq / rate))   # 27 periods in 3,000 ticks
        no_wrap = math.fma(tick.f32(inc), .25, 0.0) * TICKS
        self.assertGreater(no_wrap, 1)                       # without the wrap it would leave [-1, 1)


    def test_sine(self):
        rate, freq = 48000, 1000.0
        program, model = programs.sine(1)
        for _, words in packets(program):
            self.assertEqual(interp.SHAPE_TABLE[interp.control_shape(words)]['class'], 'exact')
        got, _ = self.execute(program, model, {1: 8 * freq / rate}, [(0.0, 0.0)] * TICKS)
        y = [g[0] for g in got]
        # Against -cos of the phase the program itself accumulates (the saw model).
        state, phases = {}, []
        for _ in range(TICKS):
            programs.saw(1)[1](state, 0, 0, {1: tick.f32(8 * freq / rate)}); phases.append(state['ph'])
        error = max(abs(a + math.cos(math.pi * p)) for a, p in zip(y, phases))
        self.assertLess(error, 0.065)
        self.assertGreater(error, 0.01)   # an approximation, not a sine: the bound is not vacuous
        n = 48 * 60                        # 60 whole periods of 1 kHz
        def amp(m):
            re = sum(v * math.cos(2 * math.pi * m * k / n) for k, v in enumerate(y[:n]))
            im = sum(v * math.sin(2 * math.pi * m * k / n) for k, v in enumerate(y[:n]))
            return math.hypot(re, im) * 2 / n
        fundamental = amp(60)
        harmonics = math.sqrt(sum(amp(60 * h) ** 2 for h in range(2, 8)))
        self.assertGreater(fundamental, 0.95)
        self.assertLess(20 * math.log10(harmonics / fundamental), -30)

    def test_sine440_needs_no_coefficient(self):
        import bmc_asm
        from bmc_dsp import encode_literal, literal
        program = bmc_asm.assemble((HERE / 'examples' / 'programs' / 'sine440.bmc').read_text())
        inc = literal(encode_literal(8 * 440 / 48000, 2))
        self.assertEqual(inc, 0.073333740234375)
        reference = tick.Dsp(4)
        reference.set_coefficient(1, inc)
        want = programs.run(reference, programs.sine()[0], [(0.0, 0.0)] * 48000)
        got = programs.run(tick.Dsp(4), program, [(0.0, 0.0)] * 48000)   # no coefficient set at all
        self.assertEqual([float(a).hex() for a, _ in got], [float(a).hex() for a, _ in want])
        left = [a for a, _ in got]
        rising = [i for i in range(1, len(left)) if left[i - 1] < 0 <= left[i]]
        self.assertEqual(len(rising), 440)                 # one second at 48 kHz: 440.0024 Hz
        other = tick.Dsp(4)
        other.set_coefficient(1, inc * 2)
        self.assertNotEqual(programs.run(other, programs.sine()[0], [(0.0, 0.0)] * 200)[-1], got[199])
        dsp = tick.Dsp(4)
        out = programs.run(dsp, program, [(0.0, 0.0)] * 30)
        self.assertNotEqual(out[-1][0], 0.0)
        self.assertEqual((dsp.iomd[0x60e0], dsp.iomd[0x60e1]), (out[-1][0], out[-1][0]))   # same y to IOMD out words


if __name__ == '__main__':
    unittest.main()
