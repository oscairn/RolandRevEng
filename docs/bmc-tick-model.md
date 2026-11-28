# Per-sample tick model (work item 1)

What one sample period does, as far as the plug-in's native DSP model and the firmware
show. Every statement carries its evidence class:

- **native-run**: the plug-in's own code was executed on this Mac by `tests/test_bmc_tick.py`
  and the Python model (`tools/bmc_tick.py`) agreed bit for bit, every frame, for 4,096 frames;
- **disasm**: read from the pinned `zen_arm64` disassembly (addresses given), not executed;
- **cited**: from a repo doc, not re-derived here;
- **unknown**.

This is the plug-in's model of the chip. Nothing here was observed on silicon.

## The frame loop (one host sample frame)

`CBMCSoundEngineMuseMaster::Rendering` (0x1f42d0) runs this per frame (disasm, 0x1f45b8..0x1f4654):

1. `CBMCEnvSet::SendSync4()`, `SendSync5()`: coefficient envelopes step (cited:
   coefficient-envelope-and-completion-study.md).
2. `CBMCSysRoutingMuseMaster::SendSyncDirectDSP45(in, nch, frame)` (0x32649c):
   1. `CBMCMxm::VProcSync` (0x2a8b4, through the Mxm vtable slot 0 at 0x9cf900):
      the mix bank and the out bank swap, the new mix bank's read flags clear (native-run).
   2. `CEfctPrm::VProcSync(float**)` (0x166278): **DSP4 first, then DSP5** (native-run;
      the `dsp5_first` policy differs).
3. `CDSPWait::VProcSync` (disasm, not modelled).
4. Host output = `CBMCMxm::RdOutSide(0)`, `RdOutSide(1)`, converted to float (disasm 0x1f45f8..0x1f4620).
5. `CBMCDspRes::IncBasePointer` (0x36dba8): seven 23-bit counters +1 (disasm). Their use is unknown;
   they are not the ring origins (cited: line-state-and-history-study.md).

## One DSP's tick: `CSimDSP4_Core::VProcSync` (0x16c050 float, 0x16c2e4 double)

All native-run:

1. Copy input frame `in[ch][frame]` (float -> double) into a temporary array.
2. Call the routing object (core+0x230, vtable +0x20) with the input pointers and a null
   output pointer. In the plug-in this is `CSimDSP4Routing::VSubProc` (0x413d0), the native port of
   the DSP4 routing base program; the effects run inside it (see "Effects inside the routing").
3. `DramioProc` (0x16c1e8):
   - write records (core+0x238..0x240, 32 bytes: +8 drm index, +0x18 DRAM address):
     `DRAM[(addr - O_dram) & 0x3fffff] = drm_other[index]`;
   - read records (core+0x250..0x258, 24 bytes: +0x10 DRAM address, +0x14 drm index):
     `drm_other[index] = DRAM[(addr - O_dram) & 0x3fffff]`;
   - mute records (core+0x268..): `DramioMute(i)` in reverse order (not modelled; none set).
   `drm_other` is the buffer at drm+0x20, the one the program is **not** using this tick.
4. Slot 0 of the four memory objects, in this order. These are the "four per-sample memory calls":

| core field | object (global +) | slot 0 | what it is |
|---|---|---|---|
| +0x10 | ring, 2048 doubles (g+0x40) | 0x2ac570: `origin = (origin+1) & 0x7ff` | tag-0 data: delay lines and filter state of the effects |
| +0x18 | ring, 2048 doubles (g+0x48) | 0x2ac570 (same) | tag-2 cells: the shared routing cells between routing and effects |
| +0x20 | ring, 0x400000 doubles (g+0x60) | 0x2ac5a0: `origin = (origin+1) & 0x3fffff` | DRAM: long delays, only reached through DRAM-IO records |
| +0x28 | `CBMCDrm` (g+0x68) | 0x2ac55c: swap the pointers at +0x18/+0x20 | the DRAM-IO exchange window (tag 4), double-buffered |

`CSimDSP5_Core::VProcSync()` (0x29260c) is the same without inputs and **without the DRAM
step**: the DRAM ring object at core+0x20 is the same global (g+0x60) for both DSPs
(constructors 0x16bb04 and 0x2920d4, disasm), and only DSP4 steps it (native-run; the
`dsp5_steps_dram` policy differs). DSP5 uses its own rings (g+0x50, g+0x58) and `CBMCDrm` (g+0x70).

`GetMemoryAdrs(enum, index)` (0x16c3ec, disasm) confirms the address forms: enum 0 and 1
return `ring + ((index - origin) & 0x7ff)` for tag 0 and tag 2; enum 2 returns
`drm_current + index` (no mask); enum 5 returns core+0x38's array + index; enums 3 and 4 return null.

## Addresses, per sample

