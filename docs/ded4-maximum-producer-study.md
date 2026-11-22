# ded4 / maximum producer and the short 5d52 add: two-channel provenance

2026-11-19. This pass resolves the *producer half* of
[queue item 2](research-queue.md) for the three negative-literal classes
(GASSPH, GASSDLY, GAMPSIM) but leaves `5d52` **two-candidate**: no DSP
source/port discriminant lands, so both native `+(-.25)` adds stay in the
machine-readable inventory and the executable subset stays at **20 exact
profiles**. The standalone `9450`-consumer binding
([max-control-consumer-study](max-control-consumer-study.md)) is L/R-channel
independent here: `9450`, `ded4`, `d550`/`d554` and `1c90` sit in the
`5a`/`b1` (and neighbour `4b`/`62`/`5c`) unresolved operation families, so
their exact instruction semantics remain off-limits to direct decode.

Native desktop SHA-256 is `b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`
(`tools/ded4_maximum_producer_study.py`, pinned by `NATIVE_SHA256`). Fantom
CORE1 is untouched this pass. Everything below is static Capstone analysis of the
pinned corpus; no BMC hardware and no native execution was needed or claimed.

## What the two channel chains actually are

Each class callback contains **exactly one** `fmov <reg>, #-0.25000000`
definition and **exactly two** `FADD` instructions that consume that register.
`tools/ded4_maximum_producer_study.whole_callback_negative_adds()` scans the
entire recovered callback (not just the neighbourhood) to prove there is no
third `-.25` add, so the single short `5d52` pool literal `a400` must be the
operand of **one of the two surviving adds** — never a third site.

| Class | `-.25` def | Add candidate 1 (chain source) | Add candidate 2 (chain source) |
|---|---|---|---|
| GASSPH | `14a62c` d16 | `14a630` (d4) | `14a680` (d3) |
| GASSDLY | `2fa1b0` d7 | `2fa1b4` (d3) | `2fa200` (d2) |
| GAMPSIM | `324f84` d18 | `324f88` (d4) | `324fe8` (d3) |

The parenthesized registers are the pre-clip chain sources, not the add operands
(both GASSPH adds are `fadd d6, d6, d16`).

**Not reproduced:** reading the two chains as the two **stereo channels** that
recombine downstream. The instructions exist, but no command here traces the
dataflow to the channels; the tool does not check it. The chains are **not**
distinguishable by downstream consumption. Each chain evaluates
the identical curve on its own channel's pre-clipped port value:

```text
clipped   = clip(channel, -1, 1)
magnitude = clipped >= 0 ? clipped : -clipped
biased    = magnitude + (-.25)
floor     = max(biased, 0)
gain      = 1.75 - floor
```
then multiplies the gain back into the (clipped) channel value. In GASSPH the
two results even recombine downstream (`fadd d4, d4, d6` at `14a778`; for
GASSDLY `fadd d2, d3, d2` at `2fa2b8` mixes the two chain results before a
store). Both chains therefore feed a live gain curve — neither is a dead or
redundant add that could be excluded on shape.

The two chains use distinct native source registers (`d4`/`d3`, `d3`/`d2`,
`d4`/`d3`) and are interleaved by the compiler, so native register numbering
and instruction order are not evidence of which channel `5d52` addresses.

## The DSP packet neighbourhood (per class)

The `5d52` short packet is `2e07`, family `(1,1,4)`, controls
`1e50,5d52,3fe4` (or `0e10,5d52,3fe4`), pool `3c00,a400,<resource>`;
`a400 = -.25` at the short-literal field. The `5d52` word decodes under the
established short field map as `I5 = I5 + literal(-.25)` (dest/src port 5,
six-bit literal reference to the pool `a400`).

Its earlier `5a`/`b1`-family predecessor **also** carries a pool `a400 = -.25`,
and the exact `-.25` decode is shared by both native adds (single definition).
The neighbourhood headers are all unresolvable by `header_study.families()`:

| Class | 5d52 packet | Earlier literal packet (header, ctrl) | ded4/9450 producer (header) | d550/d554 tail (header) |
|---|---|---|---|---|
| GASSPH | `25c` `2e07` | `236` `5a08` ctrl `0422 7587 1c90 cedc` pool `a400 0510 a600` | `246` `b10b` (`75e4 65a7 9450 ded4 8fe2`) | `26a` `4b09` (`75d2 2442 d554 1fe6`) |
| GASSDLY | `240` `2e07` | `21c` `5a09` ctrl `0422 75e5 1c90 cedc` pool `a400 0510 a636 9fbe` | `22e` `6209` (`6fe4 9450 ded4 8fe2`) | `24e` `6207` (`2442 d550 fedf 1fe2`) |
| GAMPSIM | `2a4` `2e07` | `27e` `b108` ctrl `5547 2487 0d90 cedc bfe2` pool `a400 000a` | `28e` `be0b` (`7526 8410 ded4 dfe2 afe4`) | `2b2` `5c07` (`0580 3443 d550 2fe2`) |

Both `ded4` and `d550`/`d554` survive verification, and `9450` is present in the
ded4 producer packet for GASSPH and GASSDLY (GAMPSIM uses `0d90` in the earlier
packet, as the negative study already records). What each individual operation
word computes is **not** decoded here: `5a`/`b1` (and `4b`/`62`/`5c`) are
unresolved operation families, so `ded4`, `9450`/`0d90`, `d550`/`d554` and
`1c90` are structurally placed producers, not admitted instructions.

## The binding conclusion

`5d52 = I5 += -.25` is unambiguously **one** of the two native adds per class
(a whole-callback scan leaves exactly two sites and one shared constant). The
two candidate hypotheses are:

- (H-a) `5d52` adds to **chain B** (d3/d2) while the earlier `5a`/`b1`-family
  `a400` is the other channel's bias add (`ded4` produces the later path).
- (H-b) `5d52` adds to **chain A** (d4/d3); the earlier `a400` is either the
  other channel's add or a different, non-add literal.

Native register numbering/order and the identical downstream gain consumption do
not select between them. The channel inputs are themselves pre-mixed (`fmadd`/
`fmul` across the two channels before the clip/magnitude step, e.g. GASSPH
`fmadd d4, d3, d2, d4` before chain A clips d4), so a source-port cell
discriminant is not recoverable without the missing `ded4`/`9450`/`d550`/`d554`
instruction semantics. **Both add addresses therefore remain explicit
candidates**, exactly as the negative study already said (`unique_short_add_binding_verified
= False` per context), and no new profile is admitted.

## Deliverables and reproduction

- `tools/ded4_maximum_producer_study.py` reproduces the trace from the pinned
  corpus deterministically, reusing `negative_short_add_study.checked_chain`
  (the 8,430-cutpoint native reference still stands) and asserting the native
  digest. Emits JSON under ignored `local/`.
- `tests/test_ded4_maximum_producer_study.py` pins the two candidate addresses,
  the single shared `-.25` definition, the two-add whole-callback bound, the
  `ded4`/`9450`/`d550`/`d554` neighbourhood and GAMPSIM's `0d90` exception.

```sh
PYTHONPATH=local/fantom-python:tools BMC_CORPUS_DIR="$PWD/local" \
  .venv/bin/python tools/ded4_maximum_producer_study.py \
  --out local/ded4-max-study.json
BMC_CORPUS_DIR="$PWD/local" PYTHONPATH=tools:tests \
  .venv/bin/python -m unittest discover -s tests \
  -p 'test_ded4_maximum_producer_study.py' -v
```

Pinned corpus digests and linting are unchanged. Other BMC cores/firmware and the
`5e09` unresolved-header Fantom context remain outside this pass. `5d52` is
still not bound to a unique add; the emulator decode surface note in
`fragment-emulator.md` is therefore not changed by this study, which admits no
profile (the 20th profile is W5's LINEDRIVE slice).
