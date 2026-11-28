# Shape-gated interpreter, assembler and our own programs

Moved here from the emulator workspace (`notes/bmc-emu`, session 2, 2026-11-20). Companion
docs: [bmc-tick-model](bmc-tick-model.md) (per-sample tick) and
[bmc-slot-framing](bmc-slot-framing.md) (how stock programs are entered and left).
Nothing here has run on silicon; "exact" below means agreement with Roland's native
desktop code, under the evidence convention in [bmc-mapping-status](bmc-mapping-status.md).

## Files

| File | What it is |
|---|---|
| `tools/bmc_interp.py` | runs any order of the 92 packet shapes of the 20 profiles; refuses every other packet |
| `tools/bmc_native_kernel.py` | runs a window of Roland's native FP instructions on chosen inputs (memory plumbing replaced) |
| `tools/bmc_tick.py`, `tools/bmc_native_tick.py`, `tools/bmc_tick_fixtures.py`, `tools/bmc_fdrv_fixture.py` | tick model and its native check ([bmc-tick-model](bmc-tick-model.md)) |
| `tools/bmc_asm.py` | text to packets for exact shapes; `disassemble` is its inverse |
| `tools/bmc_programs.py`, `examples/programs/*.bmc` | gain, mix2, onepole, delay, saw, sine (14 packets) |
| `tools/bmc_framing.py` | entry/exit catalogue and `wrap` ([bmc-slot-framing](bmc-slot-framing.md)) |
| `tools/bmcdis.py`, `tools/bmc_survey.py`, `tools/bmc_coverage_interp.py`, `tools/bmc_shapes_doc.py`, `tools/bmc_routing_census.py`, `tools/bmc_predictions.py` | disassembler, coverage and expected instrument observations; output goes to the ignored `evidence/bmc-emu/out/` |

## Classes

`bmc_interp.evidence_counts()` returns `{'exact': 87, 'assumed': 3, 'context': 2}` over 92
shapes (`tests/test_bmc_interp.py` `test_92_shapes_and_classes`). Exact: the whole FDRV byte
program inside the native tick with the native FDRV callback (`tests/test_bmc_tick.py`),
Roland's FP instructions for both dry/wet tails and both LINEDRIVE allpass windows on 2,000
random inexact vectors each, and the repo's native OSC check with the interpreter substituted.
"Exact" for a stock packet also rests on a hypothesis: a packet's meaning depends only on its
own words, not on its neighbours.

## Correction: the dry/wet tail and allpass order in `tools/bmc_emulator.py`

The repo emulator computed the dry/wet tail as `L*dry + W*wet` and the allpass as
`a + (b - x)*k`. Roland's native code computes `fma(L, dry, W*wet)` and
`a + fma(-x, k, b*k)` (native windows `0x2dfccc`, `0x2f80fc`, `0x2dfad8`, `0x2dfbd8` in
`zen_arm64`). The older tests passed only because their inputs are dyadic. Since
2026-11-20 (branch `bmc-loader`) the repo emulator uses the native order.

Evidence (`tests/test_bmc_interp.py`, class `NativeKernels`, 2,000 random inexact vectors per
window, seed 4242):

- `tools/bmc_emulator.py` and `tools/bmc_interp.py` equal the native result, bit for bit, on
  all vectors of all four windows;
- the same emulator with its FMAs split into product and add (for the tail exactly the former
  order) differs from native on 793 of 2,000 vectors (both tails) and 957 of 2,000 (both
  allpass windows), so the inputs separate the orders;
- with the pre-fix `tools/bmc_emulator.py` restored, the four kernel tests fail (run by hand
  on 2026-11-20: `Ran 5 tests ... FAILED (failures=4)`).

Command: `BMC_CORPUS_DIR=$PWD/local .venv/bin/python -m unittest tests/test_bmc_interp.py -v`
(`Ran 16 tests ... OK`). Native execution needs macOS on ARM64; elsewhere the class skips.

## Our own programs

`tests/test_bmc_programs.py`: each program is bit-exact against plain Python over 3,000 ticks,
and wrong models (fused MAC, `y[n-2]`, an off-by-one delay) differ. The sine is saw ->
triangle -> a cubic shaper with fitted literals; the test asserts a max error under 0.065
against `-cos` and THD under -30 dB (session 2 measured 0.0645 and -35.1 dB). `tests/test_bmc_asm.py`: the `examples/programs/*.bmc` sources assemble to the tested
bytes, and disassemble -> assemble is the identity on more than 20 programs.
