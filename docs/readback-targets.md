# Program-RAM readback targets (plan step S2) and a first home for our own program

Static analysis of the pinned bmc0 CORE1 payload (b0c1a, SHA-256
`6d95449a…5263154`) and of the two decrypted CORE0 images. Nothing here has run on
the instrument. It answers three questions:

1. what each DSP's program RAM holds after boot, and after a tone or effect is
   selected, as far as the bytes can say;
2. which readback gives a known answer, with the expected bytes and their SHA-256;
3. for the owner's goal (our own programs, loaded over USB at run time; Roland's
   programs need not stay): which DSP is the best first home, what must hold for an
   upload to stick, and what puts the stock state back.

## The two reviews disagreed; review 2 is right for S2

Review 1 proposed dsp4 `0x4020` as a target holding only the boot stub
`0b02 00f8 0001`. Review 2 said boot uploads only DSP0, DSP2 and MDSP. The bytes
side with review 2:

- The boot verify routine `0x610010d0` loads its list pointers from its literal pool
  (`0x610014d4/d8/dc` = `0x61085dc4/dd4/de4`). It uploads those lists through manager
  vtable slot `0x18` for DSP0, DSP2 and index 6 (MDSP) only. Then it calls
  `GetDspProgAdrs` (veneer `0x61076a82`, `bl` at `0x61001194`) and compares aperture
  words with the stored source words (`ldr`/`ldr`/`cmp` loop at `0x61001200`).
  Command: the `Core1(...).disasm(0x610010d0, 0x260)` listing from `tools/core1.py`.
- The dsp4 stub segment is in list `0x610a1f18`. That list belongs to the second
  table, which the boot route never uploads
  ([core1-lookalike-consumers-study](core1-lookalike-consumers-study.md)).
  "Stub-only" is a list-level fact. The list-header DSP byte does not choose the
  target either: the runtime manager does
  ([program-slot-census-study](program-slot-census-study.md), cross-branch caveat).
- So **after boot, dsp4 `0x4020` holds nothing any stock code is known to have
  written.** After an effect is selected it may hold that effect's packets. Neither
  state gives a known answer. Reading it is exploration, not a pass/fail check.

## What each DSP holds (bmc0)

| DSP | Right after boot | After a tone/effect is selected |
|---|---|---|
| DSP0 `0x41480000` | boot program, `0x13e4` bytes at address 0, from `0x610849d0`; compared by VerifyProg | unchanged at addresses `0..0x1f` by any framed list (the only lists below `0x20` are the three boot lists). Runtime literal writes may patch pool words; which DSP they target is not established. |
| DSP2 `0x41680000` | boot program, `0xce6` bytes at 0, from `0x61085ee4`; compared | as DSP0 |
| MDSP `0x41260000` | boot program, `0xc956` bytes at 0, from `0x61086bfc`; compared | as DSP0 |
| DSP1, DSP3 | not written by boot | lists exist (DSP1 18, DSP3 2 framed lists). Whether ordinary operation loads them is not shown. |
| DSP4, DSP5 | not written by boot | stock effect placements (descriptors `610a1674` on DSP4 and `610a16bc` on DSP5, [kernel-audio-abi-study](kernel-audio-abi-study.md)); DSP5 has 77 framed lists. Contents depend on the effect. |

Command for the list facts and the expected answers below:

```sh
BMC_CORPUS_DIR=$PWD/local .venv/bin/python tools/readback_targets.py local/b0c1a.bin \
  --core0 local/fantom-live-recovery/bmc0_MI078_C0A.decrypted.bin \
          local/fantom-live-recovery/bmc1_MI078_C0A.decrypted.bin
```

It printed `"lists_writing_below_0x20": ["0x61085dc4", "0x61085dd4", "0x61085de4"]`,
each target's list, base, length and source as in the table above, and the hashes
below. `tests/test_readback_targets.py` pins them. It also has cases that fail if a
list pointer is shifted, if two windows were equal (a misrouted aperture would
pass), or if the CORE0 search cannot find bytes that are present.

**CORE0 does not carry these programs.** Neither decrypted CORE0 image
(`2233c991…`, `b8fc3383…`) contains the first 64 stored bytes of any of the three
boot programs, or CORE1's seven-word aperture table (`"boot_program_prefix_offsets"`
all `-1`, `"aperture_table_offset": -1` in the run above). This is a bounded
negative: it looked for a prefix and a table, and it does not prove CORE0 never
writes a DSP.

