# bmc0 CORE1 DSP program readback and loader (milestones M1, M2, M5)

2026-11-20, branch `bmc-loader`. Built and tested in emulation on the Mac only.
**Nothing here has run on the instrument; nothing has been flashed.** Goal and milestones:
"Milestones" at the end of this note;
targets and expected bytes: [readback-targets](readback-targets.md).

## What it is

`tools/fantom_core1_dsp_loader.s` is the bounded ROM reader
([fantom-core1-bounded-rom-reader](fantom-core1-bounded-rom-reader.md)) with three more
requests. Same trampoline at `0x6102d2e6` (the stock read helper's entry), same data cells
(latch, pattern, bounce), same ITCM placement at `0x0113d000`; the code reservation grows
from 1 KiB to 2 KiB (1,632 bytes used). The reader's own five requests are unchanged in
behavior: its seven execution tests pass on the loader build (below).

| Request | Stock routine called | Bounds the stub enforces before calling |
|---|---|---|
| READ | `ReadDspProg` `0x0112f74c` | DSP 0..6; word-aligned address; count a multiple of 4, 4..120 per request; address+count <= `0x10000`; calls of at most 24 bytes |
| WRITE | `StackWriteDspProg` `0x0112f582`, then `ReadDspProg` | one chunk of 4..60 bytes, multiple of 4, word-aligned; DSP0 below `0x13e4` (the stock boot program's length), or DSP1/4/5 inside `0x3000..0xc000` (the stock effect placements `0x3020`, `0x4020`, `0x8040`, `0x9040`, `0xa040`); word sum must match; DMA state byte `0x200847f0` and the manager's program lock `0x2008480c` must both be 0 |
| RESTORE | `StackWriteDspProg`, then `ReadDspProg` | DSP0 only: rewrites `0..0x13e4` from the CORE1 image's own DSP0 boot source `0x610849d0` in 60-byte pieces, then compares every word |

Every driver call is word-aligned, a multiple of 4 and under 64 bytes. Both routines then
take their CPU `ldr`/`str` loop over the program aperture (`0x41480000 + 0x100000*dsp`,
MDSP `0x41260000`): no literal-port edge access and no DMA (review 1, claim 5; disassembly
`0x0112f8ea..0x0112f926` and `0x0112f666..0x0112f6a0`). Interrupts are masked around each
driver call only.

**Why StackWriteDspProg.** It is the routine the boot upload uses: boot verify
`0x610010d0` calls manager vtable byte `0x18` at `0x61001118`, which is `0x01135098`
(`movs r2,#1; b.w 0x01131c4e`), `WriteDspProgAllImpl`, which calls `StackWriteDspProg`
per segment at `0x01131cd4`. `WriteDspProgAllImpl` itself is not called: for a whole
program it takes the DMA path (segments of 64 bytes or more) and needs the manager object.
Its checks are kept: `StackWriteDspProg` asserts DSP < 7, even address and count, and DMA
state != 2; the stub checks all of these first, and also refuses while
`WriteDspProgAllImpl`'s exclusion flag `0x2008480c` is set (`0x01131c94..0x01131ca6`).

## Wire format

All requests use the reader's header `F0 41 10 4E 11` and its checksum rule (bytes from
the address field through the checksum sum to 0 mod 128). The address and count fields
are **zero**: the unmodified stock helper returns before any read for a count below 4,
and the ROM diagnostic accepts only 10-byte payloads, so a loader request sent to the
wrong build does nothing (tested on both, below). Payload after the header:

```text
00 00 00 00  00 00 00 00  op  dsp  a3 a2 a1 a0  c1 c0  [WRITE: s7..s0  data nibbles]  sum  F7
op: 52 READ, 57 WRITE, 58 RESTORE; address a = 28 bits in 7-bit groups, high first;
count c = 14 bits; s = 32-bit sum of the data words, 8 nibbles high first; data = 8 nibbles
per 32-bit word (the word as stored: little-endian bytes of the program's stored order)
```

The stock dispatcher copies at most 255 payload bytes (`0x6102d5ce cmp r6,#0x100`), so a
60-byte WRITE (146 payload bytes) fits. Replies are the reader's 75-byte nibble frames:
eight words, `word0 = 0x44 << 24 | op << 16 | chunk << 8 | status`.

| op | word1 | word2..word7 |
|---|---|---|
| READ, one reply per 24 bytes | `dsp<<28 | address` of the chunk | six data words (stored order; unused zero) |
| WRITE | `dsp<<28 | address` | count, sum sent, sum read back (sum decoded on status 12), first differing byte offset or `ffffffff`, `dma_state | lock<<8`, 0 |
| RESTORE | `0x610849d0` (source) | length `0x13e4`, differing words, bytes written, sum read back, `dma_state | lock<<8`, 0 |

Status: 1 complete; 11 rejected request (nothing read or written); 12 chunk sum mismatch
(nothing written); 13 DMA or program lock busy (nothing written); 14 written but the read
back differs. A request with a bad checksum, a byte above `0x7f`, a missing `F7` or nonzero
address/count fields gets no reply at all, as in the reader.

Every operation is idempotent. The marker produced two identical replies per request
([fantom-core1-flash-trial](fantom-core1-flash-trial.md)); if the handler runs twice, a
WRITE writes the same bytes twice and both replies must agree (the client checks).

## Host side

`tools/fantom_core1_dsp_probe.py` builds and decodes the frames (`read_request`,
`write_request`, `restore_request`, `read_plan`, `upload_plan`, `decode`, `read_bytes`)
and has `read`, `write` (reads the window first and refuses unless it equals `--expect`),
`upload` (chunks of 60 bytes, each acknowledged with a matching read-back before the next;
any failure or timeout sends RESTORE; since 2026-11-21 in a safe order: the stock stub
`0b02 00f8 0001` over the first 8 bytes first, then the body from byte 8, the head last, so the
DSP returns at once while its program is rewritten; a SYSTEM-8 study saw a running program with a
backward jump hang until a power cycle when rewritten in place, cited in
[bmc-isa-decoder](bmc-isa-decoder.md); stock bmc0 DSP0 has only forward jumps), `restore` and `stock-read` (unmodified CORE1's own
read service, 4..32 bytes, see the last section) subcommands that talk to the instrument,
plus `image --name <program>`, which writes an `examples/programs/*.bmc` program framed for
DSP0 address 0 (or `stub`, the stock stub alone) and touches no device.
`examples/programs/sine440.bmc` is the sine with its increment from a literal, so its pitch
does not depend on a coefficient our loader cannot set: 18 packets, 440.0024 Hz, and the
same output as `sine.bmc` with coefficient 1 at that value (`tests/test_bmc_programs.py`).

## Framing a program for DSP0

DSP0, DSP2 and MDSP hold **parent** programs at address 0. Their first packet is
`0a02 ff75` (stored `75ff020a`, [readback-targets](readback-targets.md) target 1) and the
DSP0/DSP2 programs end with the stub `0b02 00f8 0001` (all 12 non-MDSP parents do,
[bmc-slot-framing](bmc-slot-framing.md)). The boot programs use **neither `ff71` nor
`ff70`** at entry; `ff71`/`ff70` frame effect slots that a parent calls.
`bmc_framing.wrap_parent(body)` copies the parent framing; `bmc_framing.stored` converts to
the stored words `StackWriteDspProg` copies. For a program replacing DSP0's boot program,
use the parent framing (the loader test does). For an effect-slot program loaded by our own
loader, prefer `ff70` at entry: `SetMuteMode` writes `ff70|mute` with 0 meaning open (cited
in [bmc-slot-framing](bmc-slot-framing.md)), stock lists ship `ff71` and rely on the manager
to open them, and our loader never calls `SetMuteMode`. Both are hypotheses until silicon.

## Tests (emulation)

```sh
BMC_CORPUS_DIR=$PWD/local .venv/bin/python -m unittest tests/test_fantom_core1_dsp_loader.py -v
```

`Ran 24 tests ... OK` (2026-11-20); `Ran 28 tests ... OK` (2026-11-21, with the write-order and probe tests). Unicorn 2.1.4, Cortex-M7 CPU model (the silicon is a
Cortex-M4; Unicorn's M4 model is not used, as in the reader tests). The stock image runs at
its real addresses through the stock SysEx wrapper `0x6102d604`, the dispatcher, the
trampoline, our code, the stock driver routines and the stock packetizer and enqueue. The
program apertures are plain RAM the test fills; the scheduler signal returns at once.
Everything else (literal ports, the DSP DMA, the flash controllers, all other peripherals)
is unmapped, so any access stops the run with an error; ITCM and ERAM are read-only except
the reader's data page. After every request the test requires: SRAM changed only in the
stack, the SysEx scratch object, the reply queue and its word buffer; the reader's data page
unchanged; registers, SP and PRIMASK restored; aperture changes only inside the requested
window.

- **Readback:** DSP0 `0..0x20` returns `75ff020a…800c`, SHA-256 `eedfa425…`; the whole
  `0..0x13e4` in 43 requests hashes to `9ea0a833…`; DSP2 and MDSP return `2c354fe6…` and
  `81733758…` from their own apertures; each requested word is read once and nothing else
  in the aperture is touched. **The test can fail:** one changed aperture byte (`0x16`)
  changes exactly that reply byte and the hash; DSP2's program in DSP0's aperture returns
  DSP2's bytes.
- **bmc1 twin:** the same code with `ReadDspProg` at `0x0112f394` on the bmc1 image returns
  bmc1's DSP0 boot bytes, including a window across byte 952, where bmc0 and bmc1 differ
  (the reply goes to a stand-in packetizer; bmc1 CORE1 is not a patch target).
- **Upload, read back, interpret:** the 14-packet sine, framed for DSP0 (164 bytes, 3 WRITE
  chunks), uploads with status 1 and matching sums; READ returns exactly those bytes, with
  `0x164..0x13e4` still stock; the read-back body, run through `bmc_interp` in the tick
  model for 3,000 ticks, gives the same output as the original bytes, bit for bit, and one
  changed literal byte changes it.
- **Checks:** a bad word sum (12), a non-nibble byte, DSP1 below `0x3000`, DSP2/3/6, DSP0
  past `0x13e4` and a wrong length (11) write nothing; DMA state 1 or 2, or the program
  lock, refuse WRITE and RESTORE (13); a write lost after `StackWriteDspProg` returns is
  reported as 14 with its offset.
- **Abort:** after two of three sine chunks, RESTORE returns status 1, 0 differing words,
  `0x13e4` bytes written, and the aperture hashes to `9ea0a833…` again; a word lost after
  the rewrite is reported (14, 1 word).
- **Wrong build:** READ, WRITE and RESTORE requests on stock CORE1 and on the ROM
  diagnostic produce no reply, no aperture access and no write.
- **Reader unchanged:** the reader's `ExecutionTests` (marker, snapshots, self-test, ROM
  windows, every DMA error and guard path) pass on the loader image.
- **Mutations** (run by hand, 2026-11-20): verify that never compares, READ advancing 4
  bytes too far, RESTORE copying from the wrong source and an unchecked chunk sum each fail
  at least one test.

What the tests cannot show: that the silicon's program RAM behaves like plain memory
(reads return what was written, no wait states or side effects); that the stock driver's
assumptions hold while the DSP runs; that no other core or the manager writes the same
range between our calls; anything about the USB route beyond what the marker proved;
the Cortex-M4's behavior where it differs from the M7 model; task stack headroom (the stub
uses 24 more bytes than the reader at the packetizer call, 40 at `StackWriteDspProg`).

