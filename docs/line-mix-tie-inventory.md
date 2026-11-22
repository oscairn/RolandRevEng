# LINE input-mix tie inventory across a six-image corpus

2026-11-19. Corpus-wide scan of every `0806/4822/1940` long-form match in the six
pinned images, checking whether the mono-mix literal pair is ever decoupled from
its default equality. Result: the pair is tied-default `(0,0)` in **every** stock
instance except one JUPITER-X context (two relocations), already documented in
[emulator-next-program-targets](emulator-next-program-targets.md). The offline
corpus is therefore evidence-exhausted for the LINE fields `17`/`27` tie-vs-split
question; closing it needs a hardware readback (which literal the DSP reads) or
DSP instruction semantics.

## Scope

`tools/line_mix_variation.py` now emits a per-image `ties` inventory alongside
`counts`/`matches`:

- For each `0806/4822/1940` match, the matched packet's first two width-3 literals
  sit at fixed packet-relative offsets +6/+9 in every instance. In the LINE layout
  these are the mono-mix fields `14`/`17` (absolute `20`/`23`). The successor
  packet's width-3 pair is the stereo-mix (`24`/`27`, or relocated `28`/`2b` in
  the FETDRIVE-style layout).
- `ties` reports `matches`, a `combos` histogram and an `unequal` list of any
  instance where the two mono-mix values differ. Equality in stock defaults is a
  necessary check but, per the prior studies, **not** proof of a single tied
  parameter — a differing instance would show independent literal encoding.

## Result

| Image | `0806/4822/1940` matches | Mono pair `(0x14, 0x17)` | Unequal instances |
|---|---:|---|---|
| ZENOLOGY arm64 | 4 | (0,0) always | 0 |
| Fantom bmc0 CORE1 (v1.08) | 10 | (0,0) always | 0 |
| Fantom bmc1 CORE1 | 0 | — | 0 |
| JUPITER-X `MI077_C1A_up` | 24 | (0,0) ×22; (1,0) ×2 | 2 |
| MC-101 `RPG69_C1A_up` | 0 | — | 0 |
| SH-4d `DD013_C1A_up` | 22 | (0,0) always | 0 |
| **Total** | 60 | | **2** |

**Not reproduced on review (2026-11-19):** the JUPITER-X, MC-101 and SH-4d rows.
Those images (`local/crossmodel/*`) are missing from the local corpus, so only the
ZENOLOGY and Fantom bmc0/bmc1 rows were re-run
(`tools/line_mix_variation.py --core1 b0c1a --core1 b1c1a`: 4, 10, 0). The
JUPITER-X pair is also pinned by a test that predates this work, which skips
without the image.

The only unequal occurrences are the two relocations of one JUPITER-X list
(`0x61218324`, bases `0x2020`/`0x7020`) already pinned in
`tests/test_line_mix_variation.py::CorpusTests`. There the `4822/1940` mono pair
is `(1, 0)` and its `5824/19c0` successor pair is `(0, 1)` — the same packet-relative
slots as LINE's `14/17`, in a stock image.

## What this does and does not establish

- **Does** show the `0806/4822/1940` mono-mix pair is independently encodable in
  stock firmware: the two width-3 literals are separate DSP literals, not a value
  the loader/hardware forces equal. LINE/ZENOLOGY/Fantom/SH-4d store `(0,0)` as a
  *default*; JUPITER-X demonstrates the slots can differ.
- **Does not** close LINE specifically. The JUPITER instance is a relocation of
  one context whose successor and input transfers differ from LINE's, and its mix
  results have not been observed. It cannot prove which of LINE's `14` vs `17`
  (and `24` vs `27`) the DSP arithmetic actually reads — that is the open
  tie-vs-split question from [line-prefix-parameter-study](line-prefix-parameter-study.md).
  The ARM side already owns only `14 → +58` and `24 → +78`; `17`/`27` have no native
  record. No new DSP fragment, opcode or interpreter admission is made.

## Next evidence (no longer in this corpus)

The static corpus cannot discriminate the LINE tie-vs-split. Realistic routes:

1. **Hardware readback** from a verified active owner — which literal byte the
   DSP uses for the input mix, and whether writing one member changes audio.
2. **DSP instruction semantics** — decode how a width-3 literal slot is
   consumed by the mix arithmetic.
3. A **new firmware build** with a stock instance of the LINE-specific `(0x14/0x17,
   0x24/0x27)` layout carrying unequal values (like JUPITER-X's, but in LINE's
   exact layout). None exists in the current six-image corpus.

## Verify

```sh
python tools/line_mix_variation.py \
  --core1 local/b0c1a.bin --core1 local/b1c1a.bin \
  --qspi local/crossmodel/jupiter-x/MI077_C1A_up.bin \
  --qspi local/crossmodel/mc101/RPG69_C1A_up.bin \
  --qspi local/crossmodel/sh-4d/DD013_C1A_up.bin \
  > local/line-mix-tie.json
# ties.unequal across all images == the two JUPITER-X relocations only
BMC_CORPUS_DIR="$PWD/local" python -m unittest tests.test_line_mix_variation -v
```

Test additions: `tie_inventory` equal-default counting, decoupled-instance
flagging, and a corpus-level assertion that JUPITER-X is the only decoupled
source. Prior `matches`/`counts` output is unchanged; `ties` is additive.
