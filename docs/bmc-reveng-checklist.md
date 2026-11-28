# BMC reverse-engineering checklist

Consolidated, tickable tracking of Roland BMC rev-eng progress. Sources:
[bmc-mapping-status](bmc-mapping-status.md) (coverage inventory),
[research-queue](research-queue.md) (roadmap + checkpoints),
[emulator-next-program-targets](emulator-next-program-targets.md) (DSP targets),
[agent-handoff](agent-handoff.md) (verified state). Last reconciled: 2026-11-19.

## Legend

- `[x]` complete / verified with evidence
- `[~]` partial — specific sub-item done, gap enumerated
- `[ ]` not done
- `(H)` gated on physical hardware — cannot be settled by offline analysis alone

There is **no whole-chip percentage**: the instruction/context population is unknown,
so a fraction of decoded words is not a coverage metric. This list tracks *concrete
outcomes*, not percentages.

## Global acceptance facts

- `[ ]` A custom engine has run on a physical Fantom BMC. (H) — custom CORE1 ARM code has run on bmc0; no DSP program of ours has run on a render DSP.
- `[ ]` An emulator runs an arbitrary stock BMC engine.
- `[ ]` Entry/return + safe program-loading contract proved. The smallest blocker for
  even a stock `00f8` placeholder becoming a complete callable program (decode/reach proven; saved-continuation register/stack/delay remains the smallest blocker — [call/return](call-return-contract-study.md)).
- `[ ]` Silicon precision / rounding / saturation / pipeline timing / interrupt timing measured. (H)

## Track 0 — Toolchain & offline corpus

- `[x]` Python 3.13 offline corpus + `math.fma` native references (macOS ARM64), pinned deps in `requirements.txt`.
- `[x]` Assemble/disassemble `bmc_subset.py` (20 exact profiles, incl. `osc_bias_wrap` and `line_input_mix_store`).
- `[x]` Fragment interpreter / conditional renderer (`fragment-emulator.md`).
- `[x]` `bmc_dsp.py`, `core1.py`, `analyze.py` build inspection tools.
- `[x]` ZENOLOGY arm64 fixture + `pairs.json`/`exports_dem.txt` (SHA-256 pinned `b8ba7f41…`).
- `[x]` Test suite: `python -m unittest discover -s tests` (count and skips are recorded per run in the notes; 78 was a stale figure from `research-queue.md`).
- `[x]` Hardware readback comparator (distinguishes exact match vs mute-bit difference).

## Track 1 — Packet / container structure

- `[x]` Deterministic parsing; control/payload split; sized literals/extensions.
- `[x]` Parser fails closed on unsupported forms (strict rejection).
- `[~]` Parsing does not confer execution semantics to other contexts (structural only).
- `[ ]` Universal operand/extension decode (58c–terminal FDRV region and beyond).

## Track 2 — DSP instruction semantics (ISA)

- `[x]` 20 exact instruction-sequence profiles (mix/MAC incl. LINEDRIVE input-mix, allpass, SV/history filters,
  clip, cubic shaping, selected coefficient transfers).
