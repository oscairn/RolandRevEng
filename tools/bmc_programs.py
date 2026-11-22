"""Small programs of our own, built only from exact packet shapes (interp.SHAPE_TABLE).

Conventions (the fixture's, not the chip's): the routing puts the input sample pair in
tag-2 cells 2016/2017 and takes the output from 2018/2019, as CSimDSP4Routing does for its
effects; tag-0 cells are this program's own (a real program needs a reservation).
Every program runs once per tick (tick.Dsp addressing; origins step after each run), so
"read cell a+1" means "what was stored at a one sample ago".

Each builder returns logical program bytes and a plain-Python model of what it computes.
"""
import math

import bmc_survey as survey  # noqa: F401  (repo tools on sys.path)
from bmc_dsp import assemble, encode_literal, literal

IN_L, IN_R, OUT_L, OUT_R = 0x2016, 0x2017, 0x2018, 0x2019


def lit3_pair(a, b):
    """Two 3-byte literals packed into three pool words (a at byte 0, b at byte 3)."""
    raw = encode_literal(a, 3) + encode_literal(b, 3)
    return [int.from_bytes(raw[i:i + 2], 'big') for i in (0, 2, 4)], literal(raw[:3]), literal(raw[3:])


def lit2(value):
    raw = encode_literal(value, 2)
    return int.from_bytes(raw, 'big'), literal(raw)


def gain(slot=0):
    """out = in * g, both channels; g is live coefficient `slot` (binary32)."""
    program = assemble([
        [0x1e05, 0x0fe0, 0x4fe2, IN_L, IN_R],          # p0 = L, p4 = R
        [0x1e05, 0x0fe0, 0x3fe2, IN_L, 0xc000 | slot],  # p0 = L, p3 = g
        [0x1503, 0x0403, 0x4503],                      # p0 *= p3, p4 *= p3
        [0x1e05, 0x8fe0, 0xcfe2, OUT_L, OUT_R],        # store p0, p4
    ])

    def model(state, left, right, coefficients):
        g = coefficients[slot]
        return left * g, right * g
    return program, model


def mix2(ka, kb, s=0x10):
    """out_L = in_L*ka + in_R*kb with 3-byte literals; out_R = in_R + in_R*kb (by-product)."""
    words, ka, kb = lit3_pair(ka, kb)
    program = assemble([
        [0x1e05, 0x0fe0, 0x4fe2, IN_L, IN_R],          # p0 = L, p4 = R
        [0x1506, 0x2420, 0x6523, *words],              # p2 = p0*ka, p6 = p4*kb
        [0x1e05, 0xafe0, 0xefe2, s, s + 1],            # scratch <- p2, p6
        [0x3e07, 0x0fe0, 0x1fe2, 0x2fe4, s, s, s + 1],  # p0 = L*ka, p2 = R*kb
        [0x5f07, 0x0c02, 0x4d06, 0x8fe0, 0xcfe2, s + 2, s + 3],  # p0 += p2, p4 += p6
        [0x1e05, 0x8fe0, 0xcfe2, OUT_L, OUT_R],
    ])

    def model(state, left, right, coefficients):
        return left * ka + right * kb, right + right * kb
    return program, model, (ka, kb)


def one_pole(feedback, y=0x20, s=0x10):
    """y[n] = x[n]*(1-c) + y[n-1]*c on the left input; y is kept in tag-0 cell `y`."""
    words, a, b = lit3_pair(1 - feedback, feedback)
    program = assemble([
        [0x1e05, 0x0fe0, 0x4fe2, IN_L, y + 1],         # p0 = x, p4 = y[n-1] (stored at y last tick)
        [0x1506, 0x2420, 0x6523, *words],              # p2 = x*a, p6 = y1*b
        [0x1e05, 0xafe0, 0xefe2, s, s + 1],
        [0x3e07, 0x0fe0, 0x1fe2, 0x2fe4, s, s, s + 1],
        [0x5f07, 0x0c02, 0x4d06, 0x8fe0, 0xcfe2, s + 2, s + 3],  # p0 = x*a + y1*b
        [0x1e05, 0x8fe0, 0x8fe2, y, OUT_L],            # y <- p0, out <- p0
    ])

    def model(state, left, right, coefficients):
        out = left * a + state.get('y', 0.0) * b
        state['y'] = out
        return out, None
    return program, model, (a, b)


def delay(samples, cell=0x10):
    """out_L[n] = in_L[n - samples], out_R[n] = in_L[n]; 1 <= samples, cell+samples <= 0x7ff."""
    if not 1 <= samples or cell + samples > 0x7ff:
        raise ValueError('delay must fit the 2048-cell ring')
    program = assemble([
        [0x1e05, 0x0fe0, 0x4fe2, IN_L, cell + samples],  # p0 = x, p4 = x[n - samples]
        [0x1e05, 0x8fe0, 0xcfe2, cell, OUT_L],           # cell <- x, out <- delayed
    ])

    def model(state, left, right, coefficients):
        history = state.setdefault('h', [0.0] * samples)
        out = history[0]
        history.append(left)
        del history[0]
        return out, None
    return program, model


