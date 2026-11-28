# How stock programs are entered and left (work item 3)

`tools/bmc_framing.py` catalogues every nonempty segment of every program list that the repo's
`analyze.core_lists` finds (lists of up to 16 segments) plus the ZENOLOGY inventory:
588 segments (ZENOLOGY 177, bmc0 377, bmc1 34). `evidence/bmc-emu/out/framing.csv` has one row per segment:
image, list, segment, DSP, base, capacity, length, source, packets, class, first packet, mute
words in it, number of `00f8`, packets after the last `00f8`, the packet carrying it, the last
packet. A wider scan (lists of up to 64 segments, as the 2026-11-13 census used) is in
`evidence/bmc-emu/out/framing-count64.csv` (2,187 segments). Run: `BMC_CORPUS_DIR=$PWD/local .venv/bin/python -I -c "import sys;sys.path.insert(0,'tools');import bmc_framing;bmc_framing.main()"`
(`bmc_framing.main(64)` for the wider one). Tests: `.venv/bin/python -m unittest tests/test_bmc_framing.py -v` -> `Ran 7 tests OK`.

## The rule

**Exactly one packet follows the packet that carries a segment's last `00f8`.**

- Holds for 574 of 588 segments (2,171 of 2,187 in the wider scan). Every effect segment and
  every stub obeys it.
- Exceptions (pinned in `tests/test_bmc_framing.py`):
  - 12 segments (13 in the wider scan) with no `00f8` at all: eight 198-byte programs
    (`2d08 4050 7052 40a4` ... `001f`, `0001`): four in bmc0's table-2 lists (DSP1/3/4/5,
    0x610a1f58..70), two in bmc1 lists, two in ZENOLOGY lists; two 11,572-byte DSP4 programs
    (bmc0 0x610c2c84, whose list header sits 0x20 bytes before the `CFspDspTest::TestEram`
    string, and bmc1 0x610bf5c4); two 1,748-byte DSP5 segments (bmc0 0x610b48b4, bmc1
    0x610b4550) that end in a store. Table-2 is the diagnostic path (cited: second-series
    review, claims 60-61), so at least those are likely test programs (hypothesis).
  - The two MDSP boot programs (bmc0 0x61086bfc, bmc1 0x610894c8): 79 and 80 `00f8`s, the last
    430 and 438 packets before the end, which is `1705 0050 0082`, `0c02 89df` (not decoded).
  - Wider scan only: one record that does not parse as packets.

The rule is what a one-packet delay slot after a return would produce. It is a regularity of
the files, not a decode of `00f8` ([bmc-tick-model](bmc-tick-model.md): the FDRV output store sits in that slot).

## Classes (588-segment catalogue)

| class | count | entry | exit (packet with last `00f8`, then the last packet) |
|---|---:|---|---|
| stub | 33 | `0b02 00f8` | then `0001`; all 33 are the same six bytes |
| parent (`ff75` in the first packet) | 14 | `0a02 ff75` (8), `3604 ff75 ef75 00d6` (3), ... | `0b02 00f8` then `0001` (12): **parents end with the stub**; 2 MDSP exceptions |
| effect, mute-word entry (`ff71` in the first packet) | 382 | `0a02 ff71` (332) or `ff71` co-issued at control 1-2 | `3d06 00f8 8fe0 cfe2` + `0a02 ff70` (136), `0b02 00f8` + `0a02 ff70` (71), `1d04 00f8 dfe0` + `0a02 ff70` (62), ... |
| effect, plain entry | 147 | loads (`1e05 0fe0 4fe2` 45, ...) | `2d04 0403 4503 00f8` + `1e05 8fe0 cfe2` (38), ... |
| no-return | 12 | see exceptions | - |

The 14 parents are the boot programs (bmc0 DSP0, DSP2, MDSP; bmc1 DSP0-3, MDSP), the table-2
DSP1/3/4/5 programs, bmc1's 22,528-byte DSP5 program and the ZENOLOGY DSP5 routing program.

Every mute-word effect has exactly one `ff71` (first packet) and exactly one later `ff70`
(test-pinned). `SetMuteMode` rewrites the first `ff70`-family word of the entry packet to
`ff70|bool`, opening with 0 and muting with 1 (cited: kernel-audio-abi-study.md); what the
words do on silicon is unknown.

## Framing a program of ours like a stock one

`bmc_framing.wrap(body) = 0a02 ff71 + body + 0b02 00f8 + 0a02 ff70`. Each piece is copied from
stock: the entry packet starts 332 stock effects, the exit pair ends 71. The wrapped gain program
classifies as a mute-word effect with the rule satisfied (test). The interpreter does not
execute the framing packets (they are not among the 92 shapes): the tick model runs the body
only. Two choices for the owner:

- With Roland's lifecycle (a stock slot, `SetMuteMode(false)` on open) keep `ff71`.
- With our own loader, nothing unmutes the slot. Whether to store `ff70` in the entry packet
  instead is a silicon question (experiment E3 in the emulator workspace notes (`notes/bmc-emu/STATUS.md`, outside this repo)).

## Slot placement facts (cited, for the loader design)

- Fantom effect segments use bases 0x4020 (DSP4), 0x8040/0x9040/0xa040 (DSP5), 0x3020 (DSP1),
  capacity 0x1000 or 0x1800 bytes; I/O cells 2000..2010, 20ee..20f1 per segment
  (cited: kernel-audio-abi-study.md).
- dsp4 0x4020 receives only the boot stub at list level; dsp5 0x8040/0x9040/0xa040 carry a stub
  and packet segments (cited: first-series review, claim 20).
- The routing parent calls a slot with `00a0`/`00a2` whose pool word is the slot's halfword
  address (hypothesis, cited: parent-control-and-nested-organ-study.md). A stub in a slot is
  therefore "return at once, one NOP in the delay slot": an empty effect.
