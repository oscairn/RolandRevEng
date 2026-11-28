# BMC goals roadmap

## Evidence convention (read first; applies to every doc and report)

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

Tracks the two long-term goals and every orchestrated work-package against them.
The executable state lives in [bmc-reveng-checklist](bmc-reveng-checklist.md)
(tickable tracks); this doc keeps the **goal-level** view and the intent/mapping
behind each work-package so the effort stays pointed at the goals, not at
ever-finer offline analysis.

## Goals

- **G1 — Custom sound engines/effects on the DSPs.** Build (and eventually run on
  physical BMC render DSPs) custom oscillators, filters, effects and synth engines.
  Needs: a verified external control/entry route, owner-correct memory/history +
  audio scheduling, a valid launch/return wrapper, hardware calibration. Reuse the
  authored components and the incomplete LINEDRIVE reference.
- **G2 — Comprehensive understanding of the chip's capabilities and limits.** What
  the DSCP can and cannot do: real ISA coverage, numeric precision/saturation/
  timing, memory/peripheral model, scheduling/task model — so we can plan engines
  that fit the silicon rather than guess.
- **G3 — A BMC emulator that runs both custom and stock DSP programs for testing.**
  Run our engines in the loop and re-run Roland's stock BMC code (LINEDRIVE,
  FETDRIVE, TS808, …) to validate decoding and to cross-check emulator vs native
  references. Already planned: `tools/bmc_emulator.py`, `fragment-emulator.md`,
  and [emulator-next-program-targets](emulator-next-program-targets.md) selects
  LINEDRIVE as the first complete-program target. G3 is how G1 engines are tested
  before hardware and where G2's ISA/numerics evidence is exercised.

Goal-Neutral Facts (from [bmc-mapping-status](bmc-mapping-status.md)): no
whole-chip percentage is known; custom CORE1 ARM code has run on bmc0 (marker
and bounded ROM reader, [fantom-core1-flash-trial](fantom-core1-flash-trial.md)), but no DSP
program of ours has run on a render DSP; the smallest
global blocker is the entry/return + safe-loading contract; 20 exact DSP sequence
profiles and one complete FDRV arithmetic reference are verified; host boot
access is real.

## The goal: our own DSP programs, loaded over USB

The owner's direction (2026-11-20): run our own engines and plugins on the render
DSPs and load them over the USB link at run time. Roland's programs need not stay
alongside ours. A DSP running a stock program is something to displace. Stock
state comes back by power cycle for the boot-loaded DSPs (shown statically, not on
hardware), or by flashing stock CORE1 back. See
[readback-targets](readback-targets.md).

Every milestone that runs on the instrument needs the owner present. **Every CORE1
flash needs his approval.** Nothing may risk a brick: only the documented two-stage
kit and restore path ([fantom-core1-flash-trial](fantom-core1-flash-trial.md)).
"Done" means the stated evidence, under the convention above.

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

## Track relevance

| Goal | Checklist tracks |
|---|---|
| G1 | 4 (ARM control/host transport), 5 (kernel ABI), 6 (host/boot), 7 (silicon), 8 (custom-engine integration) |
| G2 | 1 (packet), 2 (DSP ISA semantics), 3 (effect references), 7 (silicon), 9 (emulator) |
| G3 | 2 (DSP ISA semantics), 3 (effect references), 9 (emulator) |

## Work packages

Each row is one orchestrated unit of work (typically one subagent in a worktree,
merged back to `deepseek`). Latest first.

