# BMC field-level decoder, chip numerics and the single-step probe (2026-11-21)

Our own implementation: `tools/bmc_isa.py`, tests `tests/test_bmc_isa.py`, probe ops in
`tools/fantom_core1_dsp_loader.s` (probe build) with tests in
`tests/test_fantom_core1_dsp_loader.py`.

## Where the facts come from (clean-room note)

The word fields, unit semantics, class templates and silicon numerics are **findings of an
external study** of the same chip family: the SYSTEM-8/SYSTEM-1 work at
<https://github.com/enorrmann/roland-plugout-reveng>, measured on those instruments. That
repository had no license when this was written (it carries the MIT License since 2026-11-21). We used its facts only. None of its code, text, decoded Roland code,
disassembly or containers were copied, and nothing from it was executed. Each fact is restated
in our own code and words, and each is graded by what our evidence shows:

| fact (external study) | how we checked it | grade |
|---|---|---|
| header = class (bits 15..5, a template number) and length | our `packets()` uses the same rule, 61,334 corpus packets tile | EXACT (structural) |
| class templates (unit letter per body word) | 130 of our 251 corpus classes are in its table. Our header count formula agrees except in 9 classes (265 packets, below). The templates of the 32 classes our native pairs ran reproduce those pairs | EXACT for 32 classes, CONSISTENT/EXTERNAL for the others |
| ALU word D/op/X/mY/Y; unit A ops 1..7; immediate at byte Y of the slot array | `test_every_native_word_bit_exact`: every A/B/M word of our native-run packets, 200 random register sets each, equal bit for bit to interp's native-checked semantics | EXACT for the variants listed in `NATIVE_VARIANTS` |
| MAC: P1 = Y*X, P2 = c*Z, op1 bits (negate, +W, +P2), D >= 8 halves, Y bit 3 not a negation | same test, and the native tests rerun with the decoder in place of interp's table | EXACT for 7 MAC variants |
| MAC "sum mode" (op2 = 000, op1 6/7): no products | contradicted by our pairs when Y bit 3 is set; see conflicts | resolved: split by Y bit 3 |
| unit B min/max/abs, shifts, clamp, wrap | clamp (`8ed8`...), wrap (`dee5`), `c - abs(x)` native-run; the others not | EXACT / EXTERNAL |
| transfer `R mode Y`, mode fe, slot Y>>1 | 55 native transfer words | EXACT |
| `009Y` jump, offset = signed slot word counted from the end of the instruction | 1,347 of 1,347 corpus jumps land on a packet start (`test_jumps_land_on_packet_starts`) | CONSISTENT |
| `x9bY` flags of unit Y into group X-8; conditions; flag latency one instruction | flag words sit in transfer positions (2,599 of 2,605); semantics not checked | CONSISTENT (position) / EXTERNAL (meaning) |
| RAW numbers, exact then truncated toward zero, magnitudes wrap mod 512, no clip at 1.0 | not checkable on our data (our references are binary64). Implemented as `mode='chip'` | EXTERNAL |
| about 925-945 instructions per sample at 96 kHz on the SYSTEM-8 | not checkable offline | EXTERNAL |
| bank 5 serves one load and one store per instruction | not checkable offline; the probe program obeys it | EXTERNAL |
| rewriting a running program with a backward jump can hang the DSP until a power cycle | not checkable offline; the loader's write order now avoids it | EXTERNAL |

Facts that come from **our** data and not from it: the native order of the arithmetic
(`fma(X, Y, inner) + W`), the af60/af61 save/restore pair, the templates of five FANTOM classes
(`OWN_LAYOUTS`), the counts of nine others (`COUNT_FIX`), and the DSP memory map in CORE1's own
dump table (below).

## Evidence classes and the interpreter

