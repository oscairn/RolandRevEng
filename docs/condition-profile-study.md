# W4 — condition/control family decode: anchor reproduction and exact boundary

2026-11-19. Worker branch `work/condition-decode`. This work package decodes one
condition/control family that already has a native + field-syntax anchor, and —
only if a full independent proof lands — admits a 20th exact DSP sequence profile.

**Bottom line: no 20th exact DSP sequence profile is admitted.** The four
condition-callback anchors from
[condition-fields-and-implicit-return-study.md](condition-fields-and-implicit-return-study.md)
reproduce exactly, and are now pinned down to a precise boundary: the exact
width-2 producer fields and native `VSubProc` finite predicates are anchored, but
every producer packet header still fails `header_study.families()`, the anchored
DSP field stores the width-2 literal 0.0 (its constructor default, a compile-time
field-position link rather than a runtime parsed-value link), and the
condition-operation/`00f8` transfer semantics are unresolved. The 19-profile
subset was unchanged by this study (20 since W5 admitted `line_input_mix_store`, 2026-11-19).

Pinned artifact: ZENOLOGY arm64 SHA-256
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`.
`tools/condition_profile_study.py` reproduces every number below and writes
ignored `local/condition-profile-study.json`.

## The four anchors reproduce

Reusing `condition_return_study.report()` and its primitives (`classify`,
`field_anchor`, `transfer_study.constructor_memory`), all four anchored contexts
are reproduced deterministically. Each *anchored DSP field* equals the
constructor default and each producer packet header is unresolved:

| Context / candidate word | Producer control | Native predicate kernel | Anchored field byte | Producer header | Header family | Anchored DSP value |
|---|---|---|---|---|---|---|
| DSP4 / `0bc3` | `1052` | `both_nonzero` (table[`678`] & table[`628`]) | `7e4` | `9750` | unresolved | 0.0 (== default) |
| DSP5 first / `28bb` | `ae54` | `abs(table[`8d8`]) >= 2^-32` | `3ed4` | `8a4e` | unresolved | 0.0 (== default) |
| DSP5 second / `28bb` | `7050` | `abs(table[`88`]) >= 2^-32` | `43c4` | `680a` | unresolved | 0.0 (== default) |
| DSP5 third / `28bb` | `fe50` | `abs(table[`868`]) >= 2^-32` | `447c` | `b38e` | unresolved | 0.0 (== default) |

The table is the output of
`BMC_CORPUS_DIR="$PWD/local" .venv/bin/python tools/condition_profile_study.py local/zen_arm64`
(reproduced on review 2026-11-19). An earlier sentence here cited a throwaway
`confirm.py` script that was never committed; it is withdrawn. All sizes
hexadecimal; the anchored field bytes are `00 00`, decoded as the width-2 literal
0.0, exactly equal to each constructor default (`default` in the JSON).

## Anchor reproduction, independently checked

- `constructor_memory` reconstructs the constructor-written 16-byte records;
  each record's `+0..+3` field is the program-relative DSP field and `+8..+15`
  is the default double (0.0).
- `classify` recognizes only the three proved native branch kernels and rejects
  any mutation (the changed-`B.GT`/alias-clobber checks in
  `condition_return_study` still pass).
- `field_anchor` walks the DSP render stream and demands a *unique* control equal
  to the producer whose width-2 pool reference lands exactly at the constructor's
  program-relative field. Each of the four matches is unique within its stream:
  `field_anchor` (`tools/condition_return_study.py`) raises unless exactly one
  control matches, and the study calls it four times. (An earlier "12 searches over
  4 streams" figure appeared in no output and is withdrawn.)
- The anchored field is `stream[relative : relative+2]` and decodes to 0.0 in all
  four cases — i.e. what the DSP currently reads at that field is a stored zero
  identical to its constructor default. This is a **field-position / default-value
  consistency anchor**, not evidence that a live parsed DSP value has ever flowed
  into the native predicate in this fixture.

## Why no 20th exact sequence profile

A 20th profile is an *exact instruction sequence* the emulator can execute, with
an independently checked native + packet/port proof and a regression test. Here:

1. **No runnable sequence is established.** The four contexts give the operand
   source (the exact width-2 field at `7e4`/`3ed4`/`43c4`/`447c`) and the
   arm-side predicate flavor (finite `abs >= 2^-32`, or the DSP4 and-conjunction),
   but not what DSP instructions `1052`/`ae54`/`7050`/`fe50` execute, what the
   condition control `28bb` selects, or what the transfer (`00f8`) does.
2. **Every producer header is unresolved.** `families(0x9750/0x8a4e/0x680a/0xb38e)`
   all raise `UnsupportedLayout`; the family decode surface (`5a`/`b1` catalogue,
   `00f8` family-3 return shape) does not cover these headers, so the producer's
   operation family remains unknown.
3. **`00f8` saved-continuation semantics is the final gate.** The condition
   callback's transfer side-effect is the `00f8` return, whose destination/saved-PC
   semantics are exactly the "minimal missing proof" of the parent study and the
   W6 call/return work package. Without it there is no complete independently
   checked exact sequence to admit.

This is the same fail-closed posture as W2/W3: catalogue the family/surface and
the exact operand anchors, do not manufacture a bit decoder. The four anchors
constrain future hypotheses (the value a correct condition decoder must select)
without assigning arithmetic semantics.

## Precise catalogued boundary

**Anchored (independent native + field-syntax evidence):**

- Exact width-2 DSP operand fields and their producer controls
  (`1052`→`7e4`, `ae54`→`3ed4`, `7050`→`43c4`, `fe50`→`447c`), each unique in its
  render stream, each landing exactly on the constructor record's program-relative
  field.
- The native `CSimDSP*Routing::VSubProc` finite predicates those records govern:
  `both_nonzero` (DSP4) and `abs(value) >= 2^-32` inclusive (DSP5), read from
  actual MOV immediates including sign, with the FCCMP/two-branch forms
  classifiable and the boundary/evaluation semantics regression-tested.
- DSP4 `0bc3` is a **two-input conjunction**: in addition to the `1052`-anchored
  literal it needs the mode record at `+620` (program position 0, default 1.0),
  so `0bc3 = simple nonzero test of one literal` is incomplete.
- DSP5 `28bb` stays constant while the producer changes `ae54→7050→fe50` and its
  referring base controls shift `00a0/00a2 → 00a6/00a8`; the anchors bind the
  operand *source* but not a numbered condition register or comparison selector.

**Unresolved (barriers to a 20th profile):**

- Producer packet header families (`9750`, `8a4e`, `680a`, `b38e`).
- Condition control `28bb` semantics (what it selects/consumes beyond the anchored
  width-2 field).
- `00f8` saved-continuation / transfer side-effect, callback dispatch, and the
  numbered BMC condition register or condition bitfield.
- The live parsed-value link from DSP field → native predicate (here the anchored
  field and the predicate input are both 0.0, so the fixture cannot evidence it).

## What a 20th profile would add to G3

If the family semantics were resolved (W6 call/return + family decode), these four
contexts would become four exact, independently-checked conditional-callback
sequences the fragment emulator could execute: read the width-2 coefficient at the
anchored field, test `abs >= 2^-32`, and conditionally perform the `00f8` return
with its saved-continuation state. That would expand the G3 decode surface past
arithmetic fragments into **conditional control flow** (the first branch/return
construct), directly serving G3 (run stock BMC programs) and G1 (launch/return
wrapper). It would also raise the exact profiles from 19 to 20 (W5 later reached 20 through `line_input_mix_store` instead) with a
branch-opcode semantics anchor rather than a data-arithmetic one — the missing
class of instruction that is the smallest blocker for G3.

## Reproduce

```sh
PYTHONPATH=tools .venv/bin/python tools/condition_profile_study.py local/zen_arm64 \
  > local/condition-profile-study.json
BMC_CORPUS_DIR="$PWD/local" .venv/bin/python -m unittest discover -s tests \
  -p 'test_condition_profile_study.py' -v
```

JSON report stays under ignored `local/`. The tool reuses the existing
`condition_return_study` viewers/patterns (`classify`, `field_anchor`,
`constructor_memory`, `NATIVE_SHA256`); it adds no second convention.
