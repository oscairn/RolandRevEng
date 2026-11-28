# glm-overnight-2 run log

## Run 1 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane. Explain the measured conflict
  between the unit's wire captures (every frame `mi078` writes on
  `/dev/ttyGS0` carries source byte 1 `0x00`) and the static record (some
  constructors store `0x60` there), an open question in
  `bmc-addressing-and-loader-open-questions.md`. The queue's section 1 asks for
  host-side dispatch work with actual call/data references, and this item
  cross-checks the 2026-11-12 measurements against host code without touching
  encryption, keys or device access.
- **Files added:** `docs/host-byte1-study.md`, `tools/host_byte1_study.py`,
  `tests/test_host_byte1_study.py`. Detailed census JSON stays in ignored
  `local/host-byte1-summary.json` (main checkout local; the worktree has no
  `local/`).
- **Verified:** with `tools/host_byte1_study.py` against pinned `mi078`
  (SHA-256 `9051…9bb7`): 391 direct route calls to `00be4270`/`00be4418`; 214
  stamp an immediate into message byte 1, 177 leave the base-initializer
  default 0. Routes exercised by the captures leave it 0: 45 of 46 sites to
  0xEF (one 0x60 stamp at `0x8d58b0`), all 11 to 0x75, and the kind-3
  forwarding path at `00c2c9a0` to 0xE1. The 99 stamping 0xE1 sites use
  0x60/0x62/0x63/0x64 and belong to services those captures did not exercise.
  Send path (`00be1120` → `00be2510` → `00be24e8` → `00bdf988`) copies bytes
  unchanged; nothing rewrites byte 1 between queue and `write`. All four saved
  strace traces re-frame with byte 1 `0x00` in every written frame (196, 176,
  1041, 2505 frames).
- **Tests:** `BMC_CORPUS_DIR=<main>/local python -m unittest discover -s tests
  -p test_host_byte1_study.py -v` → 4 passed (34.6 s, pinned image required);
  skips cleanly without the corpus. Existing `test_bmc_ipc.py` (4 tests)
  still passes.
- **Remains unknown:** which subsystems the 0x62-to-0xE1 (76 sites, e.g.
  `0xa573a8`) and 0x60-to-0x0E/0x61 stamps belong to; the CORE1 peer's handling
  of byte 1; whether any stamping site's frames appear under other UI actions
  (captures did not exercise them). The scanner models straight-line blocks
  only; byte-1 stores inside helper routines then routing are counted as
  no-store.
- **Best next item for run 2:** the queue's next section-1 item after dispatch
  mapping: identify where the measured destinations 0xE1/0xEF/0x75 are answered
  on the BMC side — specifically which CORE1 (or CORE0) service receives
  frames routed to 0xEF, using `core1-service-startup-mmio.md` and the
  receiver constructors, or, if that stalls, the section-3 item tracing which
  context owns `2016..2019` routing writes against the measured audio-link
  note. Do not take instruction-semantics items (another series works section
  2).

## Run 2 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane. Run 1's log pointed at locating
  where the measured 0xE1 traffic is answered; the concrete open item taken is
  the unexplained long kind-9 status frames from 0xE1 (112-byte payload,
  sub-type 9, listed as unknown in `bmc-addressing-and-loader-open-questions.md`
  and absent from the kind-9 service table in
  `host-core1-bridge-followup.md`). This is a static host-side consumer
  cross-check against the saved captures; no keys, encryption or device access.
- **Files added:** `docs/host-status9-study.md`, `tools/host_status9_study.py`,
  `tests/test_host_status9_study.py`.
- **Verified:** all 741 kind-9 frames across the four saved app-stopped
  `.bin` captures are (byte 1, destination, selector) = (0xE1, 0x60, 9) with a
  112-byte payload (181/180/220/160). Statically, the pinned mi078 input worker
  `00be1a50` dispatches kind 9 on byte 3; selector 9 at `0xbe1b18..34` stores
  the payload through `0x6c3070` into a gated two-slot 112-byte ring at
  `0x40a9760`/`0x40a97d0` with a toggle cursor at `0x40a975c` (gate byte
  `0x40a9758`; 11 enable/15 disable direct callers). The consumer checks
  neither source byte 1 nor payload length on this path. All 18 instruction
  anchors checked exactly by `tools/host_status9_study.py`.
- **Tests:** with corpus: 5 passed (38.7 s, `python -m unittest discover -s
  tests -p test_host_status9_study.py -v`); without corpus: 5 skipped cleanly.
  Existing `test_bmc_ipc.py` still passes (4).
- **Remains unknown:** meaning of any of the 112 payload bytes (captures bound
  the varying offsets: 4, 6, 64..70, 92..94, 108..111 under key activity);
  which reader consumes which field (27 references to the gate base not traced);
  the ring object `0x40a9858`'s RTTI; the second gate byte `0x40a9840`'s writer;
  and the BMC-side producer of these frames (measured: they flow with nothing
  sent, app stopped — the producer is beyond the link).
- **Best next item for run 3:** the queue's section-1 continuation: identify
  which service answers frames routed to 0xEF on the BMC side (settings/
  parameter blocks), per run 1's pointer, or decode the selector-9 payload
  fields by tracing the gated reader families' callers against the capture
  offsets above. If either stalls, the section-3 item: which context owns
  `2016..2019` routing writes against `fantom-audio-link-measurements.md`.

## Run 3 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane. Run 2's log offered decoding the
  selector-9 payload via its gated readers or locating the 0xEF responder; took
  the reader trace because it extends this series' already-verified selector-9
  ring evidence directly against the pinned `mi078` and saved captures (static
  only, no keys/encryption/device access).
- **Files added:** `docs/host-status9-readers-study.md`,
  `tools/host_status9_readers_study.py`,
  `tests/test_host_status9_readers_study.py`.
- **Verified:** the selector-9 ring's readers are a 26-selector jump-table
  dispatcher at `0xb983c0` (table `0x1308c98`, stubs `0xb98430..698`, bound
  `cmp w19, #0x19`); all 26 stub tail branches resolved: selectors 1-3 to pair
  readers `0x6c27f8/0x6c2900/0x6c2988`, 4-7 to `0x6c2a30`, 8-15 to `0x6c2b60`,
  16-17 to `0x6c2d50`, 18-23 to `0x6c2e10`, 24-25 to `0x6c2fb0`, 0 to a
  distinct return path. Each family is gated on `0x40a9758` (direct) or
  `0x40a9758+0xe8=0x40a9840`; the second gate byte's writers are `0x6c2a10`
  (enable) and `0x6c2a20` (disable) with exactly 15/19 direct callers
  (`0x7de324/0x7dd9bc` and eleven more 0x7e/0x7f sites touch only the 0x840
  gate). Every family decodes level = clamp(6*((h>>5 & 31) - 27) +
  table[(h>>5)&31], -60, 0) from the float32[32] table at `0x1214f78`
  (monotonic ramp, ladder -56.31..-0.85 for k=17..26, clamped outside); pair
  readers add `(h1&31)` and halve with rounding, and the zero-level fallback is
  `(h1&31-60)/2`. Capture cross-check: all varying bytes 68,70,92,94,108,109,
  110,111 are inside the readers' reach and decode from -60 (idle captures) to
  -43.97..-7.0 (keys capture); varying bytes 64/66 have no recovered reader
  case.
- **Tests:** `BMC_CORPUS_DIR=<main>/local python -m unittest discover -s tests
  -p test_host_status9_readers_study.py -v` → 6 passed (26.2 s); existing
  `test_host_status9_study.py` → 5 passed (39.4 s); `test_bmc_ipc.py` → 4
  passed. Without the corpus the new tests skip cleanly (pinned-image
  guard).
- **Remains unknown:** meaning of bytes 4, 6 and 64, 66 (64/66 unreached by any
  recovered reader; 4/6 sit in pair word s=1 whose arithmetic is verified but
  whose UI binding is not); the ring object `0x40a9858`'s RTTI name (runtime
  vtable pointer at `0x40a9de0` is `.bss`; the `.rodata` vtable `0x1308d40`
  holding `0xb983c0` at slot 0 and typeinfo `0x5adb88` was recovered but its
  name string not resolved); which UI surfaces the 0x7de/0x7e/0x7f 0x840-gate
  callers belong to; the BMC-side producer of the frames.
