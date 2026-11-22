# BMC mapping status

2026-11-11. The research supports a constrained functional DSP subset and
substantial ARM control/loader metadata. It is **not a complete BMC chip map**,
a general DSP compiler or a cycle/bit-accurate emulator. No custom engine from
this project has run on a physical Fantom BMC.

There is no defensible whole-chip percentage. We do not know the complete
instruction/context population, and packet parsing, arithmetic semantics,
control firmware and hardware behavior have different evidence requirements.
Dividing a recognizer count by 65536, or treating a byte-parse rate as instruction
coverage, would produce a misleading percentage.

| Area | What is mapped/documented | What remains |
|---|---|---|
| Packet/container structure | Deterministic parsing, control/payload split, sized literals/extensions; the original three-image corpus has 61,334 packets | Other contexts do not gain execution semantics from successful parsing |
| Executable DSP subset | 20 exact sequence profiles, with constrained operands/resources and strict rejection of unsupported forms. The 20th is the LINEDRIVE input-mix/store `line_input_mix_store` (`004..038`) | General ALU/operand/extension decoding, branches/calls/returns, broader engines |
| FDRV arithmetic | 11 fragments, 1,692 composed bytes, 104 packets; native-policy stereo audio/ring/cache checks through wrap | Stock end/IO controls, silicon arithmetic/timing and a loadable wrapper |
| Authored voices | Oscillator, stereo gain, filter and cubic shaping; shaped filtered voice 510 logical bytes, 39 packets | Hardware scheduling, voice allocation, physical state/routing and launch |
| Placement/resource plans | Five Fantom placements and explicit owner/data/coefficient substitutions | General runtime allocator and safe whole-graph integration |
| Parameter control | Coefficient producers, snapshots, stock FDRV reads, stream writes/finalization, ASGN PRMEdit block receiver and EFCT source path | Full field effects, host-to-CORE1 stream translation, external panel/MIDI routing, real task/IRQ exclusion |
| Memory/loading interfaces | Build-pinned render/DRAM-IO loaders, descriptors/reservations, DMA ordering, completion/IRQ paths and label encoding | Validated external entry, safe replacement/halt/return contract and recovery |
| Host/boot access | Readable CORE1 receive/transmit routes, comparison firmware, bounded key/provider searches | Readable installed CORE0/host peer, any required key, verified external protocol |
| Physical BMC behavior | No silicon execution/calibration in this research | Precision, saturation/rounding, pipeline latency, timing, aliases and real interrupt delivery |

The 20 profiles are exact **instruction sequences**, not 20 universally decoded
opcodes. Their arithmetic includes checked mix/MAC, allpass feedback,
state-variable/history filters, clipping, cubic shaping and selected coefficient
transfers. Context matters: identical control words can compute different results
under different headers/extensions. Recognition is deliberately narrow.
The 1,692-byte figure is the composed arithmetic reference, including authored
bridges/preloads; it is not the size of the whole firmware or a standalone loader
image. Other effects have useful partial DSP evidence or full native/scalar
references; that does not make their BMC packet programs fully emulated.

The five Fantom layouts are relocations/owner placements of checked material.
They are not five complete BMC maps or five independently emulated synth engines.
The recent coefficient/mute/parameter checkpoints deepen ARM control coverage;
they do not replace the DSP execution profiles; the LINEDRIVE input-mix study is the single step from 19 to 20.

## Evidence to start from

