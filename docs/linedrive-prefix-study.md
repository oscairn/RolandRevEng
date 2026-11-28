# LINEDRIVE quantized-nonlinear prefix `00e..13e`: admitted mix slice + exact gap inventory

**Status: done (W5). 2026-11-19.** The LINEDRIVE input-mix/store slice `004..038`
is **admitted as the 20th exact DSP-sequence profile** `line_input_mix_store`.
"Exact" rests on: the pinned bytes round-trip, the native instruction window
matches, and the emulator's cells 1/2 equal both the `native_stereo_mix` oracle and
the result of executing the native instructions `2df888..2df8a4` on this CPU, on
inputs where every alternative arithmetic order gives a different result (see
Fixtures). Which of the controls `4822`, `2424`, `3467` carries which operation is an
assignment that makes the output match, not a decode of those words. The rest of the `00e..13e` prefix is inventorised
word-by-word; every `data_reference` and every admitted/transfer word in the
prefix is resolved, and the first blocking word of the remaining quantizer/shaping
region `038..13e` is `0x5562`.

This study extends the shaping/state references:
[line-prefix-shaping-study](line-prefix-shaping-study.md) (native channel equations,
FMA policy) and [line-state-and-history-study](line-state-and-history-study.md)
(native ring/origin model). It reuses `line_state_study.study()` for the exact
native ring-access map and asserts the native mix window directly against the
pinned ZENOLOGY ARM64 image.

## Scope and the precise gap

- The 578-byte LINEDRIVE bank-A program (base `0x4020`, SHA
  `a7306c45ee503e60061261f9fa0fde3f8dfc708e6c245b3868e917e6a7d3ea02`) and its
  native callback `2df874..2dfd94` are the pinned context.
- Per-word inventory reports **152 words** inside `00e..13e`:
  **49 `pool_word`**, **38 `unresolved_control`**, **36 `packet_header`**,
  **18 `transfer`**, **8 `data_reference`**, **3 `admitted_control`**.
- **8 `data_reference`** words map to logical ring cells `1,2,3,4,6,7,27,28`
  (cells 27/28 are the current factors, cell 6 the pre-rational smoother, cells
  1/2 the mixed inputs that the admitted slice writes). All are resolved.
- The **38 unresolved controls** `5562,7065,2485,fe10,b9b2,ac99,aed2,1e10,2490,
  aeda,0e8b,5424,643e,420,1463,5464,647e,ceae,4086,0044,1044` (plus repeats) are
  the quantizer/drive-gain/smoothing/factor controls of `038..13e`. They have
  native-window context but **no admitted exact DSP semantics**.
- **`first_blocking_word == '0x5562'`** (the `5562/7065` drive-scale packet at
  `038..048`): its exact arithmetic/transfer semantics are not admitted, so it is
  the first word that blocks a bounded fragment of `00e..13e`. The study assigns
  no per-control arithmetic to `038..13e`; the quantum/shaping windows
  `2df8f4..2dfa60` are documented in the shaping study.

## The admitted slice `004..038` (`line_input_mix_store`, profile 20)

Native window `2df884..2df8e4`, 52 logical bytes, 4 packets. Stock fragment hex
(should equal `assemble_line_input_mix_store`):

```
1e050fe01fe220162017080648221940000000000000100824243467000400043000003000003e07afe0bfe25fe400010002c002
```

sha256 `f91519d07d510fc74c830e2ea3facd0926adcc62b522ac71b6d0d10ef02cd171`.

### Mix identity (arithmetic order checked by native execution)

The packet loads live L/R (float32) and computes, with the native FMADD order:

```
shared = fma(L, M, R*M)          # fmul d3,# M ; fmadd d2,d0,d2,d3
L' = fma(L, S, shared)           # fmadd d0,d0,d3,d2
R' = fma(R, S, shared)           # fmadd d1,d1,d3,d2
L' = M*(L+R) + S*L ;  R' = M*(L+R) + S*R
```

- **M = field14** (object double `0x58`, stock `0`), in the `4822/1940` packet.
- **S = field24** (object double `0x78`, stock `1`), in the `2424/3467` packet.
- The emulator attaches the left mix to `4822` (port 2) and the right mix to
  `2424`/`3467` (port 3). That attachment is chosen so the output matches; it is not
  a decode of the control words.
- Both live literals are width-3 float32 in the packet; the executor supplies
  `native_literals=(mono, stereo)` and **rejects** a missing literal (no
  unknown-as-zero).
- Result `L'`/`R'` are stored to **ring cells 1/2** via `afe0/bfe2` (main value 3
  → data cell; `bfe2` goes through the port-11 store tuple), and live **C2
  (float32) is loaded into port 5** via `5fe4`.

Native anchors asserted by `native_mix_window(md, Z)` (in the pinned ARM64 image):

```
0x2df888 ldr d0,[x12]        0x2df88c ldr d1,[x11]
0x2df890 ldr d2,[x8,#0x58]   0x2df894 fmul d3,d1,d2
0x2df898 fmadd d2,d0,d2,d3   0x2df89c ldr d3,[x8,#0x78]
0x2df8a0 fmadd d0,d0,d3,d2   0x2df8a4 fmadd d1,d1,d3,d2
0x2df8c4 str d0,[x9,w14,uxtw #3]   0x2df8d8 str d1,[x9,w13,uxtw #3]
```