- **Best next item for run 4:** locate which service answers frames routed to
  0xEF on the BMC side (run 1's still-open pointer), or, if the peer evidence
  is too thin, trace the 0x7de/0x7e/0x7f 0x840-gate caller families to identify
  the meter surfaces and bind bytes 92..95/108..111 to named UI fields.

## Run 4 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane. Run 3's log pointed at the 0xEF
  responder; took the host half of that question because it reuses this
  series' proved scanner machinery against the pinned `mi078` and the saved
  strace captures, and closes with a verifiable negative (no host receive
  path tests a frame source of 0xEF) rather than depending on the missing
  ttyGS0 peer. Static only; no keys, encryption or device access.
- **Files added:** `docs/host-ef-settings-study.md`,
  `tools/host_ef_study.py`, `tests/test_host_ef_study.py`. Full census JSON
  in ignored `local/host-ef-report.json` (main-checkout local; this worktree
  has no corpus).
- **Verified:** all 391 direct `00be4270` route calls carry the route
  immediate in w0; 46 go to 0xEF across 25 functions. Exactly two
  functions construct both the kind-7 parameter block and its kind-8
  companion (`0xc01ec0`, `0xc02010`); `0xc170a0` sends a kind-9 selector-0x0E
  service envelope to 0xEF. Capture cross-check: slider trace = 388 kind-7
  selector-0x0E blocks + 388 kind-8 companions to 0xEF (byte-exact,
  companion pairing holds with unrelated frames interleaved between the two
  writes in 10 cases); Local Switch trace = 37 selector-1/parameter-cf pairs;
  every written frame has byte 1 = 0x00. The `cmp #0xe1/#0xe2/#0xef`
  census (8/6/8 sites) classifies every site; the only received-source-byte
  checks are the three 0xE1 reply handlers (`0xbe9fdc`, `0xc0f610`,
  `0xc0fe58`, all `ldrb w0,[sp,#0x29]`) and the version client's 0xE1/0xE2
  destination checks; **no site anywhere compares against 0xEF**, and no
  capture ever read a frame sourced 0xEF or 0xE2. So a 0xEF reply would
  match no recovered host receiver — settings traffic is fire-and-forget at
  the application layer (inferred from the negative).
- **Tests:** `BMC_CORPUS_DIR=<main>/local python -m unittest discover -s
  tests -p test_host_ef_study.py -v` → 8 passed (67.3 s); without the corpus
  7 skip cleanly, 1 pure parser test still runs. Existing
  `test_bmc_ipc.py` (4), `test_host_byte1_study.py` (4, 38.0 s) and
  `test_host_status9*.py` (11, 60.8 s) all still pass.
- **Remains unknown:** which BMC/CORE service answers 0xEF on the wire (the
  peer side; unchanged missing edge); what the BMC does with kind-7 blocks
  selector 0x0E/0x01 (parameter 0x07 in block 0x0E still unbound); whether a
  0xEF-sourced reply would be silently dropped or hit an unrecovered input
 -worker path; meaning of kind-8 companion payload bytes 2..5; the two
  senders' UI surfaces (the functions exist, the menu items behind them are
  not bound).
- **Best next item for run 5:** the BMC-side half: search bmc0 CORE1
  (`b0c1a.bin`) for consumers of 0xEF-addressed work (the first router's
  non-zero byte-1 routes and the service startup MMIO note are the entry
  points), or, if the peer evidence stays thin, take the kernel-ABI item
  run 3 flagged: locate which context owns the `2016..2019` routing writes
  against `fantom-audio-link-measurements.md` (section 3, not section 2).
## Run 5 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane. Run 4's log pointed at the BMC-side
  half of the 0xEF question; took it because it reuses this series' verified
  router evidence directly against the pinned `b0c1a.bin` and closes with a
  checkable negative (nothing on the recovered CORE1 receive route tests byte 1
  against 0xEF). Static only; no keys, encryption or device access.
- **Files added:** `docs/core1-ef-route-study.md`, `tools/core1_ef_route_study.py`,
  `tests/test_core1_ef_route_study.py`.
- **Verified:** 32/32 instruction anchors byte-exact in the pinned payload
  (SHA-256 `6d954…263154`). First router `0x0111ea24`: only route 0 (TBB table at
  `0x111ea54`, 16 bytes pinned) reads byte 1 (`ldrb.w r0,[sp,#1]` at `0x0111ea64`)
  and compares only 0x07/0xc0/0xc1/0xfe; every other byte 1, 0xEF included, falls
  through to second-ring enqueue (`0x0111ea80 bl #0x110a5a6`). ASGN router
  `0x0110a65c` compares byte 1 only against 0x07, else calls CUMDWRx
  `0x0110bacc`, which dispatches only commands 0x51/0x52/0x54/0x58/0x70/0x74/
  0x75/0x7b (ubfx bits 15:8 at `0x0110bace`) and returns bare (`0x0110bb04`) for
  everything else, 0xEF included. Image-wide census of 16-bit-aligned
  `cmp #imm8` candidates (32-bit-instruction interiors excluded): 0xEF=16, 0xE1=4,
  0xE2=1506; no 0xEF candidate lies inside the recovered router/CUMDWRx ranges
  (`0x0111ea24..0x0111ed25`, `0x0110a65c..0x0110a760`, `0x0110bacc..0x0110bb10`).
  The two ITCM 0xEF compares belong to other dispatchers: `0x0110045e` (debug
  service reply chain, reached from `0x0112c8b8`; 0xEF → `0x0112d6de`, a 3-bit
  hex-digit repack of an 8-byte value) and `0x0110ddb0` (byte-stream parser at
  `0x0110d980`; 0xEF → `0x0110e1f2`; no BL/veneer/aligned-word reference to
  `0x0110d981` found, entry reachability unresolved).
- **Tests:** with corpus: 9 passed (0.7 s, `BMC_CORPUS_DIR=<main>/local python -m
  unittest discover -s tests -p test_core1_ef_route_study.py -v`); without corpus
  4 pass, 5 skip cleanly. Existing `test_bmc_ipc.py` (4) and the `test_core1_*`
  family (36, 9 skipped) still pass.
- **Remains unknown:** which service actually answers 0xEF on the wire — the
  recovered route would ignore a 0xEF ring word, so the answerer (if any) sits
  behind the missing ttyGS0 peer, the unrecovered parser `0x0110d980`, CORE0
  (encrypted, out of scope), or nowhere; what the route-0 fallthrough helper
  `0x0112d2e` checks deeper; whether bmc1 mirrors the route; which UI surfaces
  the run-4 senders belong to.
- **Best next item for run 6:** trace the route-0 fallthrough helper `0x0112d2e`
  and the parser `0x0110d980` ingress to bound where a 0xEF-byte-1 word could
  still be consumed, or, if that stays thin, take the section-3 item run 3
  flagged: locate which context owns the `2016..2019` routing writes against
  `fantom-audio-link-measurements.md`. Do not take instruction-semantics items
  (another series works section 2).

## Run 6 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane, the continuation run 5 queued
  first: trace the route-0 fallthrough helper and the byte-stream parser's
  ingress to bound where a byte-1 = 0xEF ring word could still be consumed on
  bmc0 CORE1. Reuses run 5's verified router anchors directly against the
  pinned `b0c1a.bin`; static only, no keys/encryption/device access.
- **Files added:** `docs/core1-ef-319-consumers-study.md`,
  `tools/core1_ef_319_consumers_study.py`,
  `tests/test_core1_ef_319_consumers_study.py`; run tool JSON sample in ignored
  `local/core1-ef319-report.json`. Corrected two addresses in run 5's note
  `docs/core1-ef-route-study.md` (fallthrough helper is `0x01126d2e`, not
  `0x0112d2e`; the parser is entered at `0x0110d962`, not `0x0110d980`).
- **Verified (all exact byte matches in the pinned payload, SHA-256
  `6d954…263154`, 105/105 anchors):** the route-0 fallthrough helper
  `0x01126d2e` tests byte-0 high nibble == 2, then consumes byte 1 in
  {0x80..0x85 (TBB at 0x1126d52, table bytes `03f05b5d2a1c`), 0x8e, 0x8f,
  0xbc, 0xbd, 0xbe} and ignores everything else including 0xEF (shared tail
  `0x01126e1a; movs r0,#8; b 0x11020c0`). The parser's ingress is recovered:
  the ASGN router's byte-0-high-nibble switch (0/3/7/0xb special) calls it at
  **`0x0110a6ba bl #0x110d962`** — run 5's xref search missed it by probing
  `0x0110d980/0x0110d981`. Parser `0x0110d962` dispatches on word low nibble
  (TBB at 0x0110d972, 15 entries, nibble 15 rejects); its shared bodies
  re-dispatch on byte 1 through binary-search chains that consume
  0x76/0x77/0x7c/0x80/0x88/0x8c/0x8d/0x99/0xa5/0xa6..0xad/0xb3..0xb7/
  0xbc..0xbe/**0xee**/**0xef** and reject the rest (`0x0110ddb6 b.w #0x110e2b6`).
  The **0xEF body `0x0110e1f2`** requires payload bit 15 (bytes 2..3 &
  0x8000), then the singleton getter `0x110e9f0` (returns `0x614020c8`),
  tests flag byte +0xa (zero, else a cleanup call `0x110f522` runs first),
  then walks a 16-entry table at `0x20084d88` (stride 0x148) calling each
  entry's vtable slots +0x10 and +0x20(+0x20, twice) and `0x1104e34` per
  entry. 0xEE is a distinct single-shot command, not an alias. So a 0xEF
  byte-1 ring word IS consumed on the recovered route, gated on payload bit 15
  and the flag byte — the first recovered place on bmc0 CORE1 where 0xEF does
  work. The remaining 0xEF consumers are exactly: this parser body (consumes),
  the helper (ignores), CUMDWRx (ignores, run 5).
