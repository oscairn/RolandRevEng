# `5a`/`b1` packet-header operation families (and `5d`/`7d` relatives)

2026-11-19. This is the **scan side** of queue item 2 ("establish the earlier
`5a`/`b1` operation families"). It catalogues the packet-header families that
surround the short `5d52` add candidates in the pinned corpus (ZENOLOGY arm64
render programs + Fantom bmc0/bmc1 CORE1). It does **not** resolve the
`ded4`/maximum-producer or `5d52` bindings (a sibling work package owns those);
it inventories the family decode surface so that binding work can proceed.

**Bottom line: no exact DSP sequence profile is admitted.** `header_study.families()`
returns *unresolved* for every header in the `5a`/`b1`/`5d`/`7d` range; this pass
recovers operand references where the ordinary six-bit reference scheme fits,
marks everything else unresolved, and catalogues the family/class/image surface.
The subset of 20 exact DSP sequence profiles is unchanged.

Pinned artifacts: ZENOLOGY arm64 SHA-256
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`; Fantom
bmc0 CORE1 `6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154`;
bmc1 CORE1 `c8d150b9cfe13d8e091ed5f3d79786d084bdb7a6ae6d360582f32d5d223268bd`.
`tools/op_family_5a_b1_study.py` writes ignored `local/op-family-5a-b1-study.json`,
which holds every number below; its stdout prints only a summary.

## Scope and method

`5a*`/`b1*` here name the **packet header words** `0x5aXX`/`0xb1XX` of the
*earlier* packets identified in [negative-short-add-study.md](negative-short-add-study.md)
(e.g. GASSPH `5a08`, GAMPSIM `b108`). Every observed header with top byte in
`{0x5a, 0xb1, 0x5d, 0x7d}` is scanned across:

- the primary render segment of every paired SIM class (`parse.program`);
- every list segment in the Fantom cores `b0c1a.bin`/`b1c1a.bin`
  (`analyze.core_lists` + `emulator_target_study.segment_stream`).

For each family header the tool records the structural form (`short`: header
bit 15 clear; `long`: bit 15 set), the `command_count`, the decoder state
(`unresolved` for all), per-class and per-image placement counts, and — per
control word — the operand-reference binding recovered by `header_study.reference`
(the low-six-bit code selects `LITERAL_WIDTH[code>>4]` bytes at pool offset
`code&15`, or a register index when width 0). A control in the established
`fe0..fee` indexed-transfer window is `transfer`; a low-six reference that
falls outside the common pool is `unresolved`.

The low-six-bit references are **operand references**, not recovered
source-register semantics for any arithmetic.

## Family inventory

19 distinct family headers appear across the scanned corpus: 7 `short`-form
(the `5a*` and `5d*` set) and 12 `long`-form (the `b1*` set). All are
**unresolved** by `header_study.families()`.

| Header | Form | Count | Pool | ZENOLOGY classes (placements) | ZENOLOGY / bmc0 / bmc1 placements | Slot bindings |
|---|---|---|---|---|---|---|
| `5a05` | short | 4 | 0 | STEPFIL 3, SUPFIL 3 | 6 / 24 / 0 | 2 register, 2 unresolved |
| `5a08` | short | 4 | 6 | GASSPH 1 | 1 / 9 / 0 | literal · register · literal · unresolved (`cedc`) |
| `5a09` | short | 4 | 8 | GASSDLY 1 | 1 / 4 / 0 | literal · literal · literal · unresolved (`cedc`) |
| `5a0d` | short | 4 | 16 | — | 0 / 2 / 4 | 4 width-4 literals at pool 0,4,8,12 |
| `5d05` | short | 4 | 0 | PHONO 1 | 1 / 0 / 0 | 2 register, 2 unresolved |
| `5d06` | short | 4 | 2 | — | 0 / 0 / 12 | register · register · literal · unresolved |
| `5d08` | short | 4 | 6 | — | 0 / 15 / 15 | 4 literals (incl. width-4 over the pool) |
| `b106` | long | 5 | 0 | EPAMPSIM_CD11C 1 | 1 / 4 / 0 | 3 register, 2 unresolved |
| `b108` | long | 5 | 4 | EPAMPSIM 1, EPAMPSIMPH 1, GAMPSIM 1 | 3 / 21 / 0 | literal/register/literal/unresolved/… (varies by class) |
| `b109` | long | 5 | 6 | — | 0 / 9 / 0 | mixed literal/register/transfer/unresolved |
| `b10a` | long | 5 | 8 | ROTARY3 2 | 2 / 27 / 0 | literals + register + 2 transfer (`8fe0` etc.) |
| `b10b` | long | 5 | 10 | GASSPH 1, JDMLT_B 1, ROTARY3 2 | 4 / 24 / 0 | 5 literals (GASSPH) or with `ded4` slot |
| `b149` | long | 6 | 4 | FDRV 4, PHONO 2 | 6 / 20 / 0 | register·register·literal·literal·literal·unresolved (order varies) |
| `b14c` | long | 6 | 10 | — | 0 / 5 / 0 | literal · register · register · literal · 2 transfer |
| `b14d` | long | 6 | 12 | VSODDSAW 1 | 1 / 9 / 0 | 5 literals + transfer (`8fe4`) |
| `b18c` | long | 7 | 8 | SUPFIL 1 | 1 / 4 / 0 | literal · register · register · unresolved · literal · transfer · literal |
| `b18d` | long | 7 | 10 | JDMLT_B 1 | 1 / 0 / 0 | literal · register · literal · register · 3 transfer |
| `b190` | long | 7 | 16 | `SIM_CHO_JU106` 1, `SIM_MFX_CHO_JU106` 1 | 2 / 6 / 1 | literals at 0,4,8,12 + 3 transfers |
| `b1d1` | long | 8 | 16 | — | 0 / 7 / 14 | 4 width-4 literals (as `5a0d`) + 4 register |

"Count" is the base-operation word count (`command_count`). "Pool" is the
common-payload byte count. Placements count packet occurrences
(`families[*].classes` and `families[*].placements` in the JSON report); repeated
bank/relocated segments are not independent algorithms. Table regenerated from the
tool's output on 2026-11-19 after review found the earlier placement column
disagreed with it in 14 of 19 rows. The "Slot bindings" column is a prose summary of
`families[*].binding_patterns` and was not regenerated.

## The shared `a400 = -0.25` earlier selection

The *earlier* 5a/b1 packets and the short `5d52` add candidate share the same
`a400 = -0.25` width-2 literal value. In the preceding magnitude/bias packets:

| Class | Earlier packet | Control | Reference | Pool literal |
|---|---|---|---|---|
| GASSPH | `5a08` @ `236` | `1c90` | w2 @ pool offset 0 | `a400` = −0.25 |
| GASSDLY | `5a09` @ `21c` | `1c90` | w2 @ pool offset 0 | `a400` = −0.25 |
| GAMPSIM | `b108` @ `27e` | `0d90` | w2 @ pool offset 0 | `a400` = −0.25 |

By contrast the short `5d52` candidate (its own packet pool `3c00 a400 <resource>`,
family `(1,1,4)`) selects `a400` at **pool offset 2** (control low-six `0x12`).
So the earlier packets reference the same literal at a different pool offset,
via different controls (`1c90`/`0d90`). This is structural consistency with the
native `−.25` constant of the separately verified short-add chains
(`tools/negative_short_add_study.py`, native constants at `0x14a62c`,
`0x324f84`, `0x2fa1b0`), and a **matching-literal catalog entry**, not an
independent packet-to-native comparison. A matching constant alone cannot
select an opcode: the same literal is available to several packets.

The `cedc` (in `5a08`/`5a09`) and `ded4`/`9450` (in `b108`/`b10b`) control
slots remain **unresolved** — their references fall outside the common pool or
are structurally different. Those side effects are exactly what the sibling
`ded4`/maximum `5d52` study owns.

## `5d40`/`7d40` relational masked controls

The short-add control-base relatives (the family containing `5d52`) occur as:

| Base control family | zenology render | bmc0 CORE1 | bmc1 CORE1 |
|---|---|---|---:|
| `5d40` | 39 | 267 | 47 |
| `7d40` | 0 | 4 | 3 |

These are the already-catalogued short-add masked controls
(`tools/short_add_context_study.py`). There is **no `7d*` packet-header family**
in the scanned corpus; the `7d40` words are controls only, and only on the
Fantom cores. No `5d`/`7d` header resolves through `families()` either.

## Counts per binding class

Across all 19 family headers, the recovered per-slot operand bindings are
(`op-family-5a-b1-study.json:binding_class_counts`, includes all placements):
691 literal references, 358 register references, 185 transfer (`fe0..fee`)
references, and 136 unresolved slots. These are catalogued operand references;
they do not assign arithmetic semantics to the family.

## Explicit limits

- **No new exact DSP sequence profile is admitted** (`new_profiles_admitted:
  false`). The 20-profile subset is unchanged.
- `header_study.families()` returns *unresolved* for every header here; the
  `short`/`long` labels are the **header word-form** bit, not a decoded
  operation family.
- The same header can carry different operand-binding patterns across classes
  (e.g. `b108` differs between GAMPSIM and EPAMPSIM/EPAMPSIMPH; `b10b` differs
  with a `ded4` slot). So the family is not a single fixed macro.
- The `5a`/`b1` families span **two Fantom cores and multiple DSPs**, so they
  are structural families, but repeated/relocated segments are not independent
  algorithms. The crossmodel device images (jupiter-x, juno-x, …) were not
  separately parsed here.
- Fantom-only headers (`5a0d`, `5d06`, `5d08`, `b109`, `b14c`, `b1d1`) carry no
  ZENOLOGY render class and are catalogued without a desktop native anchor.
- Native anchors for the `−.25` magnitude/bias come from the separated
  short-add studies; this inventory performs no new native comparison.

## What remains

- The sibling `ded4`/maximum-producer study must resolve `ded4`, `9450`, and
  the `cedc` family side effects, and bind short `5d52` to one concrete add.
- Independently prove, per earlier packet, which clipped/magnitude path each
  `a400` reference feeds (source/destination port identity) — a matching literal
  does not do that.
- Assign operand layouts to the still-unresolved slots (the 136 unresolved
  bindings above), which is the barrier to admitting any new exact profile.
- Resolve the crossmodel-family breadth and the hardware/silicon
  interpretation of any candidate layout.

## Reproduce

```sh
BMC_CORPUS_DIR="$PWD/local" PYTHONPATH=tools .venv/bin/python tools/op_family_5a_b1_study.py --output local/op-family-5a-b1-study.json
BMC_CORPUS_DIR="$PWD/local" .venv/bin/python -m unittest discover -s tests -p 'test_op_family_5a_b1_study.py' -v
```

JSON report stays under ignored `local/`; no vendor code is repackaged.