- Tag-0 operand `a` in an effect: physical cell `(a + P - O0) & 0x7ff`. P is the wrapper base
  (wrapper+0x10); its producer is unknown (cited: line-state-and-history-study.md). With P fixed,
  a value stored at `a` in tick t is read back as `a+k` in tick t+k: **a delay of k samples costs
  no instruction, only an address offset** (native-run through the FDRV state cells and the
  repo's LINEDRIVE alias table).
- Tag-2 operand `2xyz`: cell `(xyz - O2) & 0x7ff`. The routing writes effect inputs at 0x16/0x17
  and preseeds outputs at 0x18/0x19 that way (cited: kernel-audio-abi-study.md; this census
  finds the same stores). Tag-2 cells are also a ring: they do not persist at a fixed place.
- DRAM address `d`: `(d - O_dram) & 0x3fffff`. Because DSP4 steps the DRAM ring before DSP5's
  DramioProc, a value DSP4 writes to DRAM address `d` is read by DSP5 **in the same frame** at
  `d+1` (native-run: the fixture reads 0x101/0x102 to get DSP4's 0x100/0x101).
- Coefficients (`Cxxx`): binary32 records (cited: transfer-spaces-study.md); the model rounds
  every coefficient to float32 when it is set.

## Latencies (all native-run)

| Path | Delay |
|---|---|
| tag-0 store at `a`, load at `a+1` next tick | 1 sample |
| drm (tag 4) store -> DRAM-IO write -> another DSP's drm (read record) -> readable | 2 ticks |
| DSP5 `WrMixSide` -> host output (`RdOutSide`) | 1 frame |
| host input -> DSP4 tag2 -> drm -> DRAM -> DSP5 drm -> Mxm -> host (the fixture path) | 3 frames |

## Effects inside the routing

- `CSimDSP4Routing::VSubProc` (0x413d0..0x42e14) is a straight-line native port with 7 indirect
  calls (effect `VSubProc`s through vtable +0x20) and 22 calls of `CFSPDrvSys::GetDPC45Adr`.
  `tools/bmc_routing_census.py` (lexical, a lower bound; `evidence/bmc-emu/out/routing_census.json`) finds tag-0 reads of
  29 cells (0x646..0x704) and writes of 12 (0x6f5..0x703), tag-2 reads of 0x16, 0x17, 0xad, 0xf0,
  0x100, tag-2 writes of 0x16..0x19, 0xad, 0xf0, 0x100, and one drm write (index 0x2d8).
- `CSimDSP5Routing::VSubProc` (0x34c244) writes tag-2 0x459..0x45c (another effect's I/O cells:
  the desktop's second image uses 2459..245c, cited: kernel-audio-abi-study.md), writes the host
  output with `WrMixSide(0, L)`, `WrMixSide(1, R)` and reads `RdOutSide(0/1)` (disasm).
- An effect's in/out pointers point at tag-2 cells (cited: kernel-audio-abi-study.md for 0x41cd8).
  In the BMC programs the routing parent calls slots with `00a0`/`00a2` controls whose pool word
  is the slot's halfword address (cited, hypothesis: parent-control-and-nested-organ-study.md), and
  effects end with `00f8`. In the stock FDRV program one packet follows the `00f8` packet: the
  output store `1e05 8fe0 cfe2 2018 2019` (cited: fdrv_output_study.py pins these bytes). If the
  return took effect at once, that store could never run; so either the packet after `00f8`
  executes (a delay slot) or `00f8` is not the return. **Hypothesis**, see [bmc-slot-framing](bmc-slot-framing.md).

## The executable tick (tick.py)

`bmc_tick.Chip.frame(inputs)` runs steps 2.1, 2.2 and 4 above with the routing replaced by
callbacks. `tests/test_bmc_tick.py`:

- `NativeTickMechanics`: the native SendSyncDirectDSP45 chain (pinned bytes, relinked by
  `tools/bmc_native_tick.py`; new[]/delete[] bound to malloc/free; any other call traps and none happens)
  with a pass-through effect, against `tick.Chip`: every frame, host output, all five origins,
  all four rings (as bytes), both drm buffers of both DSPs, both Mxm banks, and the DRAM cells
  touched. 4,096 frames.
- `NativeTickFdrv`: the same, with the pinned `SIM_MFX_FDRV` callback as DSP4's effect (fixture of
  `fdrv_filter_study.native_check`, compare_full), against the Python tick running the eleven FDRV
  fragments (1,692 bytes, 104 packets) with tick addressing. Bit for bit, 4,096 frames (two tag-0
  ring wraps), rings and host output.
- Each alternative order gives a different result: origins advanced before the routing, never
  advanced, DRAM-IO after the steps, no drm swap, DSP5 also stepping DRAM, no Mxm swap, DSP5 first.
  A one-ulp change of one coefficient, and P = 1 instead of 0, also fail (checked by hand, not
  kept as tests).

```sh
BMC_CORPUS_DIR=$PWD/local .venv/bin/python -m unittest tests/test_bmc_tick.py -v   # Ran 11 tests ... OK (about 35 s)
```

## Unknown

- Everything about silicon: cycles per sample, whether the chip's DSPs run in this order, whether
  the hardware rings advance once per sample, and the real data-word width.
- Where the host input enters a DSP on the instrument (the i.MX TDM slot to DSP mapping).
- The BMC encoding of DRAM-IO records, mute records and the `00a0`/`00f8` call and return.
- P's producer; what `CBMCDspRes`'s counters and `GetDPC45Adr` addresses are for.
- The complete memory traffic of the two routing ports (the census is a lower bound; DSP5's
  ring reads are not traced).