`bmc_isa.evidence_of(variant)` puts every decoded variant in one class:
EXACT (reproduces our native-run pairs), CONSISTENT (a structural claim checked on our corpus),
EXTERNAL (measured on the external study's hardware only), CONFLICT, or UNKNOWN.
`bmc_isa.run()` executes EXACT variants by default. CONSISTENT and EXTERNAL variants run only
with `external=True`, and `result['non_exact']` lists the ones that ran (the CLI
`python tools/bmc_isa.py run prog.bmc --external` prints them). CONFLICT and UNKNOWN never run.
Not modelled, so treated as UNKNOWN for execution: hidden registers and indexed, bank-5 and tap
transfers (the hidden values and their integer scaling are not pinned down), the unit-B bit
operations, the special functions, `00f8` and the `008x`/`00ax` call words.

`bmc_interp.FIELDS = True` makes `bmc_interp.run` execute through the decoder.
`test_native_tests_pass_with_the_decoder_in_place_of_the_table` runs the native kernel tests,
the native FDRV tick tests and our program tests that way: all pass.

## Coverage of our corpus (61,334 packets)

`python tools/bmc_isa.py coverage` (run 2026-11-21, `BMC_CORPUS_DIR=$PWD/local`):

| packets by worst class | before: shape-gated interp | decoder, before conflict work | decoder, after |
|---|---:|---:|---:|
| EXACT | 2,568 (4.19%) | 22,761 (37.1%) | 23,082 (37.6%) |
| CONSISTENT | - | 5,622 | 5,634 |
| EXTERNAL | - | 20,583 | 21,134 |
| CONFLICT | - | 1,031 | 0 |
| UNKNOWN | (58,724 refused) | 11,337 | 11,484 |
| distinct control words EXACT / CONSISTENT / EXTERNAL / CONFLICT / UNKNOWN | 141 exact | 1,393 / 7 / 804 / 107 / 1,449 | 1,446 / 7 / 855 / 0 / 1,452 |

A packet's class is the worst of its words and of its template. EXACT means every word decodes
to a variant our native pairs reproduce, inside a template the pairs fixed. 19,242 of the 23,082
EXACT packets address only the memories the tick model has (tags 0, 2, C). The others also
reach bank 5, IOMD or MXM, whose behaviour is not modelled. The "before" column is
`out/coverage_interp.json` of session 2.

## The conflicts

**(a) Sum-mode MAC.** The external probe (op1 = 6, op2 = 000, register Y = r3 with bit 3
clear) measured X + W + Z with no product. Our native pairs (`1c4b`, `1c8b`, `5d4f`, `5d8f`,
all with Y bit 3 set) compute X*Y + W + Z, bit for bit, over 4,096 FDRV frames.
`test_sum_mode_without_the_product_fails_our_pairs` shows the no-product rule fails on these
words and on no others. The decoder therefore splits the variant: `M.sum.yb1` (Y bit 3 set: product
kept) is EXACT, and `M.sum.yb0` (bit 3 clear: no product) is EXTERNAL. Both rules can hold at
once, so the hypothesis "Y bit 3 keeps the product" fits both sources. Our corpus has 834 words
of the first kind and 272 of the second. One probe on either chip settles it.

**(b) The 265 count disagreements** (`bmc_isa.count_conflicts`, nine classes). Our header
formula fits the bytes in 263 of the 265:

| class | template / ours | packets | judgement |
|---|---|---:|---|
| 0x120 | MAN 2 / 3 | 69 | the extra word is C-like (00f8, condition); 2 jumps land on packet starts |
| 0x2d8 | AAB 3 / 4 | 43 | extra word C-like |
| 0x178 | ABBCCC 6 / 3 | 42 | the template is longer than the packet |
| 0x108 | MMNN 2 / 3 | 32 | extra word C-like |
| 0x098 | MN 1 / 2 | 32 | extra word C-like; 4 jumps land |
| 0x318 | AB 2 / 4 | 18 | extra words C-like; 18 jumps land |
| 0x1d8 | CCCCC 5 / 3 | 16 | 6 too long; 10: the template's extra units are the slot words our `008x`-`00ax` words address; 4 jumps land |
| 0x5ee | ABBCTTTI 7 / 8 | 7 | the extra word is an `x9bx` flag word (a transfer position) |
| 0x590 | AABC 4 / 5 | 6 | 4: immediates are round numbers only under our count (256.0); 2 unexplained by the rule (under our count the immediate is 511.99998, the largest 24-bit value) |

No jump misses under our count. These nine classes now use our counts (`COUNT_FIX`). The A/B/M
letters before the extra word stay the external ones.

**(c) Our interpreter's r3/r7 bug.** `bmc_interp.arithmetic` hard-coded r3 for `5d4f`,
`5d8f`, `454f` (Y = 0xf means r7) and for `49c6`'s X (r7). Native runs could not tell the two
apart: every profile loads r3 and r7 from one coefficient address. Fixed in `tools/bmc_interp.py`
and in the workspace copy. `test_r7_words_read_r7` uses r3 != r7. The legacy repo emulator keeps
r3; `LegacyEquivalence` excludes these four words from its random-order comparison.

## Chip numerics mode

`mode='chip'`: exact rationals, one truncation toward zero per result into RAW, magnitudes
mod 512 with the sign kept, no clip at 1.0. Inputs and coefficients are converted to RAW when
loaded. `bmc_predictions.numerics_modes()` runs each of our programs 3,000 ticks in both modes:

| program | samples differing | largest difference |
|---|---:|---:|
| gain | 3,000 | 6.3e-9 |
| mix2 | 3,000 | 9.5e-9 |
| onepole | 3,000 | 7.5e-8 |
| delay (37) | 2,963 (from tick 37: the input's RAW truncation) | 3.7e-9 |
| saw | 2,994 | 1.7e-7 |
| sine | 3,000 | 1.2e-7 |
| sine440 | 3,000 | 1.3e-7 |
| sine440wrap (the wrap probe) | 3,000 | 0.50 (peak 0.835 vs 0.500) |

In the seven programs the modes differ by 1.7e-7 at most, about -135 dB below full scale.
That is truncation, not saturation. Only `examples/programs/sine440wrap.bmc`, which drives
values past 512 on purpose, differs audibly.

## The DSP tick rate on the FANTOM

From our firmware, statically: the FANTOM's CORE1 computes DSP constants for **48 kHz**.
- The stock OSC effect's stored increment, at all four FANTOM placements, is 0.018333333 =
  2*440/48000. The ZENOLOGY copy of the same effect stores 0.019954648 = 2*440/44100
  (`python tools/oscillator_phase_study.py --core1 local/b0c1a.bin`, fields `increment` and
  `fantom_placements`).
- The EQ coefficient generator uses `fixed_rate: 48000`
  (`python tools/fantom_eqvg_study.py local/b0c1a.bin`).

If the DSPs ticked at 96 kHz, Roland's own OSC would sound an octave high and its EQs would sit
an octave off. So the FANTOM's DSPs very likely tick at 48 kHz. This is not measured on silicon.
The external study measured 96 kHz on the SYSTEM-8. `bmc_predictions.sine_rate()` gives both
cases: 440.0024 Hz at 48 kHz, 880.0049 Hz at 96 kHz.

## The DSP memory map, from CORE1's own dump table

The bmc0 CORE1 image contains a debug dump table of 130 entries: flags, name, address, bytes. It
names the same windows as the SYSTEM-8 table the external study reports. We located it in our
image at file offset `0xd948c` (the entry for `DT00 (RAW)`) with our own script. Per DSP n
(0..5):
- `DTn0` (bank 0, the ring) at `0x41400000 + n*0x100000`, with IEEE / SD31 / RAW views at
  +0 / +0x2000 / +0x4000, 0x800 words;
- `DPCn` (bank 5) at `0x41114000 + n*0x4000`, views at +0 / +0x1000 / +0x2000, 0x400 words;
- `IPGn` and `PRGn` (0x10000 bytes) at `0x41440000` / `0x41460000 + n*0x100000`;
- the DSPM entries (`DTM0`, `DPCM` at `0x41110000`, `PRGMPT` at `0x41260000`);
- `WM2418` at `0x41300000` (0x80000 bytes);
- the IOMD blocks: `IOMD0(DSP4/5)` at `0x4113c000` (0x300 bytes), `IOMD1(DSP2/3)` at
  `0x4113c300`, `IOMD2(DSP0/1)` at `0x4113c380` (0x80 each).

The IOMD split matches the corpus exactly. DSP4/5 programs touch `6000`..`60bf`, DSP2 `60c0`..`60df`
and DSP0/1 `60e0`..`60ff`. So a DSP word `60nn` is IOMD word nn, and `60e0`/`60e1` are in
DSP0/1's own block. A stock DSP1 test program stores its left/right pair there.
`examples/programs/sine440.bmc` now stores its output to `60e0`/`60e1` as well as to `io:18`.

## Single-step probe (designed, tested in emulation)

Goal: measure numerics on the owner's chip in minutes, as the external study did on its units.
Probe build only (`--defsym PROBE=1`). The flash kit is built without it, and the default build's
C1A is unchanged (`ff9955b4...3420`).
- **PEEK** (`P`, 0x50): 4..24 bytes of DSP n's bank-5 RAW view (`DPCn (RAW)`, n = 6 for DSPM),
  plain CPU reads.
- **POKE** (`K`, 0x4b): 1..6 words into it, with the WRITE payload format (word sum first),
  each word read back.
- **step** (host, `fantom_core1_dsp_probe.py step --words 0902.3c01 --registers ...`):
  1. poke a sentinel into the eight result words and the operands into bank-5 words `A110`..;
  2. upload a DSP0 program that loads r0..r7 from `A110`.. one transfer per instruction, runs
     the instruction, a `0001`, and stores r0..r7 to `A100`..;
  3. peek the results; a word still equal to the sentinel means the program did not run;
  4. RESTORE.

Tested in Unicorn on the real image (`SingleStepProbe`): PEEK/POKE on the DSP0, DSP1 and DSPM
views, refusals (status 11, sum mismatch 12 with nothing written), and the kit build answering
11 and touching nothing. One whole measurement runs end to end, with the DSP side played by our
interpreter on the bank-5 bytes, and returns r3 = r0 + r1. A hand mutation of the view base fails
two of the three tests.

Not shown: that the CPU may read and write the bank-5 view while the DSP runs, that `Axxx`
transfers reach that view on the FANTOM, and that DSP0 is a safe host for the probe program.
Each needs the instrument. The probe build is not in any flash kit.
