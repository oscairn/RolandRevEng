# First supported code-generation subset

The [OSC bias/wrap profile](osc-bias-wrap-study.md) adds `osc_bias_wrap` (52 bytes, six packets): three distinct sources and targets, fixed multiply/FMA/bias/fold order, and an explicit old-marker store. Example: `examples/osc-bias-wrap.json`. It adds no hardware wrapper or voice-planner allocation.

The [LINEDRIVE input-mix/store fragment](linedrive-prefix-study.md) is the **20th**
exact profile (`line_input_mix_store`, `004..038`).

The [mapping-status inventory](bmc-mapping-status.md) summarizes the current 20
exact profiles. Recent ARM parameter/control checks add no instruction profile
or safe hardware-entry guarantee.

2026-11-10. `tools/bmc_subset.py` turns checked mix/filter and state-arithmetic operations
and explicitly assigned indices into exact packet sequences independently matched
against native FETDRIVE, LINEDRIVE and FDRV expressions. This is a constrained semantic code emitter and
inverse decoder, not a general DSP assembler, scheduler or standalone engine.

The [manager processing checkpoint](coefficient-manager-processing-study.md)
now checks the software sequencing behind EqVg updates. A preposted completion
flag can bypass the live guard in that desktop fixture. The [Fantom ARM32
check](fantom-eqvg-control-study.md) instead verifies a stale-bit clear before
arming, plus distinct type/fallback/float32 behavior. Actual caller ownership
and scheduling remain separate prerequisites. No byte-emission rule changed.

The [EqVg producer layer](eqvg-filter-generation-study.md) supplies explicit
`live_coefficients()` and `output_coefficients()` permutations from the original
generator. The latter can be quantized explicitly with `encoded_taps()` before
strict assembly. Its source offset g-1 and last-three-field orders differ between
consumers; copying the raw tuple directly is incorrect. No emitter gate is relaxed.