## Recommended readback targets, in order

All of them are word-aligned and under 64 bytes. `ReadDspProg` (`0x0112f74c`) then
takes its CPU copy path: no literal-port edge read and no DMA. Command:
`.venv/bin/python tools/program_read_study.py local/b0c1a.bin --dsp 0 --address 0 --count 60`
printed `"steps": [{"kind": "cpu_copy", "source": 0, "source_read_bytes": 60, "words_returned": 15}]`
with aperture `1095237632` (`0x41480000`). For `--dsp 6` it printed the same with
`1093009408` (`0x41260000`).

The expected bytes are the **stored** bytes from the image. These are the LE32 storage
words that `StackWriteDspProg` copies unchanged and that VerifyProg compares with a
CPU read. They are not the logical big-endian packet stream. Logical halfword `h`
sits at stored bytes `h^2 .. (h^2)+1`.

1. **DSP0, address `0x0`, count `0x20`** (the primary known answer):
   `75ff020a01001f00020b01000100fd00f02f030c020b8ea5020c0240020c800c`,
   SHA-256 `eedfa425088a6d6c582ef49c019ccec8f77e73762e7c7bb01ac1e350ce66ed97`.
   One pool (literal) halfword is inside it: logical `0x14` = `a58e`, stored bytes
   `0x16..0x17`. A mismatch confined to those two bytes would point at a runtime
   literal write, not a wrong upload path.
2. **MDSP (index 6), address `0x0`, count `0x20`**:
   `75ff020a01001f005a9f020a629c0319031a5baf8140a2acc240020be06f030c`,
   SHA-256 `81733758ccd94c2ae2c786ef5355e7e56ec7af46e8ad5b95ee89096f4edbc6e2`.
   It has no pool halfword. Its bytes differ from DSP0's from byte 8 on, so this
   also tests that the aperture choice works.
3. **DSP2, address `0x0`, count `0x20`**:
   `75ff020a01001f00020b01000100fd009e2d020c0240041d4ea4f06f800c020c`,
   SHA-256 `2c354fe61741742a41e861eba44bc0aa46303314fe42920614e10f816c2aa3d3`
   (pool halfword logical `0x1a`, stored bytes `0x18..0x19`). Its first 16 bytes
   equal DSP0's. Bytes `0x10..0x1f` tell them apart.
4. Extended windows, count `0x3c`. Bytes `0x20..0x3b` are inside the range that
   `0x20`-based runtime lists could write if a manager aimed one at these DSPs:
   - DSP0 `052d69dc3a0bc5cb4e87022cd3674f6b073feeb245a39fefef2da42cc73193d2`
   - DSP2 `b7f620f7905a4ab3485ea227574efe852c537ba0ce7f2d4894a33dd07c47a178`
   - MDSP `36b7cdcf971d65590ca9fdc0eee696b649b943cb53b9028fedd5ae46ffa4b5d1`
5. A whole-program readback in chunks of up to 60 bytes, word-aligned part only.
   The SHA-256 over the stored bytes:
   - DSP0 `0..0x13e4`: `9ea0a83380af78bdc3ea0833c757f2e2acabd850623c6d858e0761ea35f1d4a6`
   - DSP2 `0..0xce4`: `9d2db060b424930d4babe2412e34686dd8afa5ed60df9887a633cbf3a0540dec`
   - MDSP `0..0xc954`: `a77d33fc91253de0dc40e9af162d9ade9f0b9970a2cba8cea8b9eb3433049aef`

   Differences only in pool halfwords show which literals the stock firmware changes
   at run time. That is useful for B2.
6. Exploration only, with no known answer: dsp4 `0x4020` (the stub would read as
   stored `f800020b` plus a half-word edge) and dsp5 `0x8040`. Read them before and
   after selecting an effect.

**One answer (2026-11-20, bmc-loader):** the readback target is **DSP0, address 0**,
count `0x20` first, then `0x3c`, then the whole program. The emulator workspace's
experiment E2 named dsp4 `0x4020`; it now names DSP0 too. Its `predictions.readback()`
recomputes the targets 1-5 hashes above by another route (the logical segment stream
from `analyze.core_lists`, swapped back to stored words) and prints the same values.
The readback stub ([dsp-loader](fantom-core1-dsp-loader.md)) is tested against these
bytes.