## Hardware assumptions (what on the chip could differ)

1. Program RAM is memory-mapped, word-readable and word-writable by the CPU at the
   apertures, with no side effects, as `StackWriteDspProg`'s CPU loop and the boot verify
   compare assume. If a read of a window faults (for example RAM smaller than the window,
   or a DSP that blocks CPU access while running), CORE1 takes a fault: no reply, and the
   MIDI link may stop until a power cycle.
2. DSP0 program RAM is at least `0x13e4` bytes (boot writes that much). READ allows up to
   `0x10000`; reads beyond what exists are exploration.
3. The DSP keeps executing while we rewrite its program. A half-written program may run for
   some samples: expect noise or silence from that DSP during WRITE. Stopping a DSP safely
   (`SetExeMode`) is not established and is not used.
4. Our calls do not race the stock manager: interrupts are masked during each call, and the
   DMA state and program lock are checked. Another core, or a manager upload that starts
   between two chunks, is not excluded.
5. The CORE1 image's DSP0 boot source at `0x610849d0` is intact at run time (RESTORE copies
   from it). RESTORE compares the result against the same source, so a corrupted source
   would restore corrupted bytes and report success; the host checks the READ hash against
   `9ea0a833…` afterwards.

**If ReadDspProg fails.** It returns nothing. Its error paths (DSP >= 7, odd address or
count, null output) log through the assert helper `0x610018a6` and return without copying.
The stub never passes such arguments (status 11 first), so a READ reply always carries
what the copy loop read. The real failure mode is a bus fault on the aperture read
(assumption 1): no reply at all.

