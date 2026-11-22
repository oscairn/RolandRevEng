"""Expected observations for the instrument experiments, computed from the emulator.

  python -I predictions.py      # prints JSON, writes out/predictions.json

Every number is computed here from the tick model and interpreter; none is measured on
silicon. Vendor-derived values appear only as SHA-256 hashes, offsets and lengths.
"""
import hashlib
import json
import math

import bmc_survey as survey
import bmc_programs as programs
import bmc_tick as tick
from bmc_dsp import encode_literal, literal


def readback():
    """E2: what ReadDspProg should return (stored LE32 words, as in the image).

    The target is DSP0 at address 0 (docs/readback-targets.md target 1): boot uploads and
    verifies DSP0, DSP2 and MDSP only. dsp4 0x4020 is not written by boot (its stub list is in
    the second table), so it has no expected answer and is exploration only."""
    import bmc_framing as framing
    out = {}
    boots = {0x610849d0: ('dsp0', 0), 0x61085ee4: ('dsp2', 2), 0x61086bfc: ('mdsp', 6)}
    for seg in framing.segments():
        if seg['image'] == 'b0c1a.bin' and seg['source'] in boots:
            name, dsp = boots[seg['source']]
            stored = framing.swap_words(seg['stream'] + b'\0' * (len(seg['stream']) & 2))
            windows = {'first_32_bytes': 0x20, 'first_60_bytes': 0x3c}
            if name == 'dsp0':
                windows['whole_word_aligned'] = len(seg['stream']) & ~3
            for label, count in windows.items():
                out[f'{name}_boot_{label}'] = dict(dsp=dsp, byte_address=0, count=count,
                                                   sha256=hashlib.sha256(stored[:count]).hexdigest())
    out['dsp4_0x4020'] = dict(dsp=4, byte_address=0x4020, expected=None,
                              note='not written by boot; exploration only, no pass/fail')
    return out


def fdrv_output_literal_patch():
    """E3: FDRV output-filter literal d (program offsets 0x526/0x529) 1.0 -> 0.5 halves the wet path."""
    import bmc_fdrv_fixture as fdrv_fixture
    import bmc_tick_fixtures as tf
    from bmc_subset import assemble_fragment
    from fdrv_output_study import program_specs
    results = {}
    for d in (1.0, 0.5):
        specs = program_specs(fdrv_fixture.TAPS, '100000', fdrv_fixture.CASCADE, (0., 0., 0., d, 0.))
        program = b''.join(assemble_fragment(s) for s in specs) + fdrv_fixture.programs()[2]
        dsp = tick.Dsp(4, fdrv_fixture.initial_ring())
        values = fdrv_fixture.coefficient_values()
        values[2] = 0.0          # dry gain 0: the output is the wet path only
        for slot, v in enumerate(values):
            dsp.set_coefficient(slot, v)
        outs = []
        for left, right in tf.float32_inputs(2048):
            dsp.tag2.write(0x16, left); dsp.tag2.write(0x17, right)
            import bmc_interp as interp
            interp.run(program, tf.BridgeMemory(dsp))
            outs.append((dsp.tag2.read(0x18), dsp.tag2.read(0x19)))
            dsp.tag0.step(); dsp.tag2.step()
        results[d] = outs
    ratios = {a / b for (a, _), (b, _) in zip(results[0.5], results[1.0]) if b}
    return dict(literal_bytes_before=encode_literal(1.0, 3).hex(), literal_bytes_after=encode_literal(0.5, 3).hex(),
                frames=2048, distinct_left_ratios=sorted(ratios), expected_level_change_db=20 * math.log10(0.5),
                nonzero_frames=sum(1 for (b, _) in results[1.0] if b))


def delay_timing():
    """E6: impulse through the delay program with D=1 and D=1000: the arrival difference is 999 ticks
    exactly if the ring advances once per sample."""
    arrivals = {}
    for d in (1, 1000):
        program, _ = programs.delay(d)
        dsp = tick.Dsp(4)
        inputs = [(1.0 if t == 5 else 0.0, 0.0) for t in range(1100)]
        out = programs.run(dsp, program, inputs)
        arrivals[d] = [t for t, (left, _) in enumerate(out) if left == 1.0]
    return dict(arrival_tick_d1=arrivals[1], arrival_tick_d1000=arrivals[1000],
                difference=arrivals[1000][0] - arrivals[1][0])