### Fixtures (emulator vs the oracle vs executed native instructions)

Each fixture is run three ways: `execute_fragment` on the assembled fragment (the
emulator computes the mix itself; it does not call `native_stereo_mix`), the
`native_stereo_mix` oracle, and, with `--execute-native`, `execute_native_mix`: the
verbatim native bytes `2df888..2df8a4` wrapped in a stub that only sets the pointer
registers and stores `d0`/`d1`, run on this CPU (macOS ARM64). The study fails if any
of the three differ.

**Stock** `(L,R)=(0.2,-0.1)`, `(M,S)=(0,1)` (coefficient slot 2 = `0.5` live C2):
`execute_fragment(STOCK_MIX, {}, {2:0.5}, {0x2016:0.2,0x2017:-0.1})` yields
`data[1] == data[2] == native_stereo_mix(0.2,-0.1, mono=0, stereo=1)` bit-for-bit,
and `ports[5] == 0.5`.

**Order cases** `(L,R,M,S)` = `(0.2,-0.1,0.3,0.7)`, `(0.1,0.7,0.3,0.9)`,
`(-0.3,0.6,0.7,0.1)`. These decimals have no exact binary64 value, so products and
sums round. On the first case the native instructions give
`L' = 0x1.5c28f5c28f5c3p-3`, `R' = -0x1.47ae147ae147ap-5`; every alternative order
in `ALTERNATIVE_ORDERS` gives `L' = 0x1.5c28f5c28f5c2p-3` (shared operands swapped
`fma(R,M,L*M)`, shared unfused, shared factored `(L+R)*M`, outer unfused, all unfused,
reassociated `L*M+(R*M+L*S)`; the first three also change `R'`). So the comparison
can fail, and a mutated emulator with the shared operands swapped does fail the tests.
The emulator, the oracle and the native execution agree bit for bit on all four
fixtures:

```sh
BMC_CORPUS_DIR="$PWD/local" .venv/bin/python tools/linedrive_prefix_study.py --execute-native --out local/linedrive-prefix-study.json
# admittance.native_executed = true; every exact_fixtures[i] has
# native_cell1 == cell1 == expected_cell1 and native_cell2 == cell2 == expected_cell2;
# admittance.alternative_orders_differ lists, per alternative, the cases it fails.
```

The earlier perturbed fixture `(2,-3,1/2,1/4)` is exact in binary64: every order
gives `(0.0,-1.25)`, so it showed the mix is not a passthrough but could not show an
operation order. `test_dyadic_case_cannot_tell_orders_apart` keeps that on record.

### Unresolved-within-admission (explicit, not collapsed)

- **Fields 17/27** are the second width-3 live-literal slots, byte-equal to
  `14/24` in the pinned program but with no separate constructor record; native
  reads only field14/field24 doubles. Their identity/ownership is **not** proven.
- **`2424/3467` per-control split is un-resolvable**: native does only one right
  mix, so both controls re-derive the same bit-identical right value. Accepted
  because cells 1/2 are the observable native output, and their values match the
  executed native instructions on the order cases.

## Evidence cross-checks

The regression suite pins the stock bytes, round-trips and decodes the live
mono/stereo literals, rejects an altered store cell, requires explicit
`native_literals`, checks that the order cases separate every alternative order,
compares the emulator with the oracle on them, executes the native window and
compares it with both (macOS ARM64 only), and asserts the native window anchors against `lib.Z` (sha
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`).

Reproduce (Python 3.13, capstone 5.0.7):

```sh
cd research/RolandRevEng
BMC_CORPUS_DIR="$PWD/local" .venv/bin/python tools/linedrive_prefix_study.py --execute-native --out local/linedrive-prefix-study.json
BMC_CORPUS_DIR="$PWD/local" .venv/bin/python -m unittest discover -s tests -p 'test_linedrive_prefix_study.py' -v
```

The study tool emits JSON to `local/` (gitignored). Native/firmware digest pins:
native image `b8ba7f41…`, LINEDRIVE program `a7306c45…` (bank A), Fantom CORE1
`6d95449a…`, stock fragment `f91519d0…`.

The conditional renderer gains `fragment_mix=True` / `--fragment-mix`: it replaces
the direct oracle mix with execution of the admitted fragment. With default
`mono=0, stereo=1` it is **bit-identical** through the allpass and dry/wet tails,
so the fragment composes into the LINEDRIVE chain exactly.

## Still unresolved

- All `038..13e` controls (`5562` = first blocker) — exact DSP semantics not
  admitted; the study assigns no suffixed arithmetic.
- Fields `17`/`27` tie and the `2424/3467` per-control split (above).
- Full suffix `232..242` (co-issued output stores with `00f8` + `ff70` under a
  return contract).
- No silicon precision, ring advance, cadence, or hardware wiring is claimed
  anywhere in this study.