## No persistent storage

Statically: the stub's own stores go to its stack frame and, for the reader's DMA requests
only, to the reader's data cells. On the paths the stub uses, `ReadDspProg` stores only to
the caller's buffer (`0x0112f90a`, `0x0112f918`, `0x0112f91e`), and `StackWriteDspProg`
stores only to the aperture (`0x0112f684`, `0x0112f692`, `0x0112f698`, base
`aperture[dsp] + address` from table `0x0113a954`). Its other stores (DMA state byte, the DMA
list builder `0x0112f290`, the literal-port writer `0x0112f528`) are on the 64-byte-or-more
and halfword-edge paths, which the stub's bounds exclude. The reply goes through the stock
packetizer into the SRAM reply queue. No flash controller, CORE1 image region or boot data
is addressed. Dynamically: in every emulated request those regions are unmapped or read-only
and the SRAM diff stays inside the allowed ranges. And for DSP0 every byte WRITE can reach
is rewritten from the CORE1 image by the boot verify route at each power-on
([readback-targets](readback-targets.md), "What restores the stock state"), so even a
non-volatile program RAM would not keep our bytes there across a boot. DSP1/4/5 slot writes
last until the manager reloads that slot (an effect change) or, if their program RAM is
volatile (not established), a power cycle.

## The stock CORE1 already has a raw program-RAM path