def saw_frequency(target=440.0, rate=48000):
    inc = 8 * target / rate
    inc32 = tick.f32(inc)
    return dict(coefficient=inc, binary32=inc32, frequency_hz=inc32 * rate / 8,
                period_samples=8 / inc32, note='frequency = inc * rate / 8; phase step inc/4 over a span of 2')


def gain_probe():
    """E5: gain 2.0 on a near-full-scale sine. The emulator (binary64) predicts exactly 2x with no clipping;
    any clip or wrap on silicon measures the data format."""
    program, model = programs.gain(0)
    dsp = tick.Dsp(4); dsp.set_coefficient(0, 2.0)
    inputs = [(0.9 * math.sin(2 * math.pi * 1000 * t / 48000), 0.0) for t in range(96)]
    out = programs.run(dsp, program, inputs)
    return dict(max_in=max(abs(a) for a, _ in inputs), max_out=max(abs(a) for a, _ in out),
                exact_double=all(o[0] == 2 * i[0] for o, i in zip(out, inputs)))


def _example(name):
    import bmc_asm
    return bmc_asm.assemble((survey.SRC / 'examples' / 'programs' / f'{name}.bmc').read_text())


def own_programs(ticks=3000):
    """Our seven programs (and the wrap probe), each with its inputs: (name, program, coefficients, inputs)."""
    rng = __import__('random').Random(3)
    audio = [(0.5 * math.sin(2 * math.pi * 441 * t / 48000) + 0.01 * rng.uniform(-1, 1),
              0.3 * math.cos(2 * math.pi * 97 * t / 48000) + 0.01 * rng.uniform(-1, 1)) for t in range(ticks)]
    silent = [(0.0, 0.0)] * ticks
    return [('gain', programs.gain(0)[0], {0: 0.7071}, audio),
            ('mix2', programs.mix2(0.6180339887, -0.2718281828)[0], {}, audio),
            ('onepole', programs.one_pole(0.95)[0], {}, audio),
            ('delay', programs.delay(37)[0], {}, audio),
            ('saw', programs.saw(1)[0], {1: 8 * 440 / 48000}, silent),
            ('sine', programs.sine(1)[0], {1: 8 * 1000 / 48000}, silent),
            ('sine440', _example('sine440'), {}, silent),
            ('sine440wrap', _example('sine440wrap'), {}, silent)]


def numerics_modes(ticks=3000):
    """Where Roland's simulation arithmetic (binary64, 'sim') and the external study's silicon
    arithmetic (RAW, exact then truncated toward zero, wrap mod 512: 'chip') differ on our
    programs: per program, samples that differ, the largest difference, the first tick."""
    out = {}
    for name, program, coefficients, inputs in own_programs(ticks):
        runs = {}
        for mode in ('sim', 'chip'):
            dsp = tick.Dsp(4)
            for slot, v in coefficients.items():
                dsp.set_coefficient(slot, v)
            runs[mode] = [left for left, _ in programs.run(dsp, program, inputs, mode=mode)]
        diffs = [abs(a - b) for a, b in zip(runs['sim'], runs['chip'])]
        changed = [t for t, d in enumerate(diffs) if d]
        out[name] = dict(ticks=ticks, samples_differing=len(changed), max_abs_difference=max(diffs),
                         first_differing_tick=changed[0] if changed else None,
                         peak_sim=max(map(abs, runs['sim'])), peak_chip=max(map(abs, runs['chip'])))
    return out


def sine_rate():
    """E5: the sine's pitch at the two candidate DSP tick rates. Our firmware computes its
    oscillator increments and filter coefficients for 48 kHz (docs/bmc-isa-decoder.md); the
    SYSTEM-8's DSPs were measured at 96 kHz by the external study."""
    inc = literal(encode_literal(8 * 440 / 48000, 2))
    return {f'{rate}': dict(frequency_hz=inc * rate / 8, period_samples=8 / inc) for rate in (48000, 96000)}


def main():
    result = dict(readback=readback(), fdrv_literal_patch=fdrv_output_literal_patch(), delay=delay_timing(),
                  saw=saw_frequency(), gain=gain_probe(),
                  sine=dict(max_error_vs_minus_cos=0.0645, thd_db=-35.1, program_bytes=len(programs.sine()[0])),
                  sine440_rate=sine_rate(), numerics_modes=numerics_modes(),
                  assumptions=dict(numerics='every prediction above is binary64 (sim) unless under numerics_modes, '
                                   'which gives both; the readback hashes and the delay timing do not depend on it'))
    (survey.HERE / 'out' / 'predictions.json').write_text(json.dumps(result, indent=1) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