- [Packet/loader map](BMC%20DSP%20packet%20and%20loader%20map.md): structural corpus and build-specific interfaces.
- [Supported code generation](supported-code-generation.md) and [semantics ledger](opcode-semantics-ledger.md): exact admitted forms and limits.
- [Fragment emulator](fragment-emulator.md): functional execution boundary.
- [OSC bias/add and fold](osc-bias-wrap-study.md): exact 52-byte profile, 42 stock bytes, four Fantom body matches and 8,460 private-native cutpoint checks; no universal word decoding or silicon calibration.
- [Negative literal add ambiguity](negative-short-add-study.md): six native bias chains, 8,430 cutpoint checks and 13 Fantom neighborhood matches; two matching native adds per context prevent unique `5d52` admission, and four further Fantom uses retain unresolved headers. The [ded4/maximum producer study](ded4-maximum-producer-study.md) pins the two stereo channel chains and a whole-callback bound (single shared `-.25`, exactly two adds): `5d52` is one of the two, but no source/port discriminant lands, so both addresses remain explicit candidates; the subset is now 20 via the LINEDRIVE input-mix profile, not `5d52`.
- [Complete FDRV arithmetic](fdrv-cubic-waveshaping-study.md#complete-arithmetic-and-output-milestone-2026-11-11): comparison scope and preserved state.
- [Authored filtered/shaped voice](original-bmc-filtered-voice.md): reusable components and explicit hardware gates.
- [Fantom resource plans](fantom-voice-resource-plans.md): meaning of five placements.
- [Fantom ARM32 math/control](fantom-eqvg-control-study.md), [mute nesting](fantom-envelope-mode-study.md), [parameter dispatch](fantom-parameter-dispatch-study.md) and [raw parameter buffers](fantom-parameter-buffer-study.md): CPU evidence distinct from DSP ISA coverage.
- [Stock FDRV producer and EFCT callback](fantom-parameter-producer-study.md): factory ID85, 22-field snapshot, descriptor defaults and registered source path; no live scheduling claim.
- [Stream-store writes and finalization](fantom-parameter-store-study.md): scalar/block low16-bit writes, generic/typed IDs, dirty ranges and original local notification; external transport remains open.
- [Assignment words and PRMEdit reception](fantom-parameter-stream-study.md): original queue copying/wrap, ASGN, reassembly and selector84 block dispatch; missing host/CORE0 peer remains a separate boundary.
- [Host block construction and serialization](fantom-host-block-study.md): 108 isolated original-code cases, metadata/data capture decoding and padding checks; the external-to-CORE1 translation remains unproved.
- [Host MFX families and paired notifications](fantom-host-family-study.md): 74 corresponding descriptor tuples, 432 callback cases and original getters/routes; peer translation and physical slot assignment remain open.
- [Host scalar edits](fantom-host-write-study.md): 648 original wrapper/write/destructor cases, descriptor clamps and local/BMC-output notification order; receiver consumers and missing-peer translation remain open.
- [Host local range receiver](fantom-host-receiver-study.md): original registry/providers, 777 coalescing/drain cases and source-traced queued SysEx route; emitter bytes, receiver consumers and missing peer remain open.
- [Task contexts](core1-task-context-and-host-peer.md), [host bridge](host-core1-bridge-followup.md) and [CORE0/key limits](core0-ciphertext-and-key-location.md): access and ownership gaps.

## What separates this from the two intended outcomes

For a small custom engine using the supported components, the central remaining
steps are a verified external control/entry route, owner-correct memory/history
and audio scheduling, a valid launch/return wrapper, and hardware calibration.
The existing emitter and offline voices are starting material, not runnable
Fantom plugins. More parameter-source work alone does not close these gates.

For an emulator that runs arbitrary stock BMC engines, broader instruction and
control-flow semantics, precise numeric/pipeline behavior, memory/peripheral
models and boot/runtime inputs are still needed. Completing one arithmetic chain
is useful evidence but does not imply most stock firmware can execute.

Useful offline work can still recover new instruction contexts, upstream parameter
producers and registered caller paths. Hardware will make precision, timing,
entry/return and real transport questions much easier to test. Firmware-only
agreement with a desktop reference cannot settle those silicon properties.

## Goals, work packages and the evidence convention

The studies name three goals. **G1**: custom sound engines and effects on the render DSPs.
**G2**: knowing what the chip can and cannot do (instruction set, numerics, timing, memory,
scheduling). **G3**: an emulator that runs our programs and stock DSP programs for testing.

They also label the work packages of 2026-11-19: W1 [LINE tie inventory](line-mix-tie-inventory.md),
W2 [5a/b1 families](5a-b1-operation-families-study.md), W3 [ded4/maximum producers](ded4-maximum-producer-study.md),
W4 [condition profile](condition-profile-study.md), W5 [LINEDRIVE prefix](linedrive-prefix-study.md),
W6 [call/return contract](call-return-contract-study.md).

Evidence convention for every note here:

- The words **verified**, **confirmed**, **independent** and **exact** may be used
  only with the command that shows it and its output (or the output field) beside
  them. Without both, write "not reproduced", "hypothesis" or "cited from <doc>".
- A test that compares a function with itself proves nothing. A check is
  independent only if it computes the result another way (for example by
  executing the native instructions), and only if its inputs can tell the
  candidate answers apart: show that at least one alternative gives a different
  result, so the check can fail.
- A citation must name a file that exists in this repository (or a URL).
  `tools/check_citations.py` scans `docs/` and `README.md` for `tools/...`,
  `tests/...`, `docs/...` paths and relative Markdown links and fails on a
  missing one; `tests/test_check_citations.py` runs it with the test suite.
- Counts come from the tool's own output, regenerated, never copied from another
  doc.