The unmodified bmc0 CORE1 answers command `11` (read) and `12` (write) of the same header
on `0x41100000 + offset` ([host-core1-bridge-followup](host-core1-bridge-followup.md),
"MMIO service boundaries"). DSP0's program window is offset `0x380000`. In emulation
(`StockMmioService` in the test file): `F0 41 10 4E 11 01 60 00 00 00 00 00 20 7F F7` on
the stock image returns a 75-byte reply whose words are DSP0's first 32 stored bytes
(`eedfa425…`), and command `12` at offset `0x380010` writes two words into DSP0's aperture.
So with **stock** CORE1 a DSP0 readback of 32 bytes needs no flash, if the instrument
forwards the request as it forwarded the marker's. Limits: counts above 32 overrun the
helper's 80-byte reply frame (cited, same doc); command `12` has no checks, no lock and no
reply, and whether the instrument forwards it is not shown. The ROM diagnostic and this
loader replace the read helper (command `11`) but leave command `12` in place.

## Build

```sh
.venv/bin/python tools/build_fantom_core1_dsp_loader.py \
  --stock local/fantom-07-core1-marker-v108/restore/FNTM0_UPA.BIN \
  --passphrase-file <the update passphrase file> --output local/<new kit folder>
```

The builder accepts only the pinned stock UPA, checks that the 2 KiB code range lies in
the checked ITCM zero padding and that no scatter record writes or copies from it, and lets
only the helper, the code range and the CRC differ in bmc0 C1A (`patch_c1a`). Output stays
in ignored `local/`.