- `[ ]` General ALU / operand / extension decode.
- `[ ]` Branches / calls / returns / saved-continuation semantics.
  - `[~]` JDMLT_B selector dispatch + saved continuation (native ties to `00f8` sites; DSP selector dispatch unresolved).
  - `[~]` `5a`/`b1` operation families + `ded4`/maximum producer effects (both channel chains). Family *surface* catalogued (2026-11-19: 19 unresolved family headers `5a*`/`b1*` short+long, per-slot operand references recovered, shared `-.25` earlier selection identified, no new exact profile — see `docs/5a-b1-operation-families-study.md`). Two stereo channel chains established (single shared `-.25`, exactly two adds) but `5a`/`b1` (and `4b`/`62`/`5c`) operand semantics still unresolved ([study](ded4-maximum-producer-study.md)).
  - `[~]` `5d52` short-add binding — the two matching native adds per context are confirmed the only candidates (whole-callback scan leaves exactly two), but the source/port discriminant is still missing, so both addresses remain explicit candidates and the subset stays 19.
  - `[~]` Condition/control family (W4, 2026-11-19): four condition-callback anchors catalogued and **field-syntax/predicate anchored** — exact width-2 producer fields `1052`→`7e4`, `ae54`→`3ed4`, `7050`→`43c4`, `fe50`→`447c` tied to native `CSimDSP*Routing::VSubProc` finite predicates (`abs >= 2^-32`; DSP4 `0bc3` needs the `+620` mode gate), but every producer header (`9750/8a4e/680a/b38e`) stays family-unresolved and the `00f8` saved-continuation transfer is open — **no 20th exact DSP sequence profile admitted** (subset stays 19). See [`docs/condition-profile-study.md`](condition-profile-study.md).
  - `[~]` Mixed long/short macro windows `20a*`/`30a*`, saturation/wrap, shifts, breakpoint flags (one op vs whole macro).
- `[~]` Context-dependent control-word semantics (identical control words compute differently under headers/extensions).

## Track 3 — Effect arithmetic references (each is a *fragment*, not full emulation)

- `[x]` FDRV — complete offline arithmetic: 11 fragments, 1,692 bytes, 104 packets;
  native-policy stereo audio/ring/cache through wrap. Cubic quad + OSC bias/add/fold
  + cascade history filters + resample/drive + post-cubic mix. (510-byte shaped voice, 39 packets.)
- `[~]` LINEDRIVE — next target (below).
- `[ ]` FETDRIVE — 48 primary packets left; `7308` header unresolved at `88`/`11e`.
- `[ ]` TS808 — full image outside interpreter admissions; `4b09`/`8a0c` x2 unresolved.
- `[ ]` CHO (312 B) / GATE (332 B) — unresolved header forms + native branches/helpers.
- `[ ]` Other stock engines — not started.

### LINEDRIVE next-effort detail (explicit order from emulator-next-program-targets)

- `[ ]` Opening `000..004`: `ff71` stock mutable mute gate — execution/skip/store unproved.
- `[x]` Input mix/store `004..038` **admitted as the 20th profile** (`line_input_mix_store`, [linedrive-prefix-study](linedrive-prefix-study.md)) vs native `2df884..2df8e4`: exact FMADD mix `L'=M*(L+R)+S*L`, `R'=M*(L+R)+S*R`, cells 1/2 stores and live C2 port. The emulator's cells 1/2 equal the `native_stereo_mix` oracle and the native instructions executed on this CPU, on inexact inputs where six alternative orders each differ (`tools/linedrive_prefix_study.py --execute-native`, `tests/test_linedrive_prefix_study.py`). The control-word attachment (`4822` left, `2424`/`3467` right) is an assignment, not a decode. **Fields `17` and `27` identity/ownership remain unresolved** (tied-vs-split ambiguity; un-backreferenced second slots equal to `14`/`24` in the pinned bytes). Corpus-wide `0806/4822/1940` tie-scan (2026-11-19, 60 matches / 6 images) finds the mono pair tied-default `(0,0)` everywhere except a single JUPITER-X relocation — proving independent literal encoding but not which literal the DSP reads. **Offline corpus evidence exhausted; now gated on hardware readback / DSP instruction semantics.** See `docs/line-mix-tie-inventory.md`.
- `[ ]` Remaining prefix `038..13e`: drive-gain/quantizer/smoothing/factor controls `5562`, `7065`, `2485`, `fe10`, `b9b2`, `ac99`, `aed2/1e10`, `2490`, `aeda`, `0e8b`, `5424/643e`, `5464/647e`, `ceae`, `4086`, `0044/1044` — first blocking word is `5562` (drive-gain start); all remain unassigned controls (native-window context mapped, exact DSP semantics not admitted).
- `[~]` Mixed long/short prefix `00e..13e`: per-word inventory in [linedrive-prefix-study](linedrive-prefix-study.md). `00e..038` admitted (`4822`, `2424/3467`, `afe0/bfe2/5fe4` + cells 1/2); `038..13e` remains unassigned (`5562`…`1044`).
- `[ ]` Pool roles in prefix: literal width/reference selection, extension consumption, auxiliary store sources.
- `[ ]` Suffix `232..242`: co-issued output stores with `00f8` + trailing `ff70` under a proved return contract.
- `[ ]` History/factor inputs to allpass chains (real prior state/factors, not zero/arbitrary).
- `[ ]` Cross-invocation memory model (ring base/index, wrap, retained history, reset/allocator).
- `[ ]` Parameter binding (8 constructor defaults, 6 live coefficient-pointer fields — no single-coefficient-array collapse without proof).
- `[ ]` Numeric policy (fixed-point conversions, integer shifts, nonlinear selection; BMC precision separate).