## A first home for our own program

The owner's direction is that Roland's engines need not coexist. A DSP running a stock
program is something to displace, not an obstacle.

**Recommendation: DSP0 first (DSP2 as the alternative). Leave MDSP alone at first.
Use DSP4/DSP5 later.**

- DSP0 and DSP2 hold boot-loaded programs whose bytes are known (targets 1 and 3).
  The same window is the check before and after our upload: stock bytes before,
  ours after, stock again after a power cycle (below).
- No framed list other than the boot list writes DSP0 below `0x20`. Only the boot
  route uploads a whole DSP0 program. So an upload there is overwritten by stock
  code only if the runtime literal writes or a manager-targeted `0x20`-based list
  reaches it. Neither has been shown to happen. Readback while notes play will show
  it (target 5).
- MDSP is the system DSP. That it carries the output mix is a hypothesis, not shown
  here. If it does, displacing it could silence everything, including our output.
  So it comes last.
- DSP4/DSP5 carry the stock effects that the manager reloads when an effect changes.
  An upload there lasts only until the next effect change, unless the stock manager
  is kept away from it.
- Which of DSP0 and DSP2 the stock voice engine drives harder is not known
  statically. The readback under note-on decides it.

**What must hold for our upload to stick:**

1. No stock code rewrites the range after we write it. For DSP0, DSP2 and MDSP this
   holds for every framed list below `0x20`. Literal writes and manager-chosen
   targets remain open, as above.
2. The DSP does not run a half-written program. `SetExeMode` packs event, mode and
   argument per DSP, but a safe stop/start sequence is not established
   ([loader map](BMC%20DSP%20packet%20and%20loader%20map.md) §6).
3. Uploads of 64 bytes or more go through the DMA state byte `0x200847f0`. Write in
   chunks under 64 bytes, or wait for state 0
   ([program-read-path-study](program-read-path-study.md) for the read side; the
   write side is `StackWriteDspProg` `0x0112f582`).
4. Our program needs a valid entry and exit. Empty stock slots get the
   `0b02 00f8 0001` stub. The `00f8` saved-continuation semantics are still the
   smallest open blocker ([call-return-contract-study](call-return-contract-study.md)).
5. The DSP's output must reach the converter. For DSP0 that is the stock routing,
   provided MDSP stays stock. This is a hypothesis.

## What restores the stock state

- **DSP0, DSP2 and MDSP: shown statically, not yet on hardware.** On every boot the
  verify routine uploads all three from the CORE1 image. The only condition is that
  their manager cells are non-null (`cbz r0` at `0x61001112`). It does not check what
  the RAM held before. It then compares every word and logs a mismatch count
  (`DSP%c VerifyProg() = `), with no retry. So a power cycle rewrites these programs
  in full, whatever we left there. Bytes past the stock length are not rewritten,
  but the stock program never reaches them.
  - Condition: CORE1 must still be stock, or a patch that keeps this boot route.
  - The link from the reset entry to the boot task's caller (`0x11004d6`) is not
    fully traced
    ([core1-boot-entry-chain-study](core1-boot-entry-chain-study.md)).
- **DSP1, DSP3, DSP4, DSP5: still an assumption.** Boot does not write them. Stock
  behavior returns once the stock manager loads its effect there. That a leftover
  program of ours cannot run before then rests on two unproven points: that program
  RAM is volatile, and that the manager writes a placement before it starts that
  DSP. Neither is established from the bytes.
- **Where the stock programs live:** inside the CORE1 image, which is flashed and then
  copied at boot. They are not in CORE0 (see the search above). An upload over USB
  writes aperture RAM only, by construction. Whether any stock code ever writes
  program content back to flash was not searched.
- **A flashed CORE1 patch persists.** Putting stock CORE1 back takes the documented
  restore flash, not a power cycle ([fantom-core1-flash-trial](fantom-core1-flash-trial.md)).

## Not established

- Whether runtime literal writes target DSP0, DSP2 or MDSP.
- Whether DSP1 or DSP3 run anything in ordinary operation.
- Whether program RAM is volatile.
- Whether the DSP modifies its own program RAM.
- Everything on silicon: no readback has run.