- **Tests:** with corpus: 8 passed (0.03 s, `BMC_CORPUS_DIR=<main>/local
  python -m unittest discover -s tests -p test_core1_ef_319_consumers_study.py
  -v`); without corpus 3 pass, 5 skip cleanly. Sibling suites still pass:
  `test_core1_*.py` 44 (1 skipped), `test_bmc_ipc.py` 4.
- **Remains unknown:** whether the wire settings frames (host→0xEF, run 4) are
  the same stream this parser consumes — the parser reads two/three-byte
  records (low nibble + byte-1 command + 16-bit payload), not 12-byte short
  frames, so a repackaging peer would be required and that peer is still the
  missing ttyGS0 edge; what the 16 walked vtable callees do (call structure
  verified, body semantics inferred); the `0x110f522` cleanup body; whether
  bmc1 (`b1c1a.bin`) mirrors the route (untouched); the parser's producer side.
- **Best next item for run 7:** the section-3 item runs 3/5 flagged twice:
  locate which context owns the `2016..2019` routing writes against
  `fantom-audio-link-measurements.md` (kernel/audio ABI lane, not section 2),
  or, if the native side is too thin offline, cross-check the parser's producer
  requirements against `core1-transmit-and-backpressure-study.md` to bound what
  a resident loader would have to format into the second ring.

## Run 7 — 2026-11-13

- **Item chosen:** host-to-CORE1 bridge lane, the question runs 5/6 left
  explicitly untouched: whether bmc1 (`b1c1a.bin`) mirrors the recovered
  receive route. This closes the last open peer-mirroring edge of the
  route work and bounds the measurements' 0xE1/0xE2 addressing question with
  the same verified machinery; static only, no keys/encryption/device access.
- **Files added:** `docs/core1-b1-route-study.md`,
  `tools/core1_b1_route_study.py`, `tests/test_core1_b1_route_study.py`.
- **Verified (75/75 exact byte anchors in pinned bmc1, SHA-256 `c8d150…268bd`):**
  bmc1 mirrors the route's structure at every recovered decision with different
  addresses and sets — ASGN-analog task `0x0110a9e2` (nibble switch 0/3/7/0xb,
  else parser `0x0110f70c`; nibble 0 reads byte 1 at `0x0110aa54`, compares only
  0x07, else CUMDWRx `0x0110b7da`); CUMDWRx extracts `(word>>8)&0xff` and
  consumes nine commands — bmc1 adds 0x53 to bmc0's eight; remote-state helper
  `0x0112a1ce` (byte-0 high nibble 2 gate, shared tail `movs r0,#8`) consumes
  byte 1 in {0x80..0x88 TBB (`efeecfbf9ded14aedf`), 0x89, 0x8a, 0x8e, 0x8f,
  0x9f} — different from bmc0's {0x80..0x85, 0x8e, 0x8f, 0xbc..0xbe}; parser
  consumes 0xEF exactly like bmc0's: payload bit 15 gate, singleton getter
  `0x01110cfc` → `0x61402164`, flag byte +8, cleanup `0x11118a4`, 16-entry
  pointer walk at `0x20084d28` (bmc1 stride 0x2ac). Nothing on the recovered
  bmc1 chain tests byte 1 against 0xE1/0xE2 — the addressing question stays
  open on both images. Paired census (same committed scanner): 0xEF 16→47,
  0xE1 4→14, 0xE2 1506→6121. Also: run 6's prose stride 0x148 was wrong —
  bmc0's own instruction bytes compute 496 (0x1f0); committed anchors
  unaffected.
- **Tests:** with corpus: 13 passed (0.65 s, `BMC_CORPUS_DIR=<main>/local
  python -m unittest discover -s tests -p test_core1_b1_route_study.py -v`);
  without corpus 5 pass, 8 skip cleanly. Siblings: `test_core1_ef*.py` 17
  passed; `test_core1_*.py` 57 (1 skipped); `test_bmc_ipc.py` 4.
- **Remains unknown:** the bmc1 first-router (RXDT) analog and the ASGN task's
  entry path (no direct BL, word-ref or MOVW/MOVT/BX reference to `0x0110a9e2`
  anywhere in the image — entry is built at runtime or in an unrecovered
  table); whether a 0xE2-addressed frame would ever reach this route; the
  parser's producer on bmc1; the ERAM cmp#0xef/#0xe1 classifier contexts
  (stride-0x440 families at 0x610e722c/0x611cf8e4, not disassembled).
- **Best next item for run 8:** the section-3 item runs 3/5/6 flagged three
  times, still untouched: locate which context owns the `2016..2019` routing
  writes against `fantom-audio-link-measurements.md` (kernel/audio ABI lane,
  not section 2), or, if that stalls, cross-check the parser's producer
  requirements against `core1-transmit-and-backpressure-study.md` to bound
  what a resident loader must format into the second ring.

## Run 8 — 2026-11-13

- **Item chosen:** kernel/audio ABI lane, the section-3 item runs 3/5/6/7
  flagged four times and no run had taken: locate which context owns the
  `2016..2019` routing writes against `fantom-audio-link-measurements.md`.
  Took it because the native image gives a concrete, fully static handle —
  the exported `CSimDSP4Routing::VSubProc` — and the queue explicitly
  forbids labelling `2016..2019` physical TDM channels without evidence, so
  naming the writer and its call condition closes a named gap. No keys,
  encryption or device access.
- **Files added:** `docs/routing-2016-owner-study.md`,
  `tools/routing_2016_owner_study.py`,
  `tests/test_routing_2016_owner_study.py`.
- **Verified (65/65 byte-exact anchors in pinned `zen_arm64`, SHA-256
  `b8ba7…c30`, via `tools/routing_2016_owner_study.py`):** the owner chain is
  `CEfctPrm::EfctLoadFixedAlg` (`0x165fd8`) → `CSimDSP4_Core::Init`
  (`0x16bc68`) → routing ctor `0x41288` with `(CFspDspMgr*, SGlobalObj*)` →
  stored at core+0x230 (`0x16bcc4 str x20, [x19, #0x230]`); per pass
  `VProcSync` dispatches through it and `VSubProc` (`0x413d0`) writes the
  four routing slots (absolute 0x16..0x19 = program operands `2016..2019`
  under the FZ tag-2 base 0x16) **unconditionally** (`0x41c54..0x41ca8`),
  while the effect's virtual call is gated on two floats in the 0x1b40
  structure: `[x8+0x678] == 0` forces bypass (`0x41c14/0x41c18/0x41c30`),
  else `[x8+0x628] != 0` enables (`0x41c20/0x41c28`), dispatch at `0x41cac
  tbz` → vtable byte 0x20 = **slot 4** (`0x41ccc`), confirmed by
  `SIM_MFX_FZ::VSubProc 0x3e480c` sitting at `0xa76210` = slot 4 of the
  vtable starting `0xa761f0` (typeinfo chain names `9CMDSPTask`). The bypass
  path still writes slots and zeroes ten 32-byte effect-state blocks
  (`0x41d2c..0x41d90`). `CSimDSP5Routing::VSubProc` (`0x34c244`) mirrors the
  shape with absolute slots 0x460..0x465 and zeroed fallback outputs.
  Nothing in this chain references a TDM/SAI slot number — the writes are
  core-internal routing storage, corroborating the queue's warning.
- **Tests:** with corpus: 9 passed (0.05 s, `BMC_CORPUS_DIR=<main>/local
  python -m unittest discover -s tests -p test_routing_2016_owner_study.py
  -v`); without corpus 5 pass, 4 skip cleanly (pinned-image guard).
  Siblings still pass: `test_core1_*.py` 57 (1 skipped), `test_bmc_ipc.py`
  4, `test_transfer_study.py` 6 (1 skipped).