## Track 4 — ARM control / parameter / host transport (native CPU evidence)

- `[x]` FDRV parameter dispatch, envelope math, coefficient managers, raw buffers (hundreds–thousands of matched cases).
- `[x]` Host block construction/serialization, MFX family descriptors, scalar edits, local range receiver (isolated code-path coverage).
- `[x]` Host→CORE1 route: word-copy ring, ASGN, PRMEdit reassembly, selector84 (offline replay through 1,584 words).
- `[~]` Host-to-CORE1 **external transport** to an actual peer — unproved (CORE0/host peer missing).
- `[~]` Physical slot assignment / live routing on Fantom — unresolved.
- `[~]` Task/IRQ preemption & ownership (NVIC CPSID/CPSIE; real scheduling unverified).

## Track 5 — Kernel / audio ABI

- `[x]` Loader geometry: halfword source, edge-before-bulk, queued-only completion, DMA ordering, descriptors/reservations (build-pinned).
- `[x]` Manager/wait processing in owned memory; 12,000 explicit live ticks match.
- `[~]` Stock entry/exit/framing controls `ff71`, `ff75`, `00f8` — partial (see LINEDRIVE); `0080` occurs once as a control word; if it owns the unclaimed pool halfword `0x43c2` (assumes no padding), that doubles to `0x8784` = terminal standalone `00f8`; `00f8` has no explicit operand in its standalone and `3d06` suffix forms (see [call/return](call-return-contract-study.md)).
- `[~]` SetExeMode callers vs render CALL/RETURN semantics — the five stock caller tuples of routine `0x610016b0` are read from CORE1 by `tools/call_return_study.py`; the packing (`event<<28|mode<<24|arg`, `0x4110X310`/`0x41102310`) is cited from the loader map; that this is scheduler control distinct from `00f8`/`0080` render control flow is a hypothesis; saved-continuation register/stack/delay still unidentified.
- `[~]` Safe replacement / halt / return and program-ownership contract — recovery path in design, not proved.
- `[ ]` Validated external CORE1 entry via host bridge.

## Track 6 — Host / boot access & hardware access (live)

- `[x]` Fantom-07 Linux root + persistent key-only SSH over USB Ethernet (automatic post-reboot).
- `[x]` CORE1/diagnostics: bounded DMA ROM reads decrypted **both CORE0 images** (matching plaintext CRCs). The local copies were lost on 2026-11-19 and regenerated on 2026-11-20 from the re-downloaded firmware and the restored ROM entry; plaintext CRC and SHA-256 `2233c991…`/`b8fc3383…` match ([fantom-core0-key-recovery](fantom-core0-key-recovery.md)).
- Note: the offline Unicorn tests model a Cortex-M7; the CPUID read on the instrument is `410fc241`, a Cortex-M4.
- `[~]` Readable installed CORE0 / host peer — missing; external protocol unverified.
- `[~]` SSH-only installer (`packages/fantom-07-persistent-ssh-update.zip`) leaves BMC firmware unchanged.