def saw(slot=1, phase=0x30, scratch=0x31):
    """Phase accumulator: ph = wrap(ph + inc/4) into [-1, 1); out_L = ph.
    inc is live coefficient `slot`; frequency = inc * rate / 8 at sample rate `rate`."""
    from oscillator_phase_study import normalize_phase_sum
    program = assemble([
        [0x3e07, 0x4fe0, 0x5fe2, 0x6fe4, 0xc000 | slot, phase + 1, scratch],  # p4 = inc, p5 = ph[n-1]
        [0x0804, 0x5512, 0x0005, 0x2400],              # p5 = fma(p4, .25, p5)
        [0x0a02, 0xdee5],                              # p5 = wrap(p5)
        [0x1e05, 0xdfe0, 0xdfe2, phase, OUT_L],        # ph <- p5, out <- p5
    ])

    def model(state, left, right, coefficients):
        out = normalize_phase_sum(math.fma(coefficients[slot], .25, state.get('ph', 0.0)))
        state['ph'] = out
        return out, None
    return program, model


SINE_LITERALS = (1.69384765625, 2.20703125, 4.046875, 3.63671875)  # 2-byte literals 3b1a 4235 440c 43a3


def sine(slot=1, literals=SINE_LITERALS, base=0x30):
    """'Hello sine': the saw phase p, a triangle u = c - |k p|, then the cubic shaper's first six
    packets y = u*(u*u + c1 - |k1 u|), with literals fitted (unit gain) so y ~ -cos(pi p).
    Measured in tests/test_programs.py: max error 0.064 against -cos, THD about -35 dB."""
    from oscillator_phase_study import normalize_phase_sum
    (lk, rk), (lc, rc), (lk1, rk1), (lc1, rc1) = [lit2(v) for v in literals]
    zero, three = lit2(0.0)[0], lit2(3.0)[0]
    ph, p2, z, zs, u, zs2, r1, r2, l2 = (base + i for i in (0, 2, 3, 4, 5, 6, 7, 8, 9))
    program = assemble([
        [0x3e07, 0x4fe0, 0x5fe2, 0x6fe4, 0xc000 | slot, ph + 1, z],  # p4 = inc, p5 = ph[n-1]
        [0x0804, 0x5512, 0x0005, 0x2400],              # p5 = fma(p4, .25, p5)
        [0x0a02, 0xdee5],                              # p5 = wrap(p5)
        [0x1e05, 0xdfe0, 0xdfe2, ph, p2],              # ph, p2 <- p5
        [0x1e05, 0x0fe0, 0x4fe2, p2, z],               # p0 = p
        [0x3407, 0x2410, 0xcfe2, 0x4fe4, lk, zs, z],   # p2 = p*k
        [0x2c06, 0x1400, 0x6510, 0x2e92, zero, lc],    # p2 = c - |p2| (p6 = p4*0)
        [0x1e05, 0xafe0, 0xefe2, u, zs2],              # u <- p2
        [0x1e05, 0x0fe0, 0x4fe2, u, r2],               # cubic profile packets 1..6, channel L1 = u
        [0x3407, 0x2410, 0xcfe2, 0x4fe4, lk1, r2, r1],
        [0x2c06, 0x1400, 0x6510, 0x2e92, three, lc1],
        [0x2c05, 0x1c42, 0x5504, 0x6f90, three],
        [0x2e05, 0x1440, 0x5d46, 0x0fe0, l2],
        [0x5f08, 0x2410, 0x5544, 0x9fe2, 0x4fe4, three, OUT_L, r2],  # out <- y
    ])

    def model(state, left, right, coefficients):
        p = normalize_phase_sum(math.fma(coefficients[slot], .25, state.get('ph', 0.0)))
        state['ph'] = p
        v = p * rk
        v = rc - (v if v >= 0 else -v)
        w = v * rk1
        y = (v * v + (rc1 - (w if w >= 0 else -w))) * v
        return y, None
    return program, model


def run(dsp, program, inputs, *, allow_assumed=False, mode=None):
    """One program run per tick on one DSP; returns the (2018, 2019) cell values per tick.
    mode None: the shape-gated interp; 'sim' or 'chip': the field decoder (bmc_isa) with that
    numerics (outputs converted to float)."""
    import bmc_interp as interp
    outputs = []
    for left, right in inputs:
        dsp.tag2.write(0x16, left); dsp.tag2.write(0x17, right)
        if mode is None:
            interp.run(program, dsp, allow_assumed=allow_assumed)
            outputs.append((dsp.tag2.read(0x18), dsp.tag2.read(0x19)))
        else:
            import bmc_isa
            bmc_isa.run(program, dsp, mode=mode)
            outputs.append(tuple(float(dsp.tag2.read(a)) for a in (0x18, 0x19)))
        dsp.tag0.step(); dsp.tag2.step()
    return outputs