- **Remains unknown:** which BMC/DSP/TDM slot each native routing instance
  maps to on the instrument (native study cannot bound it; the kernel study's
  five recorded effect placements stay the Fantom-side evidence); which
  coefficient symbols feed the gate floats at structure+0x678/+0x628 (writers
  untraced); whether DSP5's 0x460..0x465 matches the kernel study's per-
  instance DSP5 tag-2 bases (DSP5 ctor tables not reconstructed); the role of
  the six `SIM_MFX_COMP::Init` instances at `EfctLoadFixedAlg`'s tail.
- **Best next item for run 9:** trace the writers of the gate floats
  (structure+0x678/+0x628) to name the stock mute/enable controls that gate
  the routing dispatch — they are the natural counterpart of CORE1's
  `ff70/ff71` mute state — or, if that stalls, reconstruct the DSP5 routing
  ctor tables (`0x34c0f8`) to bind `0x460..0x465` to the kernel study's DSP5
  list operands. Both are static, native-side, and reuse this run's tool.

## Run 9 - 2026-11-13

- **Item chosen:** kernel/audio ABI lane, the item run 8's log queued as
  next: trace the writers of the gate floats (structure+0x678/+0x628) to name
  the stock mute/enable controls that gate the routing dispatch (the
  ctor-table alternative touches the 428-byte DSP5 ctor ladder run 3 flagged
  as stalled).
- **Files added:** `docs/routing-gate-writers-study.md`,
  `tools/routing_gate_writers_study.py`,
  `tests/test_routing_gate_writers_study.py`.
- **Verified** (pinned image `zen_arm64`, SHA-256 `b8ba7f41...b8a2c30`, same
  as run 8): both gate floats are written exactly once, at construction time,
  by the per-core initializers as value slots of 0x50-stride tail records
  (32-bit record key 8 bytes below the 64-bit value). DSP4 initializer
  0x42e14: enable +0x628=1.0 at 0x432b8 with key 0x0000, bypass +0x678=0.0
  at 0x43304 with key 0x07c4. DSP5 initializer 0x34d690: +0x628=1.0 at
  0x34db9c with key 0x4fce, +0x678=0.0 at 0x34dbd8 with key 0x4d02. After
  construction the run 8 dispatch gate reads 1.0/0.0 (effects enabled, no
  bypass). The manager write path is byte-checked end to end:
  `CSimDspMgr::WriteDspCoefFloat` 0xfba10 -> `CSimDSP4Routing` vtable slot 4
  = 0x41334 (0xce-entry 16-byte record scan over `[x0+0x38]`, returns
  entry+8) and slot 5 = 0x41380 (0x1ba-entry 8-byte key scan over
  `[x0+0x38]+0xce0`); both helpers resolve coefficient keys into the same
  record storage the initializer wrote, so the coefficient transfer path can
  rewrite the gate records at runtime. DSP5 control analog: VSubProc 0x34c244
  loads the manager through global 0x9c8480 and reads both gate records
  through it per pass (0x34c2b8), with no hard-coded [x0+0x678] bypass branch
  in its prologue. The tool pins 102 byte-exact anchors (run 8 chain plus
  initializer tails and helper bodies) and decodes every `str` in both
  initializer bodies (capstone), asserting the single-writer property.
- **Tests:** with corpus: 5 passed (0.27 s, `BMC_CORPUS_DIR=<main>/local
  python -m unittest discover -s tests -p test_routing_gate_writers_study.py
  -v`); without corpus 2 pass, 3 skip cleanly. Tool run exits 0 with
  `"ok": true`. Siblings: run 8 routing suite 9 passed, `test_core1_*.py` 57
  (1 skipped), `test_bmc_ipc.py` 4, transfer study 6 (1 skipped).
- **Remains unknown:** whether the stock application ever flips bypass
  (+0x678) nonzero through WriteDspCoefFloat at runtime (needs a caller
  census of 0xfba10 or runtime capture); the full key space of the
  0x50-stride tail records (only the two gate keys per core decoded); the
  loader of global 0x9c8480 (image-rest 0, filled at load); the DSP5 VSubProc
  asymmetry is inferred from the prologue only, not the full body.
- **Best next item for run 10:** census callers of
  `CSimDspMgr::WriteDspCoefFloat` 0xfba10 and classify which record keys they
  write (purely static; answers whether the application can flip the bypass
  gate at runtime), or the still-open DSP5 ctor-table item (reconstruct the
  0x34c0f8 tables to bind 0x460/0x465).

## Run 10 - 2026-11-13

- **Item chosen:** kernel/audio ABI lane, the item run 9's log queued first:
  census callers of `CSimDspMgr::WriteDspCoefFloat` 0xfba10 to answer whether
  the application can flip the bypass gate (+0x678) at runtime. Took it
  because it completes run 9's write-path story with a checkable caller
  census; static only, pinned `zen_arm64`, no keys/encryption/device access.
- **Files added:** `docs/routing-gate-callers-study.md`,
  `tools/routing_gate_callers_study.py`,
  `tests/test_routing_gate_callers_study.py`. Corrected two prose errors in
  run 9's `docs/routing-gate-writers-study.md`: (1) the routing vtable byte
  offsets are 0x10 (0x41334, slot 2) and 0x18 (0x41380, slot 3), not "slot
  4"/"slot 5" — the quad anchors were right, the slot names wrong; (2) the
  DSP5 routing vtable pointer is 0xa52e98 (ctor 0x34c0b8..0x34c0c0 computes
  0xa52000+0xe98), not 0xa520e98. Both corrections are marked in that note.