The [EqFaCal control layer](fdrv-cubic-waveshaping-study.md#three-coefficient-filter-generation-and-ui-dispatch-2026-11-11)
generates arbitrary native triples in `(a, feedback, delayed-input)` order.
Its `taps()` reorders them for the checked stages; `encoded_taps()` explicitly
applies the existing nearest/ties-to-even software encoding policy before strict
assembly. Exact-input emitter validation is unchanged. Optional `native_literals`
are a bounded reference-evaluation policy, never proof of hardware literal
precision or a way to alter instruction/resource fields.

The [complete FDRV arithmetic milestone](fdrv-cubic-waveshaping-study.md#complete-arithmetic-and-output-milestone-2026-11-11)
adds `fdrv_output_pair` (188 bytes): eight sources, four state-store aliases,
three live gain slots and five exactly representable 24-bit fixed coefficients.
It preserves the 154 stock bytes at 4e0..57a and appends arithmetic without the
stock coissued `00f8`. The eleven-fragment chain is 1,692 logical/stored bytes.
Examples are `examples/fdrv-output-default.json` and `examples/fdrv-output-nonzero.json`.
Returned stereo ports replace the external IO sink only in the offline reference;
this is not a loadable firmware/engine wrapper.

The [cascade milestone](fdrv-cubic-waveshaping-study.md#cascaded-history-filter-milestone-2026-11-11)
adds `cascaded_history_pair` (164 bytes), with twelve data sources including four
prefetches, four checked state-store aliases and six exactly representable 24-bit
coefficients. It retains 154 exact stock bytes. The complete chain is 1,504 bytes;
unknown following-filter arithmetic and hardware scheduling remain excluded.

The [post-cubic mix milestone](fdrv-cubic-waveshaping-study.md#post-cubic-history-mix-milestone-2026-11-11)
adds `post_cubic_mix_pair` (110 bytes), with six sources, two raw mix stores,
two final stores, a live gain slot and an explicit checked post-scale variant.
The 1,340-byte chain requires no final padding. Literal values, resource adjacency
and pre-gain/coissued-store semantics remain constrained by exact templates.

The [resampling/drive milestone](fdrv-cubic-waveshaping-study.md#connected-resampling-and-drive-milestone-2026-11-11)
adds `resample_drive_pair` (122 bytes) and separate Fantom/ZENOLOGY JSON examples.
Seven sources include a real next-packet prefetch; output cells are distinct, tap
constants must be exactly representable in 24 bits, and the two fixed drive literal
forms remain explicit. The full input-to-cubic chain is 1,230 logical/1,232 stored
bytes, with no captured native intermediates. Remaining downstream packets,
hardware precision and loading are still excluded.

The [four-section milestone](fdrv-state-variable-filter.md#four-section-filter-bank-milestone-2026-11-11)
adds 226-byte `state_variable_recombine_pair_with_output` and 202-byte
`state_variable_terminal_pair_with_output` profiles. They compose a 902-byte
input/filter-bank body with three original JSON assignments. The terminal retains
154 exact stock bytes with short recombination packets; no new arithmetic words
execute. Synthetic bridge cells are an explicit functional-fixture choice, with
on-device allocation still unresolved. Resampling arithmetic remains excluded.

The [second-filter milestone](fdrv-state-variable-filter.md#second-filter-and-recombination-milestone-2026-11-11)
adds 194-byte `state_variable_pair_with_output` and 216-byte
`state_variable_recombine_pair` forms. The latter retains 178 exact stock bytes,
seven distinct coefficient slots, checked state aliases and a future coefficient
load whose value cannot affect the current recombination. Both are exact profiles,
with original JSON examples; no general subtraction/MAC decoder is added.

The [input-stage milestone](fdrv-state-variable-filter.md#completed-input-to-first-filter-stage-2026-11-11)
adds `stereo_prefilter` and `examples/stereo-prefilter.json`: 86 logical bytes,
three coefficient slots, exact raw/mixed history aliases and explicit prefetches.
Combined with the existing filter it executes 270 logical bytes without a host
input-mix calculation. Stored padding belongs only at the complete body's end.

The [clipped half-sample pair](fdrv-cubic-waveshaping-study.md#stereo-half-sample-interpolation-and-clipping)
adds an 80-byte `clipped_half_pair` profile and original JSON example. Four sources
and six targets retain unclipped history, average-before-clip order and the
checked adjacent history relation. Exact structural decoding separates it from
the existing 80-byte scratch tail, without admitting general miscellaneous forms.

The [cubic waveshaper](fdrv-cubic-waveshaping-study.md) adds the exact 126-byte
`cubic_quad` profile and `examples/cubic-quad.json`. Four distinct source cells
and four distinct target cells supply independent curves; source right2 is also
written back unchanged. Only the complete checked packet sequence is admitted.
It takes 128 stored bytes with two final zeros and explicit `--length 126`.

The [auxiliary/add-MAC study](auxiliary-save-restore-and-add-mac.md) adds an
84-byte `register_add_mac_pair` profile. Its ten sources supply
`[A,W1,S2,B,W5,S6,next_S2,next_S6,next_W1,next_W5]`, its two targets capture
the incoming W1/W5, and its two coefficient slots supply a shared current factor
and a following factor. It computes `A/B = fma(W1/W5 + S2/S6, Ccurrent, A/B)`
under the documented native numeric policy. The original example is
`examples/register-add-mac-pair.json`; all data indices are distinct. Its body
matches the native-paired FDRV program and all five Fantom placements. No
auxiliary operation or entry wrapper is included in this profile.

The [state-variable filter](fdrv-state-variable-filter.md) adds a 184-byte
`state_variable_pair` template and `examples/state-variable-pair.json`. Its
coefficient slots are a/b/c/d/e; its ten sources and four explicit aliasing
targets preserve the checked state update. The model includes one balanced
auxiliary save/restore per port, with no arbitrary nesting or stack-depth claim.
The 146-byte body matches the native-paired stream and all five Fantom placements.
The native ring convention and all hardware entry/ownership gates remain explicit.

The [original filtered voice](original-bmc-filtered-voice.md) composes those
profiles into 384 bytes with ten seeds and eleven coefficients. The resource
planner's optional `--cutoff` mode relocates only 58 checked transfer fields;
the other 268 bytes remain protected. This adds a complete offline voice body
without a general compiler, runtime allocation or executable wrapper.
Its `--waveshape` mode inserts the exact cubic quad for 510 logical / 512 stored
bytes, 70 address fields, data extent 150 and the same seeds/coefficients.

The [original stereo oscillator voice](original-bmc-stereo-voice.md) composes
three existing profiles into a static 200-byte body. Its resource-fit checker
compares decoded requirements with five real Fantom owners; it emits no relocated
program or entry/return wrapper. No new arithmetic opcode is admitted by that
composition. The [short-add inventory](short-add-context-candidates.md) keeps
its newly bound operand field separate from unproved source/operation semantics.

The [Fantom resource planner](fantom-voice-resource-plans.md) now emits original
voice bodies with owner-specific data, coefficient and input substitutions.
A separate transfer-field byte walk protects every other byte, and model
comparison covers all five contexts. Entry/return framing, output-IO stores,
load address and runtime allocation are absent from those bodies.

## Dry/wet functional contract

With contextual stock MFX inputs `L/R` at `2016/2017`, data-array values `W(a/b)`
already computed, and coefficient-record slots `d/w/p/m`, the resulting main paths are:

```text
A = (L * Cd + W(a) * Cw) * Cp * Cm
B = (R * Cd + W(b) * Cw) * Cp * Cm
```

The dry/wet and gain comparisons in [the MAC study](dry-wet-mac-study.md) establish
these formal expressions. Finite-precision rounding, fused arithmetic and silicon
timing remain untested. Resource indices are assignments, not allocations or ownership
checks. The emitter preserves the observed packet ordering rather than attempting to
schedule operations from algebra alone.

The dry/wet fragment is 60 logical bytes, with packet starts at relative offsets
`0, 10, 20, 34, 44, 54`. The two wet indices must be distinct and in `0..0x7ff`, avoiding
aliases from the native circular-data mask. The four coefficient indices must be
distinct and in `0..0xfff`. Distinctness retains the independently checked subset;
hardware alias behavior remains unmeasured. Coefficients use tag C. Input
addresses default to the desktop pair and can select one of the checked pairs
listed below. Unknown controls, extension variants, tags, extra packets and
schema fields are rejected.

Entry/exit instructions, output stores, routing, data initialization, coefficients'
values, program placement and stop/start management are intentionally absent. A
fragment cannot be loaded as a complete program. The [kernel ABI follow-up](kernel-audio-abi-study.md)
recovers the stock `ff70/ff71` mute-mode update, manager reservations and shared routing.
The executable wrapper and the meaning of `00f8` remain open. Callers
provide the resource assignments and routing for their selected instance.

## Use without vendor artifacts

From the repository root:

```sh
mkdir -p local
python3 tools/bmc_subset.py assemble examples/dry-wet-tail.json local/my-tail.bin --stored
python3 tools/bmc_subset.py disassemble local/my-tail.bin --stored
python3 tools/bmc_dsp.py local/my-tail.bin --stored
```

Omit `--stored` for logical big-endian packet bytes. The template length is already
divisible by four, so storage conversion needs no extra padding. The command refuses
to overwrite an existing output. It never opens a device or modifies a firmware image.
The example indices are original synthetic assignments, not a reserved hardware slot.

The integration check generates both stock tails from their extracted assignments
and compares all 60 bytes with their independently matched program regions. Structural
round trip alone is not the semantic evidence: that comes from the separate native
expression comparison. Synthetic tests also exercise schema/bounds rejection, unknown
encodings, storage byte order and the command-line round trip.

## Four-stage allpass contract

The second template, `allpass4`, reproduces both independently checked LINEDRIVE
four-stage filter chains. Its seven source data indices represent the main input x,
state values s1/s2, factor k, and subsequent states s3/s4/s5, in that order. It computes:

```text
y0 = s1 + (s2 - x)  * k
y1 = s2 + (s3 - y0) * k
y2 = s3 + (s4 - y1) * k
y3 = s4 + (s5 - y2) * k
```

Its six target data indices receive `x, y0, y1, y2, y3, y3`, respectively. The names
describe dataflow, not automatic filter-state allocation: callers must arrange the
history and factor before each invocation. All thirteen source/target indices must
be distinct and in `0..0x7ff`, retaining the tested subset. The same-packet stores
capture the **incoming** arithmetic value while the arithmetic computes the next
stage; a sequential store-after-compute model produces the wrong state.

The [MAC/store study](mac-controls-and-issue-study.md) compares all twelve stores across the
two native chains as signed symbolic polynomials. The emitter also reproduces both
82-byte regions byte for byte. It does not prove stability for arbitrary factors or
history, hardware precision, or safe rescheduling.

```sh
python3 tools/bmc_subset.py assemble examples/allpass4.json local/my-allpass.bin --stored
python3 tools/bmc_subset.py disassemble local/my-allpass.bin --stored --length 82
python3 tools/bmc_dsp.py local/my-allpass.bin --stored --length 82
```

The allpass fragment has 82 logical bytes and 84 stored bytes. The final two zero
padding bytes are included **before** reversing storage words. `--length 82` is
explicit when decoding the stored fragment; arbitrary trailing bytes cannot be hidden
as padding. Neither template constitutes an executable program on its own.

## Literal encoder

`bmc_dsp.encode_literal(value, width)` now complements the existing decoder. Width is
explicitly 2, 3 or 4 bytes. It selects the representable value with the smallest absolute
error; half-way cases use nearest/ties-to-even, and equal-error exponent choices use
the finest quantum. Zero has a canonical positive encoding. Non-finite numbers and
values outside the selected width's finite range are rejected rather than clipped.

This is an explicit **software assembler policy**. The actual CORE1 float-write port's
rounding is still unknown. A caller can compare `literal(encoded)` with its requested
value before accepting quantization. All 65,536 two-byte encodings preserve their
numeric values through decode/encode/decode, including alternate representations;
tests also check width-specific limits and quantization ties.

## Next extension

Recover each additional instruction's input/output and simultaneous-issue behavior
before adding it. Especially avoid interpreting a packet's written control order as
a sequential execution schedule. A useful eventual tiny-engine backend needs proven
entry/exit behavior, resource allocation, state initialization and cycle constraints in
addition to emitting these bytes.


The [offline interpreter](fragment-emulator.md) can now execute these exact
logical-byte fragments with explicit memory/coefficient/input dictionaries and
per-packet traces. It retains all emitter restrictions and supplies no wrapper or
resource allocator. Original WAV demonstrations and independent stock-byte tests
are documented there.

## Dry/wet tail with scratch transfers

Use `kind: dry_wet_tail_with_scratch` with the usual `wet_addresses` and
`coefficient_slots` plus two `scratch_addresses`. The four wet and scratch
indices must be distinct and below `0x800`. This profile has 80 logical bytes.
It appends two ten-byte packets to the original dry/wet tail. The first stores
A and B with `8fe0/cfe2`. The second reloads the same cells into A and B with
`0fe0/4fe2`. Both use header `1e05`. The decoder requires matching store and
reload addresses in channel order.

The LINE primary fragment ends at `232` and uses cells `2b/2c`. FETDRIVE ends
at `1ba` and uses `19/1a`. Native windows `2dfd44..2dfd84` and
`2f8174..2f81b4` each store two distinct computed values and reload through the
same constructor fields and ring path. The native output values agree with the
prior symbolic mix proof. The corpus test executes both actual byte ranges
with asymmetric vectors and checks each write and final port value.

The next packet combines `00f8` with the output transfers to `2018/2019`.
Its return state and issue behavior remain open, as does the trailing `ff70`.
The accepted profile ends before both packets.

## Stereo input

The `stereo_input` profile accepts `input_addresses` for the desktop pairs
`2016/2017` and `2459/245a` and the five recorded Fantom pairs. Use
decimal integers in JSON. The dry/wet profiles accept the same optional
`input_addresses`. Omitting the field selects `2016/2017`. The ten-byte packet has header `1e05` and loads
the two input slots into ports 0 and 1 with `0fe0/1fe2`. Both LINE and FETDRIVE use
the first pair in the `4020` bank and the second in the `8000` bank.
Native input-pointer loads and all four actual packet slices were checked.
The executor accepts the matching pair as its IO map for this profile.

The following input-mix packets still need independent evidence for the
duplicated literal fields and outgoing store sources. The conditional LINE
render uses the admitted stereo input packet before applying its host
shaping equations.


The additional Fantom input pairs are `2000/2001`, `2005/2006`,
`2009/200a`, `200d/200e` and `20ee/20ef`. Each pair is admitted
in its recorded channel order. The dry/wet decoder omits
`input_addresses` when it sees the original default pair.
[Checked placement and fragment extraction](fragment-emulator.md#linedrive-from-the-fantom-image)

## Fixed-point coefficient prefix

`examples/coefficient_shift4.json` supplies the exact three-packet VSOD
prefix. Its `coefficient_slots` are ordered as gain C0 followed by converted
C1. Its `target` receives converted C1. Main A retains the input half-sum
multiplied by C0. Each slot is a distinct integer in `0..0xfff` and the
target is an integer in `0..0x7ff`. `input_addresses` selects a checked
stereo pair. The 38 logical bytes take 40 stored bytes with zero padding.
The [execution contract](fragment-emulator.md#stored-fixed-point-coefficient-prefix)
records the native numeric policy and independent store bindings.

## Original oscillator composition

`bmc_allpass_oscillator.programs()` returns a 38-byte coefficient prefix and
an 82-byte four-stage allpass chain. Their logical concatenation is the
[original feedback oscillator candidate](original-bmc-allpass-oscillator.md).
Its live coefficient and initial-state manifest is emitted by the demo
renderer. No new instruction profile is admitted. The 38-byte prefix must
not be padded independently inside the combined program; convert stored
word order only after concatenating the complete 120 logical bytes.
The fragment supplies neither a task reservation nor an entry/return wrapper.