| # | Work-package | Branch | Outcome / status |
|---|---|---|---|
| W1 | BMC rev-eng checklist + LINEDRIVE `17`/`27` corpus-wide tie-scan (offline-exhausted) | `deepseek` `94abb36` | done · checklist created; tie question gated on silicon/ISA |
| W2 | ISA `5a`/`b1` operation families inventory | `work/isa-5a-b1` | done (scan side, merged `65f653f`) · placement table regenerated from the tool on review ([study](5a-b1-operation-families-study.md)) |
| W3 | `ded4`/maximum producer + short `5d52` add binding | `work/ded4-max-5d52` | done · two stereo channel chains established; `5d52` stays two-candidate (both `a400` adds); subset remained 19 at the time, no 20th profile (20 since W5 admitted `line_input_mix_store`, 2026-11-19) ([study](ded4-maximum-producer-study.md)) |
| W4 | Condition/control family decode (one anchored family) | `work/condition-decode` | advanced · four condition-callback anchors catalogued and field-syntax/predicate anchored (width-2 producers `1052`/`ae54`/`7050`/`fe50`, native `VSubProc` `abs>=2^-32` predicates); producer headers still family-unresolved, `00f8` transfer open — no 20th exact profile ([study](condition-profile-study.md)) |
| W5 | LINEDRIVE input-mix/store `004..038` (20th profile) + remaining-prefix gap inventory | `work/linedrive-prefix` | done · `line_input_mix_store` admitted (cells 1/2 + live C2 port, FMADD order checked against executed native instructions on inexact inputs that separate six alternative orders; control-word attachment is an assignment, not a decode); fields `17`/`27` tie and `2424/3467` split explicit unresolved-within-admission; gap `038..13e` first-blocking word `0x5562` ([study](linedrive-prefix-study.md)) |
| W6 | implicit call/return + saved continuation | `work/call-return` | done (boundary) · `0080` occurs once as a control word in the 75 primary render streams (5,101 packets); if it owns the unclaimed pool halfword `0x43c2` (assumes no padding, untested), that doubles to `0x8784` = terminal standalone `00f8`; `00f8` has no explicit operand in the standalone and `3d06` suffix forms; the five stock `SetExeMode` caller tuples are read from CORE1, and their being distinct from render CALL/RETURN is a hypothesis ([study](call-return-contract-study.md)). Decoding a `0b02 00f8`/`0001` placeholder is checked; reaching it through `0080` rests on the ownership reading; saved-continuation register/stack/delay remains the smallest G3 blocker and the concrete G1 launch/return requirement (stub is reachable but not yet returnable). |

> W2 scan side, 2026-11-19: `5a`/`b1` family surface catalogued in
> `docs/5a-b1-operation-families-study.md` — 19 unresolved family headers (7
> short, 12 long), per-slot operand references recovered, shared `a400` `-.25`
> earlier selection identified. No new exact DSP sequence profile admitted
> (subset stayed 19 then (20 since W5 admitted `line_input_mix_store`, 2026-11-19)); advances the G2/G3 decode surface without binding an opcode.

## Advance by goal

- W2, W3 → G2 (DSP instruction semantics / Track 2) and feed G3: W3 pinned the
  two channel chains and the single-shared-`-.25`/two-add bound but could not
  uniquely bind `5d52` (no source/port discriminant, `5a`/`b1` operands still
  unresolved); a uniquely-bound add would become a 20th exact profile the
  emulator can execute, and the `5a`/`b1` families would expand its decode
  surface as their operand semantics are catalogued.
- W4 → G2 (`Track 2`) and G3: the four condition-callback anchors are exact
  width-2 DSP operand fields + native `VSubProc` finite predicates (a precise
  operand-source/condition-flavor anchor); they stay one step short of a 20th
  exact profile because the producer headers are family-unresolved and the
  `00f8` saved-continuation transfer is open. Resolving those would turn these
  into four exact conditional-callback sequences — the first branch/return
  construct for G3's emulator decode surface.
- W6 → G2/G3: found `0080` once as a control word, with a doubled-address
  reading that rests on untested pool ownership, and found no explicit `00f8`
  operand in its two checked forms; the saved-continuation register/stack/delay
  stays the smallest blocker.
- The next G1 milestone after the ISA work is the entry/return + safe-loading
  contract (Track 5/8), which is what turns empty fragments into runnable engines.
- Ultimately every claim that influences G1/G2 design must be hardware-validated
  (Track 7) before we trust a custom engine's numeric behavior on silicon.