- **Verified (76/76 byte-exact anchors in pinned zen_arm64, SHA-256
  b8ba7...c30, real tool JSON pasted into the study note):** 0xfba10 has NO
  direct BL callers anywhere in the image (0 hits for 0xfba10/0xfba11; only
  reference is an aligned pointer quad at 0x9e54d0 in the consecutive
  manager-function-pointer table from 0x9e53f8; no adrp+add computes either
  address). It is reached virtually: manager vtable byte 0xc8. Strict
  virtual-call scan (LDR xS,[xR] from a pointer load within 4 instrs; LDR
  xT,[xS,#0xc8]; BLR xT) finds 162 sites, of which exactly 5 load the manager
  global 0x9c8480 nearby — 0x354388/0x3543a0/0x3543b8/0x3543d0/0x3543e8, all
  inside one parameter-apply function at 0x354184 (prologue 0x3541a4 adrp
  x8,#0x9c8000; ldr x8,[x8,#0x480]; ldr x8,[x8]; per-pair ldp x0,x8,[x19];
  ldr x1,[x8,#0x10]; ldr d0,[sp,#8]; ldr x8,[x0]; ldr x8,[x8,#0xc8]; blr x8,
  symbol-field offsets 0x10/0x18/0x20/0x28). Write ABI re-pinned end to end:
  0xfba10(x0=manager, x1=symbol, d0=value) checks byte symbol+0x18, loads
  routing=[manager+0x28], calls vtable byte 0x10 = 0x41334 (0xce x 16-byte
  key scan over [routing+0x38]; wanted key u32[[symbol+0x10]+4; returns
  record+8), stores d8,[x0]; sibling 0x41380 (0x1ba x 8-byte over
  [routing+0x38]+0xce0) is vtable byte 0x18; DSP5 pair 0x34c1a8 (0xa9
  entries)/0x34c1f4 (0x4bb, +0xa90) at its vtable bytes 0x10/0x18, vtable
  0xa52e98 byte 0x20 = 0x34c244. Call-site keys come from symbol
  descriptors, not immediates, so the four gate keys 0x0000/0x07c4/0x4fce/
  0x4d02 are runtime-writable through this path; the bypass gate is not
  frozen at construction.
- **Tests:** with corpus: 8 passed (36.6 s, `BMC_CORPUS_DIR=<main>/local
  python -m unittest discover -s tests -p test_routing_gate_callers_study.py
  -v`); without corpus 3 pass, 5 skip cleanly. Tool exits 0 with
  `"ok": true`. Combined routing suites (`test_routing_*.py`) and the sibling
  families re-run before commit (output in the run summary).
- **Remains unknown:** whether the stock parameter stream ever carries the
  bypass keys 0x07c4/0x4d02 (call shape proven, runtime values not — needs
  the unit or capture); the role of the manager function-pointer table at
  0x9e53f8 beyond holding 0xfba10 at 0x9e54d0 (no adrp+add references
  found); whether any of the other 157 strict slot-0xc8 sites also reach
  0xfba10 (only the five loading the manager global are attributed); the
  symbol-descriptor key space u32[[symbol+0x10]+4 at runtime.
- **Best next item for run 11:** trace the parameter-apply function
  0x354184's callers to name the stock entry that drives coefficient writes
  (static, extends this run's anchors), or take the still-open DSP5
  ctor-table item (bind 0x460..0x465 to the kernel study's DSP5 list
  operands).

## Run 11 - 2026-11-13

- **Item chosen:** lane A1 (load route), the first of the owner's
  feasibility-ordered gaps: bind which stock code actually drives the
  bmc0 CORE1 program-load route, whether any code reads program or
  coefficient state back, and the exclusion flag's scope. Taken over an
  unfinished, uncommitted pass found in this worktree (untracked note/tool/
  test files, no log entry): this run verified every claim in that pass
  against the pinned image, fixed four wrong addresses/attributions and a
  duplicated anchor, added a whole-image negative check, and committed.
  Static only, pinned `b0c1a.bin`, no keys/encryption/device access.
- **Files added:** `docs/core1-load-route-callers-study.md`,
  `tools/core1_load_route_study.py`,
  `tests/test_core1_load_route_study.py`; tool JSON report sample in ignored
  `local/core1-load-route-report.json` (main-checkout local).
- **Verified** (tool exits 0, `ok: true`, 74/74 byte-exact anchors, SHA-256
  `6d954...263154`; every address below re-checked by disassembly or census
  this run): the boot verify routine `0x610010d0` is the image's only
  end-to-end load-route user: reads state word `0x200800d8`, walks per-DSP
  list slots (bound `cmp r4,#6; bls` at `0x6100111c`), resolves every
  destination through `GetDspProgAdrs 0x112f92a` — zero direct BL callers;
  its only image reference is veneer cell `0x61076a82` whose sole direct BL
  caller is `0x61001194` — uploads through manager vtable byte 0x18
  (`0x1135099` wrapper, `movs r2,#1` at `0x1135098`, quads byte-pinned at
  `0x61176490..f0`), then readback-compares every written byte (halfword
  edges from `0x610011ae`, word bulk `0x61001200..210`) against the stored
  list, logging `"DSP%c VerifyProg() = "` (`0x610014f4`) + ` NG(%d)` through
  the log helper `0x61015b76` (its `0x20091280` literal load pinned at
  `0x61015caa`). Phase 2 repeats for DRAM-IO: object table `0x61085ddc`/
  `0x61085de4`, veneer `0x61076a8c` → `GetDramIOProgAdrs 0x112fb75`
  (DSP<6, 8-byte-aligned check verified in the body), vtable byte 0x1c at
  `0x61001156`, `"DSP%c VerifyDrProg() = "` at `0x61001518`. The five
  `SetExeMode 0x1130b6d` call sites `0x610016d8/e4/f0/fc/70c` all go through
  veneer `0x61076aaa` (its only callers) — the boot routine is the stock
  image's only execution-mode programmer. `GetExeMode 0x1130be6` is dead
  (no BL, veneer or word reference anywhere). Strict virtual-call census:
  13/9/6 sites through upload bytes 0x18/0x1c/0x20; outside the boot routine
  they belong to a bounded set of 12 functions (table in the note; two
  attributions corrected this run: `0x610836f8` sits inside `0x610835d0`,
  `0x1129a04` inside `0x112999e`). Coefficient readback is event-driven:
  the only virtual callers of vtable bytes 0x70/0x74 are the register-event
  handlers `0x01131710`/`0x01131740` (regs `0x41100370/374`, ack-by-zeroing,
  results to stats block `0x200a16b8`+0x70/74), reached only through ITCM
  pointer-table words `0x01100194` (index 5), `0x01100244`, `0x01100248`.
  Exclusion flag `0x2008480c`: all ten image-wide literal-pool occurrences
  lie inside the manager writer region `0x1131dbc..0x113517c` (whole-image
  byte scan), load pinned at `0x1131c96`, released at `0x1132ab2/b6`.
  Corrections made to the inherited pass: (1) `StackFillDspProgNop`'s caller
  `0x11324c2` sits inside the vtable byte-0x44 wrapper `0x01132473`, not
  "slot 0x44 helper region"; (2) two enclosing-function attributions above;
  (3) ERAM addresses normalized from a stray `0x0610…` prefix form to
  `0x610…` in note, tool and tests; (4) a duplicated anchor
  (`0x61001194`, listed both as boot-walk and veneer-caller anchor) removed,
  count 75 → 74 everywhere.
- **Tests:** with corpus: 10 passed (735.5 s,
  `BMC_CORPUS_DIR=<main>/local python -m unittest discover -s tests -p
  test_core1_load_route_study.py -v`); after the dedup edit the suite was
  re-run (result in the run summary). Without the corpus: 3 model tests
  pass, 7 pinned-image tests skip cleanly (0.0 s). Tool re-run after the
  edit: exit 0, `ok true`, 74 anchors, no problems.
- **Remains unknown:** what triggers the boot verify routine and when it
  runs (no direct BL callers of `0x610010d0`; entry built at runtime or in
  an unrecovered table, like bmc1's ASGN task in run 7); the semantics of
  the unnamed ITCM walkers (`0x011021fc`, `0x011027b4`, `0x0110e400`) and
  the effect-lifecycle upload callers (`0x61013aa0`, `0x6101ef2e`,
  `0x6103050c`, `0x61034954`, `0x61034c52`, `0x610835d0`); whether the
  verify compare loop's NG path ever fires (needs the unit); the
  `0x41100370/374` event registers' meaning and the pointer-table
  consumer; bmc1 mirrors none of this census.
- **Best next item for run 12:** A1 continuation — trace the boot verify
  routine's entry (who builds `0x610010d0` into a dispatch table) to bind
  when the load route runs, or decode the DRAM-IO verify phase's aperture
  tables (`0x0113a970`/`0x0113a988`) to bound what a resident loader's own
  verify could reuse. Both are static. Alternative: A5 (wave memory and
  interpolation) is the least mapped and most important for the first
  sample-playback target, but is a bigger bite.

## Run 12 — 2026-11-13

- **Item chosen:** lane A1 continuation, the item run 11 queued first: trace
  the boot verify routine's entry (who reaches `0x610010d0`) to bind when the
  load route runs. Took it because run 11 proved the verify routine is the
  image's only end-to-end load-route user but found no direct caller, so the
  "when does it run" question was the last open A1 edge this chain could
  close statically. Static only, pinned `b0c1a.bin`, no keys/encryption/
  device access.
- **Files added:** `docs/core1-boot-entry-chain-study.md`,
  `tools/core1_boot_entry_study.py`,
  `tests/test_core1_boot_entry_study.py`.
- **Verified** (84/84 byte-exact anchors, tool exits 0, `ok: true`, SHA-256
  `6d954…263154`; full JSON output and the key disassembly are pasted into
  the note per the owner's evidence rule): the chain has no dispatch table —
  reset vector `0x1100004` = `0x01100e55` → reset entry zeroes registers,
  configures SCB AIRCR (`0xe000ed0c`, `0xf8ff` mask) at `0x01100e2a..e40`,
  calls `__rt_entry 0x1100ee9` (CPACR `0xe000ed88` |= 0xf00000) and
  `0x1102ceb`, `bx`es into ERAM `0x61000001`, and the reset wrapper
  `0x01100e2a..e48` (reached from `0x011004de`, SP literal `0x1148000` at
  `0x011004e8`) then `bl 0x1102986` — the boot task, which has exactly ONE
  caller image-wide (`0x01100e42`; no veneer, no word refs). The boot task
  divides `0x200800d8` by 1000 (ms uptime), configures/enables SysTick
  (`0xe000e00f`; LOAD `cmp.w r1,#0x1000000`; prio `0xf8`; CTRL 7), logs
  `CORE1 Version/Build` via `0x1134380`/`0x20091280`, arms NVIC IRQ4
  (`strb.w r0,[r1,#0x400]`, r0=0x10, r1=0xe000e006, at `0x01102a2a`), calls
  IO init `0x1101a1a`, then calls the verify routine at `0x01102a3a` through
  veneer cell `0x0113439e` (`movw ip,#0x10d1; movt ip,#0x6100; bx ip` →
  `0x610010d1`) — that BL is the veneer cell's only caller, so the boot task
  is provably the verify routine's only driver. After verify: calls
  `0x61001443` (veneer `0x11343a8` → `push {r4,lr}` at `0x61001442`, no
  other callers), then `wfi`-gates 20 ticks on the counter (`adds
  r0,#0x14`) and later 19 ticks (`adds r0,#0x13`). Resolution of run 11's
  open question: `0x200800d8` is the SysTick tick counter — the handler at
  vector `0x110003c` (Thumb `0x0110292d`, body `0x0110292c`) increments it
  and runs timer poll `0x110284c` + clock gate `0x110336a`; the SysTick
  exception vector `0x1100058` (Thumb `0x01102945`) is a distinct idle
  worker (`0x111f246`, ICSR write). The router-reached path (run 5's byte-1
  `0xFE` at `0x0111ea7c` → `bl 0x1102970`, the scheduler wrapper's only
  caller) also re-enters the SAME boot task (wrapper tail
  `bl 0x1102986`/`b.w 0x110efba` at `0x01102976..82`), so `0xFE` re-runs the
  full load/verify/mode-arming sequence; those are the boot task's only two
  entry paths. Note addresses cross-checked per the owner's rule: all 74
  cited addresses are byte-pinned in this run's 84 anchors, run 11's
  committed anchors, pinned literal words (SP `0x1148000`, the four NVIC/
  SCB literals) or recorded string bytes (`CORE1 Version…`, `%08d: CORE I/O
  Init`); none needed correcting — no earlier-note corrections this run.
- **Tests:** with corpus: 8 passed (5.1 s, `BMC_CORPUS_DIR=<main>/local
  …/.venv/bin/python -m unittest discover -s tests -p
  test_core1_boot_entry_study.py -v`); without corpus 3 pass, 5 skip cleanly
  (pinned-image guard). Tool run: exit 0, `ok: true`, 84 anchors, no
  problems. Sibling suites re-run before commit: run-11
  `test_core1_load_route_study.py` 10 passed (678.5 s), `test_core1_b1_route_study.py`
  13 passed, `test_core1_ef_319_consumers_study.py` 8 passed,
  `test_bmc_ipc.py` 4 passed.
- **Remains unknown:** what peripheral raises NVIC interrupt 4 (armed at
  `0x01102a2a`; handler table entry not traced to a device); the bodies of
  the scheduler wrapper's callees (`0x61070295` is `bx lr` at its pinned
  entry; `0x110bdc4`, `0x110c686`, `0x110efba`, `0x61001442`) — call
  structure verified, semantics inferred; whether a `0xFE` command's second
  full boot-task pass is safe in practice (timers/ISR state assumptions
  unverified); the producer side of the `0xFE` command (still the missing
  peer edge); bmc1 mirrors none of this chain.
- **Best next item for run 13:** decode the DRAM-IO verify phase's aperture
  tables (`0x0113a970`/`0x0113a988`, run 11) to bound what a resident
  loader's own verify could reuse, or take A2 (program reservations): the
  boot walk's per-DSP bound `cmp r4,#6` gives 7 list slots per DSP —
  cross-check against the stock lists the boot task uploads to say which
  slots are occupied in the stock image. Both are static. Alternative: A5
  (wave memory and interpolation) remains the least mapped and most
  important for the first sample-playback target, but is a bigger bite.

## Run 13 — 2026-11-13

- **Item chosen:** lane A1 continuation, the item run 12 queued first:
  decode the DRAM-IO verify phase's aperture tables (`0x0113a970`/
  `0x0113a988`) to bound what a resident loader's own verify could reuse.
  Static only, pinned `b0c1a.bin`, no keys/encryption/device access.
- **Files added:** `docs/core1-dramio-apertures-study.md`,
  `tools/core1_dramio_apertures_study.py`,
  `tests/test_core1_dramio_apertures_study.py`; full tool JSON in ignored
  `local/dramio-apertures-report.json` (worktree local/). The tool/test
  files were found as an untracked leftover from a previous unfinished
  pass in this worktree; this run verified every claim in them against
  the pinned image, fixed four bugs (below) and committed.
- **Verified** (tool exits 0, `ok: true`, 26/26 byte-exact anchors, SHA-256
  `6d954…263154`; real JSON and key disassembly pasted into the note): the
  two "tables" are one contiguous 24-word array at `0x0113a970` with the
  closed form `0x41440000 + b*0x40000 + d*0x100000` (bank b 0..3, DSP d
  0..5), all 24 words checked. `GetDramIOProgAdrs 0x0112fb75` requires
  dsp<6 and 8-byte alignment and selects the array's two halves with r2.
  Bank consumers (whole-image literal-pool census with pool-value check):
  upload/read paths use banks 0/1 (`StackWriteDramIOProg`, `ReadDramIOProg`,
  `StackFillDramIOProgNop`, `GetDramIOProgAdrs`); banks 3/2 are consumed
  only by `SetDramIOMuteCounter`/`GetDramIOMuteCounter` (counter at
  `4+(counter>>3)*8`, bits 19..0). Four 7-word per-DSP literal port tables
  follow (`0x4110{2..9}310/318/300/200` plus raw `0x4110{2..9}400`,
  sixth entry = MDSP). Boot verify phase 2 dispatch: TBB `0x61001128`
  sends DSP0→`0x61085dcc` (tag 0x10001), DSP2→`0x61085ddc` (tag 0x10201),
  MDSP (r4=6)→SRAM pointer `0x20084bb4`, DSP1/3/4/5 to the shared skip
  `0x61001158`; upload via manager vtable byte 0x1c; each object is
  (tag:u32, count:u8@+2, list:u32@+4) with exactly one 16-byte record
  `[word0, len, len, first_source_word]`, and both stock DRAM-IO payloads
  are 16-byte stubs `ffff 7f80 0000 0000` ×2 (`0x807fffff`/`0x00000000`
  pairs) — the stock image boots no real DRAM-IO program. Phase-2
  readback compares against bank 0 (`movs r2,#0` at `0x610012a6`). Phase-1
  TBB `0x610010e2` decoded to targets {0:0x610010ee, 2:0x610010f2,
  6:0x610010f6, else 0x6100111a}, matching the three program-list objects
  `0x61085dc4`/`0x61085dd4`/`0x61085de4` (lengths 0x13e4/0xce6/0xc956,
  i.e. run 11's program lists) — both TBB decodes cross-checked by
  Unicorn single-step, which exposed the static decoder's missing ×2
  halfword scale and unaligned `insn+4` table base.
  `CopyDramIOProgPage 0x0112fdc0` contract pinned: dsp<6, offset/span
  1 KiB-granular, span ≤ 0x3000, per-page command pair through the
  `0x113aa08` port table with bit 16 set, per-page busy-wait on
  `[port[2]+8]` bit 31; sibling `SetDramIOProgPage 0x0112fe9e` writes
  `value|0x80000000` into the `0x113aa24` table at `(offset>>10)*4` —
  the reusable port-protocol shape for a loader's own DRAM-IO transfers.
- **Fixes to the inherited uncommitted pass:** (1) the static TBB decoder
  used `(insn+4)&~3` and byte-scale; TBB here needs the unaligned `insn+4`
  base and ×2 halfword scale (Unicorn-verified); (2) `pc_relative_loads`
  compared literal-pool slot ADDRESSES against targets instead of the slot
  VALUES, so the user census came back empty; also its ERAM region bound
  mixed file offsets with address space (struct.error overread); (3)
  results are now keyed by table NAME (the old dict comprehension expected
  names but the function keyed by values, silently emptying every list);
  (4) `object_records` read `field_0xc`/`source` past the 16-byte record
  into the next record; records are 4×u32.
- **Tests:** with corpus: 9 passed (0.2 s, `BMC_CORPUS_DIR=<main>/local
  …/.venv/bin/python -m unittest discover -s tests -p
  test_core1_dramio_apertures_study.py -v`); without corpus 3 pass, the
  pinned-image class skips cleanly. Tool re-run with `--json` (Unicorn
  on): exit 0, unicorn tables equal static decode. Siblings re-run:
  `test_core1_load_route_study.py` 10 passed (227.0 s),
  `test_core1_boot_entry_study.py` 8 passed (3.3 s), `test_bmc_ipc.py`
  4 passed.
- **Remains unknown:** what physical DRAM-IO region each `0x41440000`-
  based aperture maps to and how the DMA consumes `GetDramIOProgAdrs`
  results; what the stub words `0x807fffff`/`0x00000000` mean to the
  hardware; the `0x4110..400` raw region's semantics (users pinned at
  `0x112ff82`/`0x1130032`, bodies not analyzed); whether any runtime
  path ever writes a non-stub DRAM-IO program; bmc1 mirrors none of this.
- **Best next item for run 14:** A2 (program reservations) — this run
  pinned the occupied stock phase-1 objects (one program each on DSP0/
  DSP2/MDSP); the next step is a census of all seven per-DSP list-slot
  objects to say which slots are free in the stock image, bounding where a
  foreign program can load without disturbing stock state. Static.
  Alternative: A5 (wave memory and interpolation), least mapped and most
  important for the first sample-playback target, but a bigger bite.

## Run 15 — 2026-11-13

(This log's previous entry is run 13; no run 14 entry was committed in this
series — the sibling series' log carries its own run 14.)

- **Item chosen:** lane A2 (program reservations), the item run 13's log
  queued as next ("a census of all seven per-DSP list-slot objects to say
  which slots are free in the stock image") and the sibling series' run 14
  pointed at after closing lane A1 to its static limit. Bounded: the five
  stock upload objects run 13 pinned sit 8 bytes apart, so the reservation
  table can be enumerated and cross-checked against the boot walk's
  dispatch. Static only, pinned `b0c1a.bin`, no keys/encryption/device
  access.
- **Files added:** `docs/core1-program-reservations-study.md`,
  `tools/core1_reservations_study.py`,
  `tests/test_core1_reservations_study.py`.
- **Verified** (tool exits 0, `ok: true`, 24/24 byte-exact anchors, SHA-256
  `6d954…263154`; real JSON and key disassembly pasted into the note): the
  boot verify routine walks 7 reservation slots per phase (bound
  `cmp r4,#6; bls` at `0x6100111c`; loop tail `0x61001278`/`0x6100127c`
  phase 1, `0x61001390` phase 2), r4 = 0..6 = DSP0..DSP5 + MDSP. Phase-1
  TBB `0x610010e2` (table bytes `04 1a 06 1a 1a 1a 08 00` at `0x610010e6`)
  dispatches only r4 ∈ {0,2,6} to object loads `0x61085dc4`/`0x61085dd4`/
  `0x61085de4` (pools `0x610014d4/d8/dc`); phase-2 TBB uploads only
  `0x61085dcc`/`0x61085ddc` + SRAM `0x20084bb4` — so **DSP1/3/4/5 carry no
  static reservation entry and are skipped by both phases**. Entry format
  pinned end to end: header u32 = (count<<16)|(dsp<<8)|phase (count is byte
  +2, read `ldrb r0,[r6,#2]` at `0x6100117e`, gated `ble`), list at +4,
  16-byte records (word0 aperture offset, word1 length, word2 length repeat,
  word3 source). The five stock entries are all count 1, word0 = 0:
  DSP0 program 0x13e4 bytes at `0x41480000`, DSP0 DRAM-IO 16-byte stub at
  `0x41440000`, DSP2 program 0xce6 at `0x41680000`, DSP2 DRAM-IO stub at
  `0x41640000`, MDSP program 0xc956 at `0x41260000` (apertures from
  `GetDspProgAdrs`' 7-word table `0x0113a954` = `0x41480000+dsp*0x100000`
  plus `0x41260000`, checked against the closed form; DRAM-IO bases from
  run 13's closed form). No sixth entry: words `0x61085dec..0x61085e33`
  (18 words) all zero. Whole-image census: each of the five objects has
  exactly ONE word reference — its verify-routine pool — so the boot verify
  routine is the only static consumer of the stock table. The dispatch
  dereferences manager cells `0x20084b8c/ba0/bb4` (IT-blocks from pools
  `0x610014e0/e4/e8`, `cbz` skip, `[vtable+0x18]` phase 1 / `+0x1c` phase 2)
  — all three are zero in BOTH scatter records, i.e. runtime-constructed;
  constructor `0x6100177c` writes the manager vtable address point
  `0x6117647c` into all three (0x14 stride, `[+4]=0x2009be2c`,
  `[+8]=0x61085dec/0x61085e34/0x61085e7c`, `[+0x10]=0`, helpers through
  veneers `0x61076ab4`→`0x1131bb7` and `0x61076abe`→`0x112ca7d`) but has NO
  direct BL/veneer/word reference (same unresolved-entry class as the verify
  routine, run 12). Whole-image scan for other header-form words
  (`0x00010000|(dsp<<8)|phase` followed by a plausible list pointer): the
  five plus 113 others, mostly incidental `0x00010000` words; two structured
  clusters — the MDSP program's own DRAM-IO region records at
  `0x61093578..0x61093650` and a same-shape run at `0x610a1ef8..0x610a1f74`
  (count bytes up to 5, pool-referenced at `0x6102956c`/`0x6102a750..c`,
  consumers untraced) — none consumed by the boot walk.
- **Tests:** with corpus: 15 passed (0.5 s, `BMC_CORPUS_DIR=<main>/local
  …/.venv/bin/python -m unittest discover -s tests -p
  test_core1_reservations_study.py -v`); without corpus 4 pass, 11 skip
  cleanly (pinned-image guard). Tool run exits 0 with `ok: true`. Sibling
  suites re-run before commit: `test_core1_dramio_apertures_study.py`,
  `test_core1_boot_entry_study.py`, `test_bmc_ipc.py` — all OK; the
  `test_core1_*study.py` wildcard and `test_core1_load_route_study.py`
  (10 passed, 222 s) OK.
- **Remains unknown:** whether DSP1/3/4/5 stay free at runtime (run 11's
  upload-site census shows other callers of the same manager upload bytes,
  and the `0x610a1ef8..` lookalike run belongs to an untraced consumer —
  needs the unit or a deeper caller trace); the constructor `0x6100177c`'s
  caller (no static reference; entry built at runtime or in an unrecovered
  table); the bodies of its helpers `0x1131bb7` (only the `strb` zero-store
  read) and `0x112ca7d`; per-slot capacity (the 1 MiB aperture stride bounds
  the layout; no capacity check found in the walk — count byte and lengths
  are the only bounds it reads; silicon capacity unknown); bmc1 mirrors none
  of this.
- **Best next item for run 16:** A2 closure — trace the `0x610a1ef8..`
  lookalike run's consumers (`0x6102956c`/`0x6102a750..c` pools) to say
  whether DSP1/3/4/5 receive runtime program loads through it, which would
  bound where a foreign program can safely live; or take A3 (entry, return
  and the mute gate: what starts a program each sample, how it returns,
  what gates its output), the next feasibility item, which runs 8–10's
  routing/mute-gate work partially opened on the native side. Both static.
  Alternative: A5 (wave memory and interpolation) remains least mapped and
  most important for the first sample-playback target, but is a bigger bite.

## Run 16 — 2026-11-13

- **Item chosen:** lane A2 closure, the item run 15's log queued first: trace
  the lookalike run's consumers (`0x6102956c`/`0x6102a750..c` pools) to say
  whether DSP1/3/4/5 receive runtime program loads through it. Static only,
  pinned `b0c1a.bin` (read from the main checkout's `local/`; this worktree
  has no `local/`), no keys/encryption/device access.
- **Files added:** `docs/core1-lookalike-consumers-study.md`,
  `tools/core1_lookalike_consumers_study.py`,
  `tests/test_core1_lookalike_consumers_study.py`. Run 15's note
  `docs/core1-program-reservations-study.md` edited: the lookalike run's end
  corrected to `0x610a1f78` (the last pair is `0x610a1f70..0x610a1f78`; run 15
  said `0x610a1f74`), the "what is it / who consumes it" open question marked
  resolved with a pointer to this run's note, and the DSP1/3/4/5
  free-at-runtime boundary restated (diagnostic path bound; ordinary-operation
  freedom still needs the unit).
- **Verified** (tool exits 0, `ok: true`, 48/48 byte-exact anchors, SHA-256
  `6d954…263154`; real JSON, full 16-entry decode and key disassembly pasted
  into the note): the run-15 lookalikes are a complete second reservation
  table in the boot entry format — 16 pairs spanning `0x610a1ef8..0x610a1f78`,
  static in ERAM data, covering DSP1/3/4/5 in both phases (phase-0 program
  seeds: DSP1 634 bytes at `0x41580020`, DSP3 390 at `0x41780020`, DSP4
  13,750 at `0x41880020`, DSP5 13,678 at `0x41980020`, each plus small
  6-byte/0xc6-byte records; phase-1 DRAM-IO lists at bank-0 apertures
  `0x41540000/0x41740000/0x41840000/0x41940000`). Its consumers: **seed
  consumer `0x610293b2`** (uploads the four phase-0 seed lists through manager
  vtable byte 0x18 after a 0x3a00 wait through vtable byte 0x8) and
  **`0x6102a608`** (stub pairs through byte 0x18, phase-1 lists through byte
  0x1c, tail-calling `0x610293b2` at `0x6102a662`; also BL `0x6102a478`).
  Both are driven from the diagnostic dispatcher `0x1126a6c` (no static entry;
  same unresolved-entry class as runs 7/11/15) through veneers `0x1134c7c` →
  `CFspDspTest::TestEram 0x6103f4b2` (string `CFspDspTest::EResult
  CFspDspTest::TestEram()` at `0x610c59e8` logged by its error path — this is
  the V-STAGE note's "diagnostic TestEram-associated dispatch") and
  `0x1134cea` → `0x6102a609`. TestEram is called by the qctest state machine
  `0x61080fe0..` (`0x6108104e bl`, `0x61081062 bl 0x6103f49c`), which itself
  has no direct caller, only pointer-table word `0x6117b0f0 = 0x61080fe1`.
  The runtime uploader `0x6102a230` (entered only by `0x6102a48c b`) selects
  vtable byte 0x1c for the phase-1 lists. Manager cells
  `0x20084b8c/ba0/bb4` remain zero in the stock image (scatter), consistent
  with run 15. So **DSP1/3/4/5 do receive program loads outside the boot
  route, but through a diagnostic (qctest/TestEram) path**, not the ordinary
  boot; the boot verify routine remains the only boot-time user of the stock
  table.
- **Tests:** with corpus: 12 passed (6.8 s, `BMC_CORPUS_DIR=<main>/local
  …/.venv/bin/python -m unittest discover -s tests -p
  test_core1_lookalike_consumers_study.py -v`); without corpus 3 pass, 1
  class skips (12 total, 8 pinned-image tests skip cleanly). Tool run exits 0
  with `ok: true`. Sibling suites re-run before commit:
  `test_core1_reservations_study.py` 15 passed, `test_bmc_ipc.py` 4 passed,
  `test_core1_dramio_apertures_study.py` 9 passed,
  `test_core1_boot_entry_study.py` 8 passed.
- **Remains unknown:** whether the diagnostic dispatcher `0x1126a6c` or its
  poll helper `0x11269ba` ever runs during normal operation (no static entry
  for either; the qctest activation question from earlier passes stays open —
  needs the unit); whether the uploads succeed on hardware (call structure and
  argument values pinned; NG paths and the 0x3a00 wait's units unmeasured);
  the meaning of record word2 (`rep`) and word3 (`src`) beyond pinned values
  (run 15's boot-table interpretation reused without independent proof the
  diagnostic path reads them identically); the 6-byte/0xc6-byte small records'
  semantics; bmc1 mirrors none of this.
- **Best next item for run 17:** A3 (entry, return and the mute gate: what
  starts a program each sample, how it returns, what gates its output) — runs
  8–10 bound the native-side routing/mute gates (`+0x628`/`+0x678`), and this
  run's second-table work shows DSP1/3/4/5 program RAM is only touched by a
  diagnostic path, so the remaining A3 question is the BMC-side per-sample
  start/return contract (core1 side of `ff70/ff71` mute state and the mode
  programmer `SetExeMode 0x1130b6d` from run 11). Static. Alternative: A5
  (wave memory and interpolation) remains least mapped and most important for
  the first sample-playback target, but is a bigger bite.

## Run 17 — 2026-11-13

- **Item chosen:** lane A3 (entry, return and the mute gate), the item run 16's
  log queued: bind the BMC-side flag/enable register surface beside the
  already-censused `SetExeMode 0x1130b6d`, whose sibling
  `CBmcDspDrv::SetDspFlag 0x112f4ba` no earlier note traced (its port table was
  named but not decoded in run 13). Static only, pinned `b0c1a.bin` (read from
  the main checkout's `local/`; this worktree has no `local/`), no
  keys/encryption/device access.
- **Files added:** `docs/core1-dsp-flag-study.md`,
  `tools/core1_dsp_flag_study.py`, `tests/test_core1_dsp_flag_study.py`; full
  tool JSON in ignored `local/core1-dsp-flag-report.json` (main-checkout
  local). Run 13's note `docs/core1-dramio-apertures-study.md` NOT edited: its
  `0x4110{2..9}318` prose form is compatible with this run's decode (see the
  new note's correction paragraph); no committed claim in it changed.
- **Verified** (tool exits 0, `ok: true`, 40/40 byte-exact anchors, SHA-256
  `6d954…263154`; real JSON and key disassembly pasted into the note): the
  driver `CBmcDspDrv::SetDspFlag(int, unsigned char, eDSP_EVENT_REF_TYPE)
  0x112f4ba` (string `0x610b8cfc`) is the image's only writer of the per-DSP
  flag ports `0x4110{4..9}318` + MDSP `0x41102318` (table at literal
  `0x113a9d0`, all 7 words verified; stride 0x1000). It packs
  `event<<28 | flag&0x7f` with bounds dsp<7, flag<=0x7f, event<9. Its only
  callers are the two manager wrappers `0x1131bc7` (`CBmcDspMgr::SetDspFlag`)
  and `0x1131bfd` (`CBmcDspMgr::SetDspFlagBit`), both reached ONLY through
  manager vtable bytes 0x10/0x14 (address point `0x6117647c`; zero direct
  BL/veneer/word callers — same virtual-only shape as run 11's `SetExeMode`).
  The wrappers pass event 2 (bool true) or 8 (bool false) and keep a shadow
  byte at manager+0xc. A global-mask pair (`0x112f4a6` OR-set,
  `0x112f4b4` read) over `0x200847f0+0xc` and global port `0x41100004` is
  reached only through vtable bytes 0x8/0xc and one veneer `0x61076aa0` with
  exactly four direct BL callers: the boot verify routine at `0x610016c2`
  (`r0=0x45c5`, immediately before the five `SetExeMode` tuples, all five
  now byte-pinned) and three single-bit call sites in the unresolved-entry
  debug family `0x6102d2e6`. The mask word's initial value is 0 (scatter
  initial-data expansion). No readback of the flag ports exists (no getter).
- **Tests:** with corpus: 8 passed (3.7 s, `BMC_CORPUS_DIR=<main>/local
  …/.venv/bin/python -m unittest discover -s tests -p
  test_core1_dsp_flag_study.py -v`); without corpus 4 pass, 4 skip cleanly.
  Tool run exits 0 with `ok: true`. Sibling suites re-run before commit:
  `test_core1_dramio_apertures_study.py`, `test_core1_boot_entry_study.py`,
  `test_bmc_ipc.py`, `test_core1_lookalike_consumers_study.py` — all OK.
- **Remains unknown:** which of the recovered virtual-call sites at vtable
  bytes 0x10/0x14 actually dispatch on the `CBmcDspMgr` object (the byte-0x10
  site list: `0x11021c0, 0x1102760, 0x110e03e, 0x110e06a, 0x110e274,
  0x1128ca0, 0x1128f20, 0x1128fa4, 0x1128fae, 0x1128fde, 0x1128fe8,
  0x1128ff2, 0x112a666, 0x112a848, 0x113126a, 0x6101ef68, 0x6102f648,
  0x6102fb78, 0x61030578, 0x61030584, 0x61030acc, 0x61034f7c, 0x610839e6,
  0x61083d1e`; byte-0x14 list in the note — the byte-0x10 load pattern is a
  generic vtable layout, so attribution needs the enclosing objects' vtables);
  what the flag register contents do on silicon (needs the unit); when the
  debug family `0x6102d2e6` runs and whether the `0x45c5` mask survives
  ordinary operation; bmc1 mirrors none of this.
- **Best next item for run 18:** A3 closure — trace which virtual-call sites
  at manager bytes 0x10/0x14 dispatch on the real `CBmcDspMgr` object (start
  from the ERAM sites `0x61030560/6c/78/84` and `0x61034cb8`, whose enclosing
  functions `0x6103050c`/`0x61034c52` run 11 already tied to effect
  lifecycle), which would name the stock code path that raises/clears the
  per-DSP flags at effect open/close. Static. Alternative: A5 (wave memory
  and interpolation), least mapped and most important for the first
  sample-playback target, but a bigger bite.

## 2026-11-20 correction (review of runs 1-17; WIP run 18 not merged)

The entries above are kept as written. Where they disagree with the study docs,
the docs win. Corrected in the docs, tools and tests:

- Load route: the virtual-call scan now requires the matched `ldr` to be the
  register's last write. Upload-slot sites are 12/7/6, not 13/9/6. Four sites
  in `0x6103050c`/`0x6103bede` are calls on a non-manager object. "No other
  code uploads programs" and "no read-program function" are withdrawn;
  `CBmcDspDrv::ReadDspProg` `0x0112f74c` exists with no references.
- Boot chain: vector `0x3c` is SysTick, `0x58` is IRQ 6. The boot task sets
  IRQ 6's priority and enables IRQ 6 (not "interrupt 4"). The divide reads
  `0x200800e0` to set the SysTick LOAD. The `0xFE` wrapper does not re-enter
  the boot task.
- Routing: +0x678 is a second enable, not a bypass; the construction default
  0.0 skips the effect call. The DSP5 slot constants are `0x462..0x465`.
- DRAM-IO: the closed form is `bank*0x4000`. The mute-counter setter writes
  bank 3 or 2, the getter reads bank 1 or 2. Phase 2 uploads only DSP0 and
  DSP2 (no MDSP path); the phantom TBB entries are dropped.
- Minor: parser byte-1 set `0xa6, 0xac, 0xad`; `flag_ports` keys; 172 + 5
  instead of 177; the 0xEF "no site compares" claim is now a hypothesis.
- The `local/*.json` reports these entries cite were never committed and are
  not in `local/`. Rerun the tool command in the study doc to get the output.