## Probe build: PEEK, POKE and the single-step probe

Assembled with `--defsym PROBE=1` only; the flash kit and the default build are unchanged.
Design, limits and tests: [bmc-isa-decoder](bmc-isa-decoder.md), "Single-step probe".

## Milestones

The goal (2026-11-20) is to run our own engines on the render DSPs and to load them over the
USB link at run time. Roland's programs need not stay alongside ours. Stock state comes back
by power cycle for the boot-loaded DSPs (shown statically, not on hardware), or by flashing
stock CORE1 back; see [readback-targets](readback-targets.md). Nothing may risk a brick: only
the documented two-stage kit and restore path
([fantom-core1-flash-trial](fantom-core1-flash-trial.md)). None of the milestones has been
attempted on the instrument.

| # | Milestone | Evidence that closes it | What it removes from the missing ISA knowledge | Instrument / approval |
|---|---|---|---|---|
| M1 | Readback proves the path: patched CORE1 calls stock `ReadDspProg` and replies over USB MIDI | reply bytes equal [readback-targets](readback-targets.md) target 1 (DSP0 `0x0..0x20`, SHA-256 `eedfa425…`) and target 2 (MDSP, `81733758…`); a wrong window fails the offline Unicorn test | that program RAM holds the stored words at the predicted aperture (the storage format on silicon) | yes / flash |
| M2 | A known stub uploaded and read back: write the `0b02 00f8 0001` stub (or one changed pool word) into DSP0 with `StackWriteDspProg`, read it back, power-cycle, read stock again | readback equals the uploaded bytes, then equals target 1 after power cycle | write path and restore path on silicon; whether the DSP or the stock manager rewrites the range | yes / flash |
| M3 | A coefficient change heard: change one literal in a resident stock program and capture the predicted gain change ([kernel-audio-abi-study](kernel-audio-abi-study.md) gain probe) | captured gain ratio within a tolerance stated beforehand | literal format and numeric scale on silicon (first silicon numerics) | yes / flash |
| M4 | A minimal oscillator of ours ([original-bmc-filtered-voice](original-bmc-filtered-voice.md), 384 bytes) in DSP0's slot inside the stock entry/exit framing | a captured tone whose frequency and level match the emulator's prediction | entry/return and state initialization (`00f8` continuation) in practice, without decoding them in general | yes / flash |
| M5 | Upload over the USB MIDI link at run time: a CORE1 command that takes chunks (under 64 bytes each, or waiting for DMA state 0) and writes them through `StackWriteDspProg`, on the frame protocol the patched CORE1 already answers ([fantom-core1-bounded-rom-reader](fantom-core1-bounded-rom-reader.md)) | M2's and M4's results reproduced with the program sent from the host, no reflash between programs | none directly; it makes M3/M4 cheap to repeat, which speeds up every ISA experiment | yes / one flash for the loader, then none per program |
| M6 | Larger engines and plugins: more of the instruction set (general ALU decode, `5a`/`b1` families, branches, DRAM-IO) measured on silicon instead of inferred | each new profile admitted with silicon capture beside the native comparison | the rest, one family at a time | yes |

The order follows what each step proves. M1 makes M2 checkable. M2 makes every
write observable. M3 and M4 are the first sound.