## Track 7 — Silicon validation (H)

- `[ ]` Precision / rounding / saturation measurement.
- `[ ]` Pipeline latency / timing / aliases.
- `[ ]` Real interrupt delivery / task scheduling on hardware.
- `[ ]` Speaker/call entry+return behavior on a live BMC.
- `[ ]` Calibration of the offline reference to BMC numerics.

## Track 8 — Custom-engine integration target (practical goal)

- `[ ]` Verified external control/entry route (host→CORE1 bridge).
- `[ ]` Owner-correct memory/history allocation + audio scheduling on the render DSPs.
- `[ ]` Valid launch/return wrapper.
- `[ ]` Hardware calibration.
- `[~]` Authoring sources available: oscillator, stereo gain, filter, cubic shaping (510-byte voice, 39 packets) — reuseable components only.

## Track 9 — Emulator target (arbitrary stock engines)

- `[x]` Selected LINEDRIVE as primary target; FETDRIVE shared-prefix, TS808 later.
- `[~]` Conditional/functional interpreter executes input + allpass + mix/scratch slices.
- `[ ]` Complete LINEDRIVE program (see LINEDRIVE detail).
- `[ ]` Broad ISA + control-flow coverage (Track 2).
- `[ ]` Memory/peripheral models + back/power-on inputs.
- `[ ]` Precise numeric/pipeline behavior (Track 7).

---

# Work queue (ordered)

Current head derives from research-queue "Current checkpoint" + emulator-next-program-targets:

1. **ISA/ownership lead (Track 2/3)** — recover ownership/fixed-constant/grouped-write rule for
   LINEDRIVE fields `17` and `27` (tied-vs-split of input-mix `4822`), then prove full outgoing
   DSP port/store state. **Corpus-wide tie-scan done 2026-11-19 (`docs/line-mix-tie-inventory.md`):
   offline evidence exhausted — the mono pair is tied-default everywhere except one JUPITER-X
   relocation; closing it needs hardware readback or DSP instruction semantics.** Paused pending
   Track 7 / Track 2 results.
2. **5a/b1 + ded4/maximum families** — **advanced 2026-11-19 (W2+W3, merged `65f653f`/`afbd286`):** `5a*`/`b1*` family surface catalogued (19 unresolved headers — family headers, not profiles; operand references recovered; `docs/5a-b1-operation-families-study.md`); two stereo channel chains established with a single shared `-.25` and exactly two adds (`docs/ded4-maximum-producer-study.md`). `5d52` stays **two-candidate** (no source/port discriminant; subset stayed 19 then (20 since W5 admitted `line_input_mix_store`, 2026-11-19)). Open: the `5a`/`b1` (and `4b`/`62`/`5c`) operand semantics that would pick the add.
3. **LINEDRIVE quantized nonlinear prefix** `00e..13e` + history/coefficient timing.
4. **implicit call/return state** — W6 (merged on `work/call-return`): `0080` occurs once as a control word in the 75 primary render streams (5,101 packets); if it owns the unclaimed pool halfword `0x43c2` (assumes no padding, untested), that doubles to `0x8784` = terminal standalone `00f8`; `00f8` has no explicit operand in the standalone and `3d06` suffix forms; the five stock `SetExeMode` caller tuples are read from CORE1, and their being distinct from render CALL/RETURN is a hypothesis. Decoding the stub is checked, reaching it through `0080` rests on the ownership reading; saved-continuation register/stack/delay remains the smallest blocker (see [call/return](call-return-contract-study.md)).
5. **Host-to-CORE1 bridge** — external peer, route/service map, read-reply stack (Track 4).
6. **Hardware**: normalized program readback from a verified active owner (H).
7. **Setup + run hardware precision/entry/return/calibration** once a unit is available (H).
