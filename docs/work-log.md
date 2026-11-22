# Unattended research checkpoint

2026-11-09, continuing into the overnight session. User-selected remote:
`https://github.com/oscairn/RolandRevEng.git`.

## Repository and publication

The local repository is initialized on `main` in the existing project directory
`bmc-research/`, with `origin` set to the user-provided URL. The remote repository was
created by the user. This environment could not resolve `github.com`; `gh` also could
not connect to `api.github.com`. Therefore remote contents, default branch and private
visibility could not be verified, and no successful upload is claimed.

The GitHub connector was found but is unconnected. The browser access host was
unavailable, and Computer Use approval denied Firefox access without giving a reason.
No authentication or permission settings were changed and no sign-in prompt was left
for the sleeping user.

Before a later push, verify the requested private visibility and fetch any existing
remote history. Do not overwrite a remote initial commit or force-push by assumption.

Tracked files contain analysis tools, original synthetic tests, research prose,
aggregate checks and recovered interface metadata. Vendor binaries, exports, native
disassembly, extracted program/coefficient tables, dumps and personal vault working
copies remain local and are excluded from Git.

## Research delivered

- Independent gain-chain verification against native ARM64 register/pointer def/use.
- An exact dry/wet MAC family compared as complete symbolic output expressions.
- Further header-family and coefficient-reference decoding, with unsupported forms
  retained as explicit limits rather than coerced into a successful parse.
- Fresh constructor-table reconstruction and native memory provenance, correcting the
  previous global tag-2/tag-4 labels.
- A CORE1 RTTI-to-callback trace that distinguishes real dispatch from log formatting;
  it does not supply a demonstrated external upload entrypoint.

Each study document records its exact scope and reproduction command. The original
61,334-packet structural corpus check remains available through `tools/analyze.py`.

No plugin or firmware was executed, no instrument was accessed and no update was
flashed. Arithmetic rounding, timing, physical memory aliasing, host entry and flash
recovery still require evidence before claiming a working custom BMC synth engine.

## Local document state

The Obsidian vault is readable but outside this session's writable roots. Its three
original notes remain unchanged. Updated Markdown and a validated unified patch are
staged under ignored `docs/obsidian/` and `docs/obsidian-update.patch`. Code is entirely
inside the project directory.

## Analysis environment

Final verification: all 42 tests pass with the prepared local corpus. A fresh export
of only staged repository files also passes: 37 tests run and five corpus checks skip
with Capstone installed; without Capstone, dependency-specific checks skip as expected
(25 run, 17 skipped). The index was inspected for binary artifacts, credential patterns,
unexpected file modes, source syntax and broken relative document links. The updated
nine-note Obsidian patch was applied to temporary copies and compared byte for byte.

The local Capstone installation used for full checks belongs to Python 3.13.7.
Depending on shell working directory, unqualified `python3` selected Homebrew Python
3.14 without Capstone. This was a dependency/interpreter mismatch, not a corpus failure.
`requirements.txt` now records the existing dependency; dependency-free tests and
artifact-dependent tests are separated so a clean checkout reports skips correctly.

## November 10 continuation

The next pass moves beyond framing into narrowly supported arithmetic and code emission:

- LFCOMP's `1280/5280` MAC pair now matches complete independent native expressions.
- Two LINEDRIVE four-stage allpass chains match all twelve native stores, including
  subtraction signs. Exact packet contexts remain part of each recovered meaning.
- Mixed-packet stores in these examples capture incoming main values, while arithmetic
  produces new values. The symbolic gain model was corrected and regressions added;
  the previous twelve gain-chain comparisons still match.
- `bmc_subset.py` emits/inversely decodes the exact mix/gain and allpass fragment
  templates. Original JSON examples need no vendor artifact. Corpus checks recreate
  four independently checked stock regions byte for byte. Entry/exit, state/resource
  ownership, audio routing and scheduling are not provided.
- An explicit-policy 2/3/4-byte literal encoder rejects overflow and non-finite values;
  every two-byte encoding preserves its numerical value through decode/encode/decode.
  Its nearest/ties-to-even policy is not attributed to hardware conversion.
- CORE1 incoming queues, a far-call execution-mode veneer, synchronization handshake,
  manager exclusion requirements and stock program transitions have concrete traces.
  Six named test-oscillator controls identify literals in ordinary DSP4 code. Temporary
  transition programs are not misidentified as oscillator kernels.
- Normal `mi078` startup creates `/dev/ttyGS0` BMC IPC input/output workers. The UART4
  factory echo test did not prove this gadget was spare. Existing prepared shell
  packages also open it and can contend for the byte stream; no package was changed
  or installed. The host transport study records the trace and topology limits.
- Exported native arithmetic helpers provide finite-input shaping, feedback, breakpoint
  and voice-notification reference semantics. They have not been assigned new DSP opcodes.
- The bounded operand decoder now admits 41,710 observations, up from 21,178. A wider
  candidate initially admitted 46 extra observations whose exceptional short controls
  merely aliased existing literal bytes; those were removed. UPLIFT_EXCITER's two
  exponential argument/return windows now have native cut points, without claiming
  individual `20a*` instruction semantics or tracing through TRANSIENT's branch.
- The expanded operand layouts expose a weak old metadata association: GASSPH relative
  `0x2a8` predicts a three-byte literal matching its native default, while the prior
  width-four candidate appears to belong to neighboring MS_COMP metadata. Adjacency
  is now labeled as unproved ownership throughout the output, rather than calling the
  numerical discrepancy a firmware revision difference.

The GitHub API connection was retried once in this continuation and still failed.
No push or verification of private visibility is claimed. The Obsidian vault remains
outside the writable roots; updated documents and its patch stay staged locally.

The remaining practical blockers are a Fantom-specific externally callable loader,
resource/audio ownership, more of the ISA and its numerical/timing contract, plus
eventual hardware execution/readback and recovery validation. These findings do not
make an arbitrary existing C++ synth executable on the BMC render DSPs.

Final checks for this continuation: **78 tests pass** with all local artifacts. A
checkout containing only indexed text files also passes all available checks: with
Capstone, 69 run and nine corpus checks skip; without Capstone, 49 run and 29
dependency/corpus checks skip. Syntax, relative documentation links, whitespace and
the staged text/artifact boundaries were inspected. The 16-note Obsidian patch was
applied to temporary originals and compared byte for byte; all four original vault
notes were rehashed and remain unchanged. Vendor artifacts and detailed generated
evidence are still excluded from Git.

## Reviewed three-worker queue checkpoint

2026-11-10. All three workers delivered committed, clean file handoffs and were
confirmed idle before their branches were merged into main. The accepted worker
commits are transport `8e42a7e`, ISA `6c4678c` and kernel/audio ABI `0ecc0fe`.
Integration preserved those commits with three ordinary merges; no conflicts or
history rewriting were needed.

- [Host/CORE1 bridge](host-core1-bridge-followup.md) maps actual outer routes,
  service-specific replies, payload retention and CORE1 SysEx callbacks. CORE1 has
  raw MMIO read/write bodies whose window overlaps the DSP program apertures.
  This corrects any broad claim that there is no memory service. The host peer,
  physical endpoint mapping and safe managed loading remain unproved. The read
  helper's `0x50`-byte stack reservation can be exceeded by its permitted reply
  sizes; the 64-byte count clamp is not a safe-read guarantee.
- [Operand variants](operand-variants-and-macro-boundaries.md) independently match
  CHO_JU106's mono sum and two FETDRIVE cross-destination allpass expressions.
  Incoming A and result B are distinct. Exact operand-record provenance, two
  independent cutpoints and straight-line native windows are required. No general
  decoder/emitter expansion was accepted. TRANSIENT modifies both exponential
  returns before storing them, and six named oscillator literals occupy four
  unsupported packet headers.
- [Kernel/audio ABI](kernel-audio-abi-study.md) traces mutable `ff70/ff71` mute
  controls, shared relocated IO, five actual owner reservations, and effect lifecycle
  order. All-program loading ignores capacity; segmented methods check owner
  capacities and differ in destination rules. A full stock instance/parent graph,
  with live parameter changes in verified finite state, is the smallest supported
  probe design. No standalone executable wrapper is emitted.

Integration reviewed every changed source/test/prose file and independently read
the relevant raw host/native/Thumb instructions and data records. Checks reproduced
the three expression matches, six oscillator anchors, five effect placements,
native/firmware control schedules, mute/load ordering, both SysEx callback pointers,
program-aperture overlap and the reply-size arithmetic. A fresh bounded scan again
found zero direct BL calls to seven named helpers across 75 render-class bodies
through their first return. That negative result does not exclude inlining or
indirect calls.

The new saved-reply decoder initially accepted an unaligned offset with a valid
checksum, despite the observed read helper's alignment check. Integration added the
two-line rejection and a regression for offsets 1, 2 and 3. This is an offline parser
correction; no vendor firmware or handler was modified. Existing decoder/emitter
callers and the IPC exact-row test were checked; no unrelated interfaces changed.

Qwen returned no work to any worker: no draft or self-reported test was accepted.
The documented OMP smoke timeout and command-network EPERM/DNS/TCP restrictions
remain the exact blockers. The earlier cross-task-message approval pause was cleared;
workers then completed offline with Codex and local handoffs. REA provider setup was
not retried, and ordinary Capstone/file observations are not described as REA Evidence.
No approval/input request remains pending.

Final verification in main:

- **98 tests pass, no skips**, using the existing Python 3.13.7/Capstone 5.0.7
  environment and local corpus. All 61,334 packets in 588 nonempty segment
  observations reproduce with zero structural failures; tracked aggregate output
  is unchanged, including the known adjacent-symbol ownership conflict.
- A fresh export of indexed text files discovers the same 98 tests: with Capstone,
  85 pass and 13 corpus checks skip; without Capstone, 64 pass and 34 dependency/
  corpus checks skip. No artifacts or local symlinks were copied into that checkout.
- Source syntax, relative documentation links, whitespace, tracked file modes,
  credential patterns and text/artifact boundaries were inspected. All new binary
  fixtures are original authored instructions/records; vendor inputs/dumps stay local.
- The rebuilt **19-note Obsidian patch** applies with zero fuzz to temporary saved
  originals and reproduces every staged note byte for byte. Its filenames with
  spaces retain tab-separated patch timestamps. All four current vault originals
  still match saved SHA-256 values. No vault write was attempted in this pass.

Reproduction logs, independent disassembly and review records are ignored under
`local/integration-*`; the main README/report and queue status link the final studies.
No Roland target code, hardware, updater, shell payload or production Oscairn code
was executed or changed. GitHub private visibility and remote history remain
unverified because of the recorded command-network restriction; no push was attempted.

The next required evidence is an owned decrypted peer image or an existing
bidirectional stream/ring capture, a unit-specific recoverable entry/readback route,
the permitted manager task and complete state/scheduling context, physical routing,
and hardware measurements of gate behavior, precision and timing. The MMIO reply
size discrepancy must be resolved before treating that service as safe. Normal
ttyGS0 IPC still conflicts with prepared shell payloads. These are explicit blockers
to a runnable engine, not completed hardware experiments.

## Network and local-model verification after reopening

The owner applied the network config patch and reopened Codex. Ordinary command networking
is still restricted, while the new automatic-review execution path permits bounded
approved network calls. GitHub DNS/HTTP succeeds through that path, and the configured
Mac Studio returns an actual authenticated `BMC_RUNNER_OK` through OMP with tools
disabled. No code or research finding was produced by this smoke test. Qwen can now
be used for bounded drafts followed by independent evidence/code review and tests.

The requested GitHub repository was verified private and its remote refs were empty.
The reviewed checkpoint contains only tracked text tools/tests/research; vendor inputs,
raw dumps, credentials and working vault copies remain excluded. Publication uses an
ordinary non-forced push, with a remote-commit comparison after upload.

The first push succeeded, and remote `main` was independently compared with local
commit `e5bc5a6`. The repository remains private. Reviewed filesystem access also
allowed the previously staged Obsidian update: all four originals still matched their
saved hashes, all 19 Markdown notes were written atomically per file, and every note
was verified byte for byte afterward. Original backups and the validated patch remain
local/ignored. No code, vendor artifact or firmware was written to the vault.

## Continued offline pass: startup, lifecycle and oscillator ambiguity

From published checkpoint `5246bce`, independently reviewed and integrated:

- Worker `6308466`, integrated as `5f35157`: both CORE1 reset/scatter/runtime paths
  reach their initializer walkers and service constructors. Exact stack/frame and
  count-width analysis confirms the read-reply discrepancy in both builds.
- Worker `aee4885`, integrated as `efd6869`: generic effect replacement, temporary
  RAMCLR coefficient clearing, DRAM-IO reservation cleanup and DMA wait. Four parent
  numeric effect-entry candidates remain separate from call/timing semantics.
- Worker `86d2698`, integrated as `1553e14`: six independently owned oscillator
  literals match reference fields; two contexts constrain arity uniquely while
  two retain meaningful extension/arity ambiguities. General decoding is unchanged.
- Parent `29e54bf`: five host version-component slots and direct file-backed string
  verification, plus pinned public MC-101 source comparison. Neither establishes
  the missing Fantom stream peer or physical chip identities.

Four bounded no-tool OMP/Qwen analysis requests actually returned through the
authorized Mac Studio endpoint, serialized by a local process lock. Independently
checked useful offsets/slot arithmetic were retained where file evidence agreed;
invented identities, arity assignments, count behavior and reset/fence semantics
were rejected. No generated model code was accepted. Prompts/responses and upstream
source checkouts remain ignored/local. No upstream patcher/probe was executed.

Verification: **111 tests pass, no skips**, with the full existing local corpus.
A fresh tracked-text export passes the same 111 discovered tests with **16 explicit
corpus skips** (95 pass), using Capstone but no vendor artifacts. All new focused
tests and read-only reports were also reproduced during review. Source syntax,
relative documentation links and whitespace checks pass. Logs are under ignored
`local/next-*`. A bounded reproduction script in the host study was executed;
Apple objdump's ignored data-dump address limits were replaced with PT_LOAD reads.

The vault preflight matched saved hashes and found no new-note collisions. Reviewed
file access wrote **10 Markdown notes** (four new, six refreshed), backed up previous
versions and verified all **23 notes** byte for byte. The latest expected hashes are
in `local/obsidian-applied-next-2026-11-10.json`; the earlier manifest/patch is historical.
Only documentation went to Obsidian. Code remains in this project.

The next offline priorities are DRAM-IO clearing semantics, parent entry/return and
issue timing, opaque oscillator-control syntax, and the actual external peer when
an owned image or correlated recording becomes available. No hardware execution,
flashing, device access or shell-payload changes occurred. A runnable custom engine,
complete state reset, physical audio routing and hardware precision remain unverified.

## DRAM-IO, parent control flow and official cross-model firmware

Continued from `ef39d1b` and incorporated the owner's suggestion to download other
Roland BMC firmware. All comparisons are offline; no updater, target or device ran.

- `0e0a79f`: actual CORE1 wait chunk/final-completion behavior, register arithmetic
  and IRQ/callback path. Bounded scatter-data expansion recovers initial done=1,
  registered=0; an independent decoder reproduced the complete output hash.
- Worker `65b13ea`, integrated as `a54e98a`: 92 owner-matched DRAM-IO records,
  low-23-bit address rewrite and the separate native clear loops' excluded start.
  Hardware clearing coverage remains open.
- Worker `5287ec4`, integrated as `16f5b83`: nested organ Od connects the fifth
  DSP1 context; the native DSP4 routing list has 24 segments, beyond the original
  inventory limit. Shifted `00aN` references and four native IO callbacks constrain
  functional order without admitting call/return timing or a universal stereo ABI.
- Common QSPI reader `26b6bbf`, integrated as `a05ce1a`: bounded two-member C1A
  container inspection, original ranges/hashes and explicit synthetic-view identity.
  No inferred zeros fill an unbacked ITCM gap. Member checksum fields remain
  observed values; a simple additive sum does not validate the SDRAM member.
- MC-101 worker `851ec7a`, integrated as `0cb5a37`: official v1.82 download,
  exact 324-byte Fantom MMIO prefix/epilogue, wait body differing only in three
  BL relocations, and a 44100 scaling constant versus Fantom's 48000.
- JUPITER-X worker `c13945c`, integrated as `efba6ee`: official v3.03 download,
  exact 158-byte RAMCLR and 14-byte rewrite windows, eleven list segments with
  two record spacings instead of Fantom's four. Original-member offsets were
  independently checked. A truncated documentation hash was corrected before merge.

The official ZIPs, tar updates, C1A/C0A components, extracted members, source pages
and local manifests stay under ignored `local/crossmodel/` and worktree scratch.
Their identities and actual shared/different code are recorded in the studies.
Identical crypto header mode/key indices do not establish identical keys.

Two additional no-tool Qwen drafts returned for wait and clearing arithmetic.
Useful mechanical observations were independently reproduced; incorrect overflow,
counter rationale and range arithmetic were rejected. No generated code was
accepted. Exact cross-model comparisons did not require Qwen.

Validation: **132 tests pass with no skips** using the full local artifacts.
A fresh tracked-text checkout discovers the same 132 tests: **111 pass, 21 corpus
checks skip explicitly** with Capstone present and no copied vendor inputs.
Focused checks, report CLIs, original byte-window hashes, syntax, relative links,
tracked-text boundaries and whitespace were reviewed. Logs are ignored under
`local/third-*`; no production Oscairn code or existing shell payload changed.

The vault update checked the latest saved hashes, found no collisions, backed up
changed notes and wrote eight Markdown notes (five new, three refreshed). All
**28 notes** match their staged bytes afterward. The latest hash manifest is
`local/obsidian-applied-third-2026-11-10.json`; earlier manifests/patches remain
historical. No scripts, images or vendor bytes went to the vault.

Next: use the two preserved model images to constrain DRAM-IO counter/source
semantics and render condition/return timing. Full hardware state clearing,
physical routing, permitted manager task entry and the external Fantom peer still
block a runnable engine. Shared code and passing offline checks do not establish
firmware compatibility, a safe live read bound or successful hardware execution.

## Conditions, owner contracts, key provenance and Fantom access

Continued from `788a0f1`. The main checkout reviewed isolated worker commits and
reproduced their focused checks against the retained artifacts:

- Condition/return `60749b5`: four native predicate inputs match exact DSP
  fields; `00f8` has no explicit PC operand in the scoped packets. Hardware
  condition bits, return storage and timing remain unassigned.
- Task context `3f6cbf4`: normal startup registers RXDT/ASGN through software
  IRQs, with actual priorities and queue gates. These are not established OS
  threads or a proven safe custom callback/loader entry.
- Owner/clear interface `1510a1f`: JUPITER-X constructors explain eleven manager
  owners and two layouts. Counter access and global clear are distinct APIs;
  clear units, shared completion synchronization and per-instance safety are open.
- Official SH-4d v2.00 and TR-8S v3.00 `b69b6df`: preserved downloads/manifests,
  another split CORE1 comparison and a package with only encrypted CORE0 and
  initialization data. Shared code does not prove compatible hardware maps.
- Key-provider `33d237a` and material scan `6227df8`: no confirmed key/provider
  in seven readable images; no documented MC-101 ROM copy in 27 scoped objects
  totaling 146,004,684 bytes, including all retained tar components and five
  verified initial-data expansions. Unknown/transformed keys are not ruled out.
- Access audit `3b09159`, writer follow-up `93de9b2`: stock qctest contains a
  login-shell endpoint, but mode 3, effective UID and usable terminal remain
  unproved. One concrete mode writer was identified among recognized references;
  its direct callers pass 0/1/2. This is not an all-writers/unreachability proof.
  The actual mi078 I2C path and MMC boot autodetection correct older assumptions.

Root comparison `7696c65` pins six C0A containers and measures distinct nontrivial
eight-byte blocks inside exact validated payload bounds. Fantom bmc0/bmc1 share
14,335 blocks; each other model shares 8,124–15,985 with bmc0. Under the reported
ECB scheme this supports testing a recovered MC-101 key against Fantom. It is
not key recovery or plaintext validation. The public decryptor depends on an
external ROM dump absent from the retained checkout; its reported B6 table slot
is `012034c0..012034d7`, not a verified Fantom/i.MX read address.

Direct OpenPGP header inspection also confirms the stock update's encoded S2K
count byte is `ff` (65,011,712 input bytes), correcting the old `c8` wording.
No update plaintext, consumer, passphrase or BMC decryption was recovered.
Retained GPL uboot/linux/imxboot tars were hash-checked and preserved locally;
their outer ZIP and exact deployed build equivalence remain unverified.

One bounded no-tool OMP/Qwen review returned for the cross-model checker. Its
mechanical observations were checked against source/tests; its statement that
only synthetic tests exist was rejected. No generated code was accepted.
The installed pyelftools 0.33 dependency is now declared for ELF reproducibility;
no installation or provider configuration change was needed.

Validation: **157 tests pass, no skips**, with full local artifacts. A clean
tracked-text export discovers 157: **129 pass, 28 artifact checks skip explicitly**.
After the bounded writer follow-up, its two affected checks were repeated against
the corpus and clean export (two pass locally; one pass/one skip without the ELF).
Syntax, relative links, tracked-text boundaries and whitespace were checked.
Logs and review outputs remain under ignored `local/fourth-*`.

The vault preflight matched all 28 prior managed notes and the newly managed
passphrase note. Seventeen Markdown notes were written (eight new studies and
nine corrections/refreshes), with prior text backed up and all **37 notes**
verified byte for byte. The current manifest is
`local/obsidian-applied-fourth-2026-11-10.json`; earlier patches/manifests are
historical. Code and all vendor artifacts remain in the project, not the vault.

Next evidence is an applicable BMC ROM/runtime or peer artifact, or a proven
console route, alongside further condition/return and clear-engine semantics.
No live device, target code, updater, shell package, flash writer or exploit was
run or changed. Recovery, secure-boot state, physical routing and render timing/
numerics remain unverified; there is still no runnable custom BMC engine.

## Outbound flow, clear IRQ identity, factory dispatch and stereo tap semantics

Continued from `9ea3262` at the owner's request. Three isolated workers returned
commits; the main checkout reviewed their code, ran focused tests and inspected
the relevant native/firmware windows independently:

- Factory UI `e6b6270`: 34 initialization copies resolve the intro pointer and
  33 test rows / 28 unique objects. Actual vtable dispatch is connected to the UI
  loop. Modes 0/1/2 clear the intro and select groups; case3 deliberately does
  neither. No enabling mode3 path is recovered. Mode0's additional installed
  daemon side effect is documented, with no activation procedure recommended.
- Clear completion `c1a942c`: event17 hex joins callback slot `200a1900` to
  vector `01100180` / IRQ80. Registration precedes priority/enable/mask setup;
  the handler reads/zeros status, snapshots it, increments a counter and invokes
  the installed callback. Raw portal access gives per-element selector evidence,
  not a proof of bulk-clear units or named IDM/EDM Boolean mapping. Integration
  additionally rejects external-vector identities beyond the supported IRQ range.
- Stereo taps `bee7f67`: exact TS808 controls/extensions `044f/0000`, `454f/0004`,
  `048f/0000`, `458f/0004` match six native arithmetic stages with live coefficients
  and exact state-record provenance. Integration corrected one documentation PC
  from `20866c` to the actual D-register load `208668`. No decoder/emitter change,
  global register mapping, numerical or scheduling claim was accepted.

The root outbound study follows the service-reply veneer to type3 packet words,
the 511-usable-word software queue, TXDT task2/IRQ230 and the 63-usable-word shared
ring. Its reported free-count includes the sentinel slot. Failed-attempt counters
are not dropped-message counts; queue-full rejection and four tight full-ring
retry loops prevent treating local completion as a universally lossless protocol.
External conversion, peer identity and safe manager ownership remain missing.

The same pinned MC-101 revision reports different boot-ROM hashes in its README
and ROM study. Both identities are now searched as author-reported candidates;
the scanner explicitly refuses to authenticate either. Rerunning the 27-object /
146,004,684-byte scope still finds no documented ROM copy or actual key candidate.
No decryption or arbitrary key guessing occurred.

One no-tool OMP/Qwen review returned in 98 seconds. It raised useful coverage gaps
in the queue checker; integration added explicit success-counter/peak and complete
free-count instruction anchors, then repeated the affected tests. Its claim that
the prose had already acknowledged those checker gaps was unsupported and was not
accepted. No generated code or unverified model-derived address was used.

Validation: the integrated **174-test suite passes with no skips**. A clean
tracked-text export discovers the same 174: **140 pass, 34 artifact checks skip**.
After the checker-anchor refinement, its three tests passed again locally, with
two pass/one skip in the refreshed clean export. Report CLIs, Python syntax,
relative links, tracked-text boundaries and whitespace were checked. Detailed
logs, native traces, model input/output and reports stay under ignored `local/`.

The vault preflight matched all 37 saved note hashes. Four new studies and ten
refreshed notes were applied as Markdown only, with backups and **41 notes**
verified byte for byte. The current manifest is
`local/obsidian-applied-fifth-2026-11-10.json`. Code and all vendor bytes remain
in the project. Earlier manifests and patches are historical.

Still open: a verified Fantom execution/recovery route, actual CORE0/ROM/peer
evidence, general ISA/register semantics, clear-count/domain rules, owner-safe
state transitions, physical audio routing and hardware timing/precision. No
instrument, plugin, updater, shell package, probe or flash operation was executed
or changed; these findings do not constitute a runnable custom synth engine.

## Envelope selectors, memory naming, feedback variation and a semantics ledger

Continued from `c56b1ed`. The main checkout integrated and reviewed three isolated
worker commits plus an independent coefficient-envelope study:

- Official build `03769cc`: a fresh direct Roland v1.08 ZIP is byte-identical to
  the retained corpus. Its two nested tar inventories and selected member hashes
  close source-to-qctest provenance. Current support HTML says JUL2026; checked
  older detail links returned not-found and supplied no alternate build. The known
  37-record QSPI resource master matches all 29 bmc1 C1C payloads plus eight extras;
  it is not a newly found Linux recovery image. Four existing factory tests passed
  on the fresh extraction. Integration independently checked ZIP/qctest/manifest
  hashes and the actual support text.
- Domain names `988ab16`: the diagnostic's monitor labels join false/IDM and
  true/EDM at software level. Its duplicated control-register read remains visible
  and appears in peer firmware too. Native access/clear stubs and the separate CPU
  ITCM checksum diagnostic do not resolve physical domains or bulk-clear units.
  Integration excludes candidate loads spanning the unmapped ITCM/ERAM gap.
- Feedback variation `cb5fd40`: two later TS808 contexts match 12 native arithmetic
  definitions, 16 state accesses and 12 coefficient loads. Products precede stores
  of unchanged inputs; the two first/second MAC stages keep different contributions.
  Equal coefficients on ports3/7 explicitly leave source selection unresolved.
  Integration found and fixed a retained-source checker edge: a destructive FMUL
  destination could overwrite the supposedly preserved input. The checker now
  includes that instruction in its alias-preservation check, with a counterexample.

Root study `27bc6d8` traces live coefficient envelopes separately from program
literals: bank capacities/stride, kind6 symbols, generic dispatch that can bypass
the envelope, EnvTC's 16 selectors, manager wait/exclusion and six IRQ65..70 paths
sharing completion bit1. Selector10 means nominal12 ms in the native table's
44100-based calculation, not a calibrated Fantom duration. The native manager's
normal operating-query path returns false and cannot validate hardware completion.
The control-semantics ledger consolidates existing exact arithmetic proofs and
unsupported forms without extending the decoder or emitter.

One bounded no-tool OMP/Qwen review returned in 61.3 seconds. Integration checked
its ABI/selector observations and added explicit flag-base/load/store anchors in
response to a real coverage gap. Its assertion that the event-reference2 setup was
absent overlooked existing checked instructions and was rejected. Source table
values were inspected directly; no generated code or model-only hardware claim
was accepted. Prompts and responses remain ignored/local.

Validation: **191 tests pass with no skips** against the full local corpus. A
clean tracked-text export discovers the same 191: **152 pass, 39 artifact checks
skip explicitly**. Focused counterexamples, report CLIs, native windows, syntax,
relative links, tracked-text boundaries and whitespace were reviewed. Detailed
outputs are ignored under `local/sixth-*` and named study reports.

The vault preflight matched all 41 previous hashes. Five new studies/ledger and
eight refreshed notes were applied as Markdown only, with backups and **46 notes**
verified byte for byte. The original ISA note's accumulated status prefaces were
consolidated into a short current index; its historical findings remain. Current
manifest: `local/obsidian-applied-sixth-2026-11-10.json`. Code and all vendor
artifacts remain in the project; prior manifests/patches are historical.

No key, alternate factory activation or readable recovery/CORE0 peer was recovered.
Hardware timing, precision, ownership-safe transitions, bulk-clear units and a
verified live entry/recovery route remain open. No target/plugin/device/update,
flash operation or prepared shell package was executed or modified. This checkpoint
adds reproducible offline semantics and interfaces, not a runnable custom engine.

## Functional fragment emulator checkpoint — 2026-11-10

Continued from `51a92ef` with three isolated workers and local OMP/Qwen support.
The new `bmc_emulator.execute_fragment` steps actual packet bytes for the strict
60-byte dry/wet and 82-byte allpass profiles. It validates complete streams and
all input maps, rejects missing/non-finite values and unknown forms, uses old-port
arithmetic/stores, commits packet writes locally and returns independent snapshots.
Caller maps are preserved on success and failure. No whole-template symbolic
predictor is substituted for packet execution.

Independent tests pin the actual four stock byte spans and full image/program
identities, rerun the native polynomial proofs, compare every eight-port trace
and all stores, and carry the two real LINEDRIVE allpass outputs directly into
its real tail. The corpus tests made 33 fragment calls across asymmetric vectors,
sequential purity checks and adjacent-fragment composition. No plugin/native
sample processing or device was executed.

Original audio demonstration: 12,000 frames each of a mono allpass impulse and
stereo dry/wet tones. Explicit host history/delay wiring supplies inputs; this is
not reconstructed stock state cadence. Float impulse energy is 0.25 and the mix
reference maximum error is zero. WAV headers/payloads and summaries were inspected.
48 kHz and PCM16 are software output choices, not BMC calibration. Outputs stay
ignored in `local/seventh-fragment-demo`; no listening claim is made.

The complete-program inventory verifies all 75 paired render descriptors and
compares five primary streams. LINEDRIVE is the next target, leaving 42 whole
packets outside exact fragment admission plus parameter/history/wrapper contracts.
FETDRIVE has 51 unadmitted packets and unresolved header forms; shorter CHO/GATE
streams are not easier by size alone. Structural decode is not execution coverage.

Qwen returned three bounded drafts/reviews. The initial large implementation
request timed out; a smaller core-only request with per-run thinking disabled
returned code. Review accepted only its useful packet-loop/copy/trace structure
and corrected tag, IO, target-address, extension, store-commit, bytes, uninitialized
and numeric-boundary defects before execution. Independent tests were authored
before acceptance. The oracle review's unsupported same-chain aliases and trace
objections were rejected; its state-boundary suggestion led to the real adjacent
composition test. Target-review range arithmetic was checked, while invented
ranking/flush/scheduling conclusions were rejected. Prompts, outputs and correction
ledgers stay ignored/local; no persistent provider configuration was changed.

Validation: **212 passing tests** with the local corpus: a 207-test full discovery
run plus all five newly integrated corpus tests. A clean tracked-text export
runs all 212: **167 pass and 45 artifact-dependent tests skip explicitly**.
Core/demo tests require no vendor bytes or Capstone. Relative Markdown links,
tracked-text boundaries and whitespace checks pass. No CORE0 key, verified hardware
entry/recovery route, complete stock-effect emulator or hardware engine follows
from this functional milestone. Silicon precision, timing and native-plugin audio
remain untested.


The bounded LINE prefix follow-up checks four width-3 fields at `14/17/24/27`,
with defaults `0/0/1/1`, against eight native records. Only `14/24` have identified
native ownership. Two actual store destinations and native input-mix expressions
are anchored; split-field counterexamples show why equal defaults do not prove
aliases. Outgoing port state, store timing and the two unowned-field relationships
remain unresolved; no extra opcode or fragment was admitted.

Vault preflight matched all 46 previous hashes. Seven Markdown files were written
with backups and atomic per-file concurrent-edit checks; **49 notes** verified
byte for byte. The original ISA status now links the interpreter, validation and
complete-program inventory. Current manifest is
`local/obsidian-applied-seventh-2026-11-10.json`. Code, WAVs, reports and vendor
bytes remain in the project. No live action, updater, flash or prepared shell
package was executed or modified.


## Roland vault organization — 2026-11-10

At the owner's request, moved all 52 Roland research and related planning Markdown
notes from `Projects/Oscairn` into `Projects/Oscairn/Roland`. This includes the
49 previously managed notes, the engine overview and two related planning/draft
notes. All prior managed hashes matched; every source was backed up and all 52
moved files verified unchanged. A no-clobber hard-link/unlink move preserved the
contents and refused destination collisions. No non-Markdown file was moved.

All moved titles are unique across the 553-note vault. The 67 title-based links
to these notes remain resolvable, and no explicit old-path note link required
rewriting. No canvas/base reference to the old note paths was found. Original
research, code, generated audio and vendor bytes remain in the project. Latest
location/manifest: `local/obsidian-location.json` and
`local/obsidian-applied-roland-move-2026-11-10.json`; old sync scripts/manifests
are historical and must not be reapplied to the old folder.

Continued complete-effect work in three independent scopes: LINE parameter
literal ownership/grouped writes, native shaping/quantization, and circular
state/history cadence. Strict interpreter admissions remain unchanged until each
new context has independent evidence.

## Conditional LINE reference and broader firmware check — 2026-11-10

Continued from `18cf845` after the Roland folder move. Three isolated workers
checked parameter groups, native numeric kernels and native state. Root reviewed
the source, integrated the changes and built a conditional original-signal pipeline.

- The native parameter manager updates one first-record representative while the
  firmware loops a descriptor's count with 12-byte records and one saved float.
  Actual SetAlg groups connect EC/F0/118/11C and E6/E9/112/115. The early input
  pairs14/17 and24/27 remain unresolved. A bounded static inventory includes 665
  native and 616 firmware candidates, with known rational positive controls but
  no matching early-prefix group. Runtime/separate writes and other layouts remain
  outside that negative result. Integration corrected literal-call tracing to reject
  intervening branches/returns, with original synthetic regression instructions.
- The native ring is 2048 doubles with physical index `(address+P-O)&7ff`; a separate
  core sync advances O after routing/DRAM-IO. All 46 callback indexed accesses are
  accounted for, including two pre-scaled-index accesses the older tracer missed.
  Twelve prior-write/read relationships hold with fixed P, one step and no overwrite.
  Shared core zeroing is not an instance reset. Prior smoother q at 3/6 must remain
  separate from the post-rational current factors 27/28.
- A pure channel oracle checks native signed64/fixed32 conversion, wrapping shift9,
  strict mode/sign selection, clamp constants, float32 live coefficients, fused
  smoothing and rational arithmetic. Original counterexamples distinguish a changed
  quantizer bin under reassociation, one-ULP fused/unfused results and signed shift
  wrap. It requires Python 3.13+ math.fma and declares an IEEE policy, excluding
  conversion exceptions/unknown FPCR behavior. Review also added destructive-alias
  guards to the synthetic sign/smoothing recognizers. No DSP admission was added.
- `render_line_reference.py` calls that host oracle, executes the two strict allpass
  chains and mix tail, and performs explicit conditional native ring steps. Its
  2056-frame sequence matches separate direct delay equations exactly through wrap.
  The 12000-frame WAV has peak 0.0998168982 and max factor 0.0248665508. Header,
  payload and JSON were checked; independent state review found no issue. The
  unknown prefix/return/mute bytes are not executed. Experimental controls, fixed P,
  cold ring and one step/frame are explicit fixtures, not measured parent cadence.
- Downloaded official AX-Edge 1.11 and JUNO-X 1.12 archives, pinned parent/member
  hashes, checked both C1A CRCs and scanned all 10 tar members within documented
  bounds. JUNO-X has all three exact Fantom comparison windows; AX-Edge has none
  of those exact windows. Their CORE0 payloads share 13659/15780 nontrivial blocks
  with Fantom bmc0. No reported ROM identity, key-table/B6 address literal or key
  candidate was obtained. Unknown compression/ROM revisions and transformed key
  material remain outside this raw scan. No decryption or access-route claim.

Three bounded no-tool Qwen reviews returned through the existing Mac Studio
profile with per-run thinking disabled. Their observations were checked against
source and independent tests. Wrong constants, missing-right-mode claims,
invented alias/grouping and four false ring contradictions were rejected. No
model-only opcode, register identity, state cadence or hardware claim was accepted.
Prompts, reports, raw bytes and audio stay ignored/local.

The current vault update targets `Projects/Oscairn/Roland`. All 52 moved-note hashes
matched, five new studies were added and ten Markdown files written with backups
and concurrent-edit checks. All 57 notes verified byte for byte; new-note creation
also refuses collisions atomically. The keyboard-planning note gained a short
historical-status preface pointing at later access/recovery corrections, preserving
its original text. Current location/manifest is `local/obsidian-location.json` /
`local/obsidian-applied-eighth-2026-11-10.json`. No code or audio went to the vault.


Validation: **243 tests pass with no skips** against the complete local corpus
(65.093 seconds). A clean tracked-text export runs the same 243 tests: **191 pass,
52 artifact-dependent checks skip explicitly**. Pure/reference tests run without
vendor bytes; the FMA oracle requires Python 3.13+. All relative tracked Markdown
links and whitespace checks pass. WAV headers/frame payloads, fixture summaries
and tracked-text/vendor boundaries were inspected. Detailed results are under
`local/eighth-*`; no broader repeat is needed after documentation-only edits.

A complete stock DSP byte stream, arbitrary synth compiler, CORE0 decryption,
verified access/recovery route and silicon timing/precision remain unimplemented
or unverified. No plugin, target, updater, flash, MMIO probe or prepared shell
package was executed or modified.

## Scratch transfers and return placement

The 80-byte dry/wet profile adds the stereo store and reload pair from LINE
and FETDRIVE. Both callbacks reuse the same two native constructor records
for the writes and subsequent reads. The corpus test checks the record and
ring provenance, output expressions and packet results. The conditional LINE
WAV is byte-identical after replacing host scratch writes with the interpreter's
stores. The primary-program inventory now leaves 40 LINE and 49 FETDRIVE
packets. The co-issued output and `00f8` packet remains outside the profile.

The descriptor-checked return inventory found 79 base-word occurrences across
75 primary streams. Two confirmed family-3 placements in JDMLT_B are internal
to its longest segment. Another two internal placements have unresolved
headers. The scan establishes placement. Return destinations, execution of
successors and co-issue behavior require further evidence.

Qwen's bounded review highlighted malformed lengths, aliased indices and
state preservation for tests. Its proposed hardware aliases and bus effects
lacked evidence for this logical-cell model. The synthetic and corpus tests
cover the accepted addresses and reject swapped, duplicated, out-of-range
and trailing operands. Seven Roland vault notes were updated and all 57
hashes verified.

The full local suite passed all 246 tests. Focused emulator and emitter tests
also passed after tightening the scratch profile's input validation.

## JDMLT_B continuation evidence and stereo input

Native JDMLT_B SetAlg and SetSequence connect the render list, the
width-two field at `8018`, and the three calls through the four-entry
native table. The four function bodies load constructor records tied to
transfer operands in distinct DSP regions. The first callee writes the
ring cell named in the packet after the `208` return candidate. The
second writes the cell named by a transfer co-issued with `00f8` at
`332`. The match `43c2 * 2 = 8784` is a separate candidate transfer
from the `0080` packet to the terminal site. The continuation source
and issue order are still unresolved. Qwen incorrectly assigned the
first pool word to a family-1 ALU operand. The checked width-three ALU
operands start at pool offsets 2 and 5.

The emulator now steps the stereo input packet from both observed banks
and the conditional reference WAV remains byte-identical. The bounded
`4822` scan covered 12,365 native render packets and 36,793/12,176
framed CORE1 packets. Its four native and ten bmc0 occurrences all have
literal values `0,0,1,1` across the two adjacent arithmetic packets.
bmc1 has no occurrence in this inventory. Counts include repeated
segments and do not supply independent parameter variations. The
scan is retained locally as `local/tenth-prefix-corpus.py`.

The full local suite passed 250 tests. The focused selector tests also
passed with the final SetAlg and native output-use anchors. Seven Roland
notes were updated and all 57 verified.

## Fantom LINE placements and original one-pole execution

The pinned bmc0 render list provides all five LINE owner placements.
The reader checks program hashes, packet boundaries and the recorded
DM and coefficient reservations. It uses actual transfer operands to
bind input slots, smoother history, allpass state, wet inputs and scratch
stores. In particular the firmware right smoother reads base plus 6
and writes plus 5, unlike the desktop fixture's 7/6 pair. The five
placements match the desktop fixture through wrap. The 12,000-frame
DSP4 render is byte-identical to the previous WAV.

The original one-pole fixture assembles two 80-byte variants. The host
alternates them and each variant reads the previous output and stores
the next. An asymmetric impulse sequence checks the state carried by
the packets. Separately, the stock readback comparator checks one
578-byte logical segment and identifies the opening mute-bit-only case.
The runtime owner and physical capture route still require independent
hardware evidence.

Qwen's review was checked. It confused IO addresses with wet memory,
assumed global relocation arithmetic, and suggested the opposite
history relation. The implementation uses exact half-open slices,
literal operand identities, and read=write+1 in the reference model.
All 255 tests passed with the local corpus. Four Roland Markdown notes
were updated and all 57 verified.

## Asymmetric input-mix literals on JUPITER-X

The expanded scan found two `4822 / 1940` packets with `(1, 0)` literal
pairs. Both belong to the same JUPITER-X list at `61218324`, in relocated
segments. The setup path supplies that list to the DSP manager. This rules
out a universal equality requirement for the encoded pair. The two copies
share one context and do not establish which ports hold the result. The
BITCRUSH native callback gives a separate weighted-sum comparison for
`4812 / 1500` with genuinely different literal values.

The renderer now models the two native mix coefficients explicitly and tests
that they only affect the wet path. Its default Fantom WAV is byte-identical
to the earlier fixture. No new instruction entered the strict interpreter.
All 258 tests passed with the local corpus. A clean export passed 199 tests
with 59 artifact-dependent skips. The ordinary OMP attempt failed DNS. The
network-enabled retry returned a Qwen review, which suggested seeking an
asymmetric context. It overclaimed what literal references and main-port
store ordering establish. Those observations alone do not show that a
referenced literal contributes to the result or that the LINE auxiliary
stores capture an incoming value. No generated code or semantic claim
from the review was used.

## Weighted-mix ports and a LINE prefix candidate

TRECHO provides the independent `4812 / 1500` output store and confirms it uses
the previous A/I1 pair when it co-issues input loads. BITCRUSH's unequal
constructor coefficients fix the native weighted-sum term order. BINHALL
independently ties unequal width-three literals to a port-5 result. BRHL traces
`2424 / 0004` into the next `afe4` store. LINE's `4822 / 1940` shares the nonliteral
bits of the TRECHO form and now has a falsifiable B-port hypothesis. UPLIFT
EXCITER supplies a port-3 store and an independent I1 term for the neighboring
`3464 / 0002` long operation. LINE's paired extensions `0004/0004` give a
candidate shared B addend across both channels. Full LINE prefix state and
silicon execution remain open.

OMP/Qwen returned a bounded review. It correctly flagged the opaque BITCRUSH
interval. Its generic call for a BITCRUSH trace was narrowed to a JUPITER-X
observation of the exact target form with unequal literals. The symbolic
comparisons were checked directly and no generated code was used.

## Executable stock-mix prediction and quantizer boundaries

The stock JUPITER-X probe reads both relocated copies and predicts `0.25` at
the following B store for unequal inputs `(0.25, -0.125)`. The experimental
Fantom render uses the original four stock literals. All five bank outputs
match the native-mix reference through ring wrap. The 12,000-frame WAV is
byte-identical. No hardware trace entered the comparison.

The LINEDRIVE quantizer study checks both packet windows and separates the
transfer-family `b9b2` from the exceptional `ac99`. BITCRUSH contains two `ac8e`
packets and 16 native fixed32 conversions, which prevents a one-to-one match.
FETDRIVE uses the same native fixed shift by nine with `9c59/9ed9` in its
corresponding DSP windows, providing another encoding to compare.
Qwen reviewed the argument and proposed an asymmetric capture. Its claim
that the native mix treats the two inputs independently is contradicted by
the native shared term at `2df898`. No generated code was used.

## FETDRIVE through the first shaped store

Native source-field binding and register preservation connect each FETDRIVE
mixed-input reload to the first post-quantizer T store. The native clamp,
distinct affine constants, square and post gain are checked end to end.
The Fantom's five relocated copies have a drive scale of `1/256` and stored
post gain `0.9187498092651367`. Desktop DSP literals use approximately
`0.00154763` and `1`, respectively. The operand brackets still leave the
two exceptional controls and their state effects unresolved.
Native `SetAlg` independently writes `44100 / rate` to both post-gain fields.
The Fantom's stored post gain agrees with a 48 kHz divisor within one literal step.

Qwen reproduced the native order but overstated what the correspondence
establishes about the DSP pipeline. The retained conclusions are from the
checked byte and native dataflow evidence. The hardware plan now uses the
Fantom-07 as the sole physical target.

## VMCP and RING limiter evidence

VMCP's standalone `9ed9` is bracketed by native stores around a bipolar clamp
with independent pre-scale and post-bias literals. RING independently brackets
the same native clamp across a co-issued `9ed9` context. VMCP's later native
shifts use distinct packets associated with `bc12` and `bcd4`. This narrows the
FETDRIVE conversion candidate to the preceding `9c59` while preserving the
strict interpreter boundary.

The four Fantom VMCP placements retain the checked controls. The Thumb
threshold setter writes the width-three field at `4a` and its 128-entry
float table matches the native threshold values exactly. Qwen overassigned
both scaling and clipping to the standalone control. The evidence binds
the scale to a separate literal and leaves register and issue effects open.

## Live coefficient fixed-point shifts

The VSODDSAW and VSODDSTW native callbacks independently transform C1 with a
four-bit shift after binary32 conversion. The DSP load before `bcd4` is port 3
in both cases. Base VSOD uses `fdd4` after a port-7 C1 load and stores the
converted value through `ffe0` while a separate port-3 path uses C0. FORMANT's
`bcd2` window traces a different C2 record to a shift by two. GASSPH adds the
`fdd2` counterpart with a computed input and a port-7 store. The exact
contexts are checked offline across the native artifacts and 13 stock
Fantom VSOD placements. Strict DSP admission remains unchanged.

Qwen reviewed the comparison and correctly cautioned against reading the
bit-8 difference as an established operand rule. The checked report derives
its port and value paths from the artifacts.

## FETDRIVE short gain path and first-store renderer

The TRANSIENT short-gain pair `1406/5506` independently anchors A and B
as input sources and ports 1 and 5 at the following stores. Together with
the FETDRIVE C1 load and matched native scaled product, this supports
port 1 as the incoming operand for `9c59`. The pair `9c59/9ed9` still
lacks an independently observed intermediate, so its exact writeback
remains open. Qwen reviewed the path. The retained port claims follow
the packet transfers and matched native constructor records.

`render_fetdrive_window.py` predicts the first stereo stores from a
pinned stock placement and the native numeric policy. With the stock
drive scale and supplied C1 of 0.5, mixed input `±2^-24` quantizes to
zero and `±2^-23` reaches the first nonzero bin. Probes immediately beyond
each clip limit saturate at the corresponding sign. All five placements
give the same predicted output for the test fixture. The WAV covers
only the first stores and uses software-generated input.

## Stock search for an intermediate `9c59` result

The framed control-slot search covered 241,742 packets in ZENOLOGY and
the recovered Fantom, JUPITER-X, MC-101 and SH-4d CORE1 lists. All 58 hits
reproduce the FETDRIVE gain, conversion candidate and clamp candidate
in three consecutive packets. The nearby GATE `8ed9` variant appears in a
three-control bundle. Its native clamp interval also contains a conditional
selection, leaving it insufficient for an isolated port assignment.

## Stored fixed-point conversion and LINE source trace

The VSOD prefix at logical `004..02a` now has a 38-byte emitter,
strict inverse decoder and packet execution profile. Native store
`273984` anchors the converted C1 value to port 7 and store `2739a8`
anchors the half-sum times C0 to main A. Five Fantom placements match
the profile with their actual assignments. Boundary checks exercise
binary32 reads, fixed32 truncation, signed64 wrapping and co-issued
store order.

LINE source records and native multiply uses strengthen the port-2
input candidate for `ac99`. The field pattern agrees with six other
checked shift controls. LINE's first observable store still follows
other nonlinear operations and smoothing.

GATE's later clamp and store at `313fa8` bind to the next packet's
main-A store at operand `ba`. That narrows the earlier GATE comparison
to an observed bundle output while retaining its co-issue ambiguity.

All 284 tests passed. A separate focused pass checks the later GATE store.
Qwen reviewed the prefix implementation. Its proposed scale mismatch
misread hexadecimal `0x20` and the verified `2^-32` constant, and its
store objection extended past the fragment boundary. The checked byte
slice, native instructions and numeric boundary tests resolve those claims.

## Oscillator control reuse and short literal stores

Qwen drafted the control-slot inventory extension. Its scanner logic
was retained with readable field names. Its synthetic packet lengths
were corrected and its mocked family decoder was replaced with the
actual decoder. The synthetic check now distinguishes a family-1
control, an unresolved header and a payload-only occurrence.

The six-artifact scan finds 119 family-1 `3074` occurrences and 17
under unresolved headers. Exact `2d64/0c3b` occurrences remain
confined to the ambiguous Fantom oscillator packet. The FREQ_SHIFTER
comparison independently binds two owned short literal records to
following port-3/port-7 stores. It supports the oscillator's short
`3074` interpretation under the stated fixed-arity assumption.

## Native LINE execution fixture

The pinned ARM64 LINE callback is position-independent and has no helper
calls or external branches. It now runs in a separate macOS ARM64 command
with an explicit pointer graph, reconstructed constructor data, supplied
live coefficients and cold circular state. This is the first direct
native callback execution in this research.

The 12,000-frame render has 11,804 exactly matching frames against the
conditional Python reference. Its maximum sample difference is
`1.3877787807814457e-17`. The isolated test crosses ring wrap at
2,056 frames. Host FPCR was zero. Exact BMC program execution,
hardware scheduling and silicon precision remain unverified.

All 287 tests passed. Qwen's optional Python-only review of the native
fixture timed out at 180 seconds. The callback execution, memory-lifetime
checks and numeric comparisons were verified locally.

## OSC phase boundary and frequency ownership

The MFX OSC phase interval now has a native instruction/constructor
checker, a bounded numeric reference and a subprocess execution comparison.
All 272 native probes agree, including the asymmetric negative-odd
boundary and signed32 normalizer wrapping near the conversion limit.
Four Fantom placements retain the checked packet sequence. Their
stored increments support the existing 48 kHz rate hypothesis.

Qwen drafted the phase rule and tests. Its duplicated validator was
replaced with the existing finite-number helper and its positive-odd
expected values were corrected. Direct native probes then supported
extension through the non-overflowing signed32 conversion domain.
The executable-memory lifetime helper is shared with the LINE fixture.

An ignored whole-OSC native experiment, `local/native-osc-errors.py`,
exhibited sign changes at some waveform extrema under its chosen
constructor overrides. Later waveform folding and parameter calibration
need further analysis before that experiment becomes an audio reference.
USB registry inspection found no Roland/Fantom-named device in the
current host view. Instrument loading and calibration remain pending.

All 292 tests passed. The remaining offline work includes later OSC
waveform folding, a complete native FETDRIVE fixture and independent
contexts for the phase controls' other state effects.

## Native OSC sine fold and stored waveform

The sine window now binds seven owned literals, the native pi scale,
the sign store, the unsigned polynomial store and the signed output store.
The four Fantom placements retain the checked controls and relocated
targets. The native polynomial is a factored degree-15 sine approximation.
The reference preserves its constructor doubles and fused operation order.

All 525 native probes agree bit for bit at four stored values per phase.
The checked boundary behavior explains the earlier binary64 experiment's
isolated peak sign changes. Reachability under BMC arithmetic remains open.
Operand `e037` is a candidate for this context's pi input; a global constant
bank assignment is not established. No strict DSP profile was added.

Early tool-free Qwen drafts misread coefficients and fused arithmetic.
They were rejected. Tool-enabled Qwen then executed exact rational algebra;
its returned coefficient table was independently asserted locally. Worker
code still receives review before adoption. Ring pointer/buffer setup is
shared across the native LINE, phase and sine fixtures. Iterable phase
inputs and mismatched sine packet contexts have regression coverage.

All 297 tests passed. A scoped tool-enabled Qwen job is preparing the
complete native FETDRIVE fixture in ignored scratch files.

## Native FETDRIVE fixture and first-store verification

Tool-enabled Qwen produced and tested the complete native callback fixture.
Review retained its implementation and reused the existing cutpoint checker
to bind the two shaped stores to their constructor records and DSP operands.
The native body has no helper calls or branches. All five live-coefficient
records and the explicit ring graph remain alive across invocation.

The locally repeated tests cover ring wrap, deterministic fresh renders,
stereo output and overwrite refusal. A separate 12,000-frame run matches
all 24,000 first shaped-store values bit for bit. The complete callback
output is finite. Its later filters have no independent comparison yet;
constructor filter defaults and software 48 kHz input are kept explicit.

All 300 tests passed. A second Qwen job is deriving the full Python state
reference for comparison against the now-executable native callback.

## Complete native FETDRIVE arithmetic reference

The full Python reference now reproduces the drive, variable allpass,
DC-blocking filter, dry/wet mix and scratch round trip. It agrees bit for
bit with native execution at all 24,000 final samples in 12,000 frames.
Its WAV is byte-identical to the native fixture's WAV. Native invocation
now enforces that full-output comparison alongside the first-store oracle.

The new state checker follows all eight history pairs through constructor
records and actual DSP operand fields. Every origin value satisfies the
unit-delay relation under the explicit fixture step. Three counted groups
bind the two filter-literal copies per coefficient to their native
representatives and actual setup calls. Native double precision and DSP
encoded literal precision remain separate policies.

The second Qwen job timed out at 600 seconds with an unfinished model.
Its extra quantizer and incorrect filter/state equations were rejected.
The retained implementation follows the native instructions and existing
checked quantizer. No new strict DSP profile or hardware execution is claimed.

All 303 tests passed. A smaller Qwen inventory job is searching the existing
six-artifact corpus for `3086/7086/bebe/bedb` contexts using the already
checked framed control-slot scanner.

The Qwen inventory completed. Local assertions verify 241,742 framed packets,
174 family-1 `3086` hits, 58 `bebe` hits, 230 `bedb` hits and zero `7086` hits.
All `3086` hits reproduce the same repeated triples. Qwen's final family
summary was imprecise; the recorded JSON and local counts supply the table.

Local class mapping identifies STPS and TVPS as simpler `bedb` candidates.
Their following port-3 stores correspond to explicit native clamp tails.
The prefix tracer stops earlier at phase branches, leaving full late-window
record/input provenance as the next step. No opcode semantics were inferred
from inventory adjacency alone. The 303-test code checkpoint is unchanged.

## Phaser late-store provenance and finite clamp execution

The STPS and TVPS late windows now have checked provenance for both the
pre-clamp port-2 store and the following clamped port-3 store. A bounded
forward-join check proves all six phase branches enter the window with
unchanged constructor/ring pointers and base index. Only those proved
roots cross the projected pointer trace; the general tracer is unchanged.

All 526 finite probes of STPS's actual native three-instruction clamp agree
bit for bit. The test includes signed zero, subnormals and boundary neighbors.
Twelve matching STPS-form contexts appear in two pinned Fantom lists.
Exact BMC source selection and flags remain unresolved, so no strict DSP
profile is added. Full phaser audio and instrument behavior are unverified.

Qwen's counted-group lookup timed out at 180 seconds. An independent local
scan of all 665 candidate descriptors confirms no width-three static group
for either duplicated `1.4` pair. The result remains a bounded negative,
with runtime groups and separate writes open. All 309 tests passed.

The next Qwen task is a bounded TRANSIENT metadata extraction for the
post-branch math track. It is limited to callback/constructor identities,
import-call names and initial pointer loads; no machine-code execution.

The bounded metadata job returned. Qwen misclassified three internal jumps
as unknown calls and included FP loads in its GPR list. Independent review
asserts 445 contiguous instructions, eight internal forward branches, a
single return, no ADR/ADRP/indirect control flow and exactly three named
math calls: one log and two exp. Constructor bytes end at `65f`, followed
by four live-pointer fields through `678`. Reviewed metadata is saved
separately. A native TRANSIENT fixture can now target these concrete
dependencies; it has not yet been executed. Code and the 309-test checkpoint
are unchanged by this metadata-only follow-up.

## Native TRANSIENT execution and conditional envelopes

The complete callback runs with three rewritten math calls, explicit context,
four binary32 coefficients and two owner caches. The source image, call set,
branches, return and constructor bounds are checked before execution.
Authored ABI snippets exercise the math bridge before vendor-code invocation.

Qwen's bridge draft timed out with relocation-base/range and code/data errors.
The corrected implementation rejects nonlocal or indirect branches and does
not decode embedded host pointers as code. Its misplaced test draft was moved
into ignored worker output. The source and tests were reviewed and run locally.

The owner allocation now includes both caches through `118`; LINE/FETDRIVE
and earlier native fixtures pass their regressions. A 12,000-frame run matches
24,000 peak/log values and 60,000 envelope/gain/output values exactly. The
upstream detector arguments still come from native execution. No complete
TRANSIENT DSP interpretation or hardware calibration is claimed.

The repeated OSC/TRANSIENT/FETDRIVE native scales supply an amplitude-convention
candidate; physical full scale remains unverified. All 319 tests passed at
this checkpoint, including math-bridge, native-execution and finite-kernel tests.

## Original packet-driven allpass oscillator

Qwen produced and tested an original oscillator from the supported coefficient
prefix and allpass chain. Review retained its static packet/state loop,
reused existing finite-number and PCM helpers, fixed output creation and
exported the original 120 logical bytes under ignored local output. The
manifest includes six seed slots, two live coefficient values and the byte
format. No vendor binary or native call supplies this waveform.

All per-frame signal arithmetic executes packet bytes. Only five sine values
are computed at initialization. The explicit native ring convention supplies
the one-frame feedback path. At requested 440 Hz, the quantized factor gives
440.000197628852 Hz and a maximum 12,000-frame error of
3.1290942059669646e-14. The worker's smaller error claim was replaced with
local measurements. Tests cover external-input independence, two ring wraps,
vendor-corpus-free operation and existing-output preservation.

All 327 tests passed. This is a synthesis-core candidate, with hardware data
encoding, owned resources, task wrapper, output routing and calibration
still pending. The complete-program and general ISA goals remain open.

## Typed state initialization and native enum-0 identity

The native core's checked vtable/dispatch identifies the packet fixture's
double ring as memory enum 0. Fantom's actual manager and driver expose a
binary32 write path for that enum, with 2048 exposed elements per DSP and
separate typed apertures. The checker preserves the important counterexample:
all three stock per-DSP read methods explicitly reject enums 0 and 1.
No join to the global IDM/EDM portal or safe original-engine owner is claimed.

The source-buffer helper reports CPU binary32 rounding, including signed zero,
without labeling those bytes raw DSP state. Two original packet-oscillator
experiments use rounded seeds through ring wrap. Across 12,000 frames their
maximum differences from the binary64-seeded reference are 6.7324744390528934e-9
(440 Hz) and 5.929301521989672e-9 (9600 Hz). Hardware conversion is not modeled.

Qwen returned a portal review in 92.2 seconds. Independent review accepted its
ABI, element-stride and float-transfer observations, rejected a wrong timer
literal, an assumed vtable terminator and a broken no-call result, then derived
and tested the native/per-DSP join locally. Worker outputs stay ignored/local.
All 331 tests passed. Hardware placement, cadence, conversion, entry/return and
actual host loader access still prevent a deployable engine.

## Independent TRANSIENT detector and complete output reference

The upstream detector now has a finite Python model: normalized log peak,
held/window state, reset and unwrapped phase guard, both decay paths and the
rising smoother. It preserves the one-ULP difference between constructor
held-log floor and the separately synthesized release floor. Ten constructor/
program history pairs are checked. Unsupported literal layouts remain rejected.

The native fixture checks all fifteen retained detector writes, uses independently
computed exp arguments, and compares its final output to a separate cold-ring
render. Over 12,000 frames all 24,000 output floats and both WAV files agree
exactly; 180,000 detector values and 60,000 envelope/tail values also agree.
Report flags now mark the full output reference verified and native-sourced
upstream arguments false. These checks do not execute BMC packet arithmetic.

Native tests additionally cover 17,000 silent frames reaching the faster decay
branch, stepped inputs, signed zero, negative live modes and cache cursors 1/2.
The signed-zero comparison exposed and corrected the earlier peak-check oracle's
use of Python abs, which differed from native conditional selections at -0.
Every cache cursor round trip reads the just-written entry and restores its
initial value. No extra delay is added to the independent model.

Qwen returned a bounded draft in 188.1 seconds with a recorded frame-1 mismatch.
Its constants, phase/window state and exp argument equations were incorrect;
no draft model code was accepted. The reviewed implementation was independently
derived from the listing and verified against real callback execution.
All 341 tests passed; the expanded native cache cases were also rerun afterward.
Full DSP interpretation, physical precision/timing and hardware deployment stay open.

## Short-add operand binding and original stereo voice body

The masked-control inventory finds 15 short contexts in nine primary native
programs, plus 23 long, one miscellaneous and nine unclassified contexts.
TRANSIENT short5d72 selects the four-byte field104, whose constructor record
and native load/add are now checked. Native and serialized values differ by
less than one literal quantum; this is expected precision separation. Same-word
long/misc forms and the nondiscriminating PH100 zero remain explicit. Four
other immediate additions are checked without claiming source-port recovery.

Qwen returned the initial study in 89.8 seconds, but narrowed the requested
catalogue to TRANSIENT and misdecoded constants. Those conclusions were rejected.
The correct inventory and field binding were independently reproduced locally.

A second bounded Qwen draft returned the original stereo voice in 126.1 seconds.
Review retained its three-block/shared-ring design, removed scratch import
machinery and duplicate coefficient maps, validated shared initialization and
checked old/new mono samples and metadata against the prior committed source.
The 200-byte/18-packet body applies gain and obtains both output channels through
the existing interpreter; only five initialization sine calls remain.

The 12,000-frame .5-gain voice peaks at .12499999999623529, RMS .08838832781982624.
Its derived footprint is 146 relative data positions and six coefficients; all
five pinned stock descriptors fit the body numerically. Four data positions
remain beyond the extent in the four 150-element owners. These occupied stock
owners are not custom allocations, wrappers are excluded, and no relocated or
deployable engine is emitted. All 352 tests passed, with the final expanded
native-immediate checks also run separately. Hardware gates remain open.

## Original voice resource plans and six-seed dependency

The new planner uses the pinned stock LINE context to obtain each known owner,
DSP, reservations and IO assignments, then reassembles the original three
voice profiles with explicit data/coefficients/input substitutions. A separate
byte-level walk of only proved family-4 transfers verifies all thirty operand
words and protects the remaining 140 bytes. The miscellaneous prefix packet's
general layout stays rejected; no arithmetic/flow decoder was weakened.

The model requires exactly six initial data values. The factor and scratch
cells are written before read. Verification seeds those six cells in an
otherwise nonzero, index-dependent canary ring. All five relocated bodies match
all 120,000 original channel values across 12,000 frames per layout, with
origin1760 after five wraps. Logical/stored original bodies and manifests are
exported only under ignored local output, with typed CPU binary32 source rows
and raw DSP encoding still unverified.

The stock placement remains a stock578-byte LINE identity, separate from the
custom200-byte body. Body load/entry/return addresses remain null, and no
output-IO write, wrapper, live allocation or hardware success is claimed.
Exports refuse existing directories and fail on byte/hash inconsistencies.

Qwen's 240.2-second draft timed out with transfer-offset, coefficient-tag and
default-IO errors. The typed remapping design was independently implemented;
no unchecked draft was adopted. All 359 tests passed, followed by the seven
planner tests after adding strict owner-address type rejection. Remaining work
includes task entry/return, actual owner coordination, safe typed initialization,
readback, routing and physical calibration, alongside the unresolved ISA work.

## CORE1 label-target encoding and counted references

The implemented manager methods at0113338c/011334d6 establish six-byte LP32
records and an explicit logical target right shift by one. The raw driver at
0112f528 accepts widths2/3/4, masks the site to19bits, and can truncate a target
that exceeds its field width. High-nibble flags skip the entire reference before
resolution. Reservation validation covers the start only; the ordinary program
check/set byte covers one eligible patch, not a batch or demonstrated atomic lock.

The new source-pinned report checks instruction/vtable/guard anchors, the real
FETDRIVE symbol and five parent numeric target fields. The actual FETDRIVE label
has zero incoming counted references. Its representative resolves to4020, but
this does not bind a parent target field. The native unsigned-target manager and
_CORE1_DSPWriteProgAll compatibility bodies are stubs; separate MDSP task controls
do not establish render-DSP continuation state. No CALL/RETURN decoder, wrapper
or hardware write was added.

Qwen's static review returned in48.6seconds with wrong record offsets, branch
destinations, register roles, width bounds and guard behavior; its semantic
claims were rejected. A separate test-only draft returned in45.0seconds. Review
retained its helper checks, corrected the installed import path, added an actual
32-bit wrap, nonzero width3/4 cases, mixed skipping, count bounds and the real
firmware corpus check. All368tests passed in32.337seconds. Next evidence needed
is owner-proven nonempty label references or an independent control-flow
implementation; saved return state, issue order and physical deployment remain open.

## Four FDRV cubic windows and five Fantom placements

The next short-add pass binds four FDRV native input/result windows to actual
constructor records and serialized data fields, retaining the earlier-store
representative aliases rather than equating record offsets with read sites.
Their arithmetic is x*(x*x+(3-abs(3*x))) with separate native operations. The
constant register, input/result registers and intervening preservation are
checked. The two cubic5d46 candidates are at39c/3d0 and correspond to the third
and fourth native curves, rather than listing order across interleaved channels.

An isolated40-byte native function matches all bits for1,034 boundary/random
inputs, including signedzero and minimum subnormals. The same cubic contexts
and resource relations are checked in all five Fantom FDRV programs under list
610e5a94. These are whole-window source/result constraints, not complete port
state or isolated short-opcode admission. The strict interpreter/emitter remain
unchanged. The four earlier FDRV state/filter short-add contexts and the separate
PHONO comparison remain next targets.

Qwen's bounded FDRV review timed out at180.2seconds without the requested review
files. No exploratory result or code was accepted. The finished study was derived
locally and checked by six focused tests. All374tests passed in31.504seconds.
No hardware, firmware installation or BMC execution was performed.

## Native auxiliary round trips and executable add/MAC profile

FDRV's first native save/restore paths preserve their current inputs and rewind
their cursors. The new checker pins both bank paths, pointer/cursor provenance,
thirteen constructor cursor-zero stores and the first stereo additive cutpoints.
The 118 candidate-word inventory retains two short 1f60 low-pattern collisions.
The native three-slot model is not a claimed physical hardware depth or proof
of arbitrary program balance. Invalid native cursors were not executed.

The restored inputs are bound through the port 2/6 source records to native d5,
then through the pre-add stores, additions and following main MAC/store results.
The exact first context now supports an original 84-byte register_add_mac_pair
profile. Its 56-byte arithmetic body matches the native-paired program and every
one of the five Fantom placements. The remaining 28 bytes are original input-load
setup. The constrained emitter, inverse decoder and interpreter preserve old
stores, next-packet loads, shared coefficient constraints and native FMA/binary32
policy. The arithmetic result matches 1,024 directly executed native channel cases.
The 64-byte native circular fixture also matches 396 cases with distinct cache and
surrounding canaries. The full FDRV program, auxiliary words, arbitrary variants
and hardware scheduling/precision remain outside execution admission.

Qwen returned a circular-helper/test draft in 24.1 seconds, with bare paths that
wrote into the checkout root. Those original files were inspected and moved into
ignored worker output. Review retained the circular copy/update logic, replaced
overflow-prone numeric validation with the existing finite helper, and installed
meaningful unit and native-execution checks. Native/firmware proof and emitter
integration were independently derived locally. Stored example CLI roundtrip
passes, and all 386 tests passed in 32.305 seconds after the final arithmetic-limit
checks. No vendor binary, device operation or live allocation was added.

## Complete first FDRV state-variable filter component

The first stereo filter's producers now have a checked recurrence, source/state
records, coefficient readers and native register-preservation anchors. Direct
native execution established the FNMSUB sign as s*b minus Tnew. The paired state
update is Tnew=t+(1+a)*s, X=y+b*s-Tnew, Snew=s+(1+a)*X in ideal arithmetic;
the model retains actual native FMA and separate addition order. Its state matrix
and strict ideal Jury conditions are derived, with both valid sign orientations
and independent pole checks. This is not a hardware stability guarantee.

The new 184-byte state_variable_pair profile includes all first-block producer
arithmetic, one balanced auxiliary save/restore per port, explicit history aliases
and following loads. Its 146-byte arithmetic body matches the native-paired
stream and all five Fantom placements; the leading 38 bytes are authored loads.
The inverse decoder protects the exact context without changing the general
header grammar. Inactive physical cache slots, arbitrary depths and flags remain
outside the model. The separate cubic producer window stays unadmitted.

The owned fixture executes the unchanged 879-instruction native FDRV callback,
checking the prefix and first block rather than claiming complete effect-output
agreement. Nine cursor pairs, a 12,000-frame wrap run, signed-zero and large/
precise binary64 states produce 105,232 exact native values and 78,924 matching
byte-emulated filter values. Non-dyadic source coefficients force actual binary32
conversion in all three comparisons. Stored-example CLI roundtrip passes, and
all 393 tests passed in 37.550 seconds after the precision cases.

Qwen returned an equation/reference draft in 70.4 seconds. Its unwanted binary32
rounding of y/s/t and rejection of valid wide signals were corrected. Review
retained the equations, reused the existing numeric helpers and expanded the
requested positive-g/q stability subset to both mathematical sign orientations.
Native/firmware evidence, byte backend and execution fixtures were derived locally.
Next is a filtered original oscillator voice with verified shared resources and
seeds across the five owners; entry, ownership and hardware calibration stay open.

## Original filtered voice and owner plans (2026-11-11)

The oscillator/gain body now composes with the admitted lowpass filter into
384 static bytes and 28 packets. Filter inputs use the existing 90/91 scratch
samples; its four state seeds occupy separate cells. Final unused prefetches
borrow current oscillator stores at 20/30/40/50, keeping exactly ten required
initial values. Data extent remains 146 and coefficient extent becomes eleven,
within each recorded owner's numerical capacities. Each profile initializes
the ports it consumes; all four share one ring and one origin advance per frame.

The authored lowpass helper supplies rounded a/b/c/d/e values and rejects
nonfinite, zero-g and unstable positive-g/q designs. Its cutoff is nominal and
the software clock is explicit. A separately rendered original voice plus scalar
filter matches all 24,000 channel values through 12,000 frames. The renderer uses
five oscillator-seed sine calls and one filter-design sine call at initialization,
with no per-sample host waveform or filter calculation outside packet execution.

The existing planner's default 200-byte mode remains tested. Optional cutoff mode
relocates all 58 transfer fields while protecting 268 other bytes, including mixed
header contexts whose general grammar remains opaque. All five 12,000-frame
canary runs match 120,000 output values and end at origin 1760. Exported original
body bytes/manifests verify against their hashes, and a new stereo WAV is generated
under ignored local output. Ten CPU data-source rows and eleven coefficient-source
rows retain the source-buffer versus raw-DSP-format distinction.

Qwen returned the bounded design draft in 23.1 seconds. Review retained the math,
fixed coefficient labels and the rate-derived bound, replaced a weak absolute
stopband assertion with a relative response check, and verified returned values
are already binary32. Composition, dataflow, byte protection, relocation and
independent renders were implemented and checked locally. All 403 tests passed in
45.987 seconds. Load/entry/return remain null, ownership/output routing and physical
timing/precision remain unverified, and no firmware package or device write is made.

## Cubic packet execution and original shaped/filter voice (2026-11-11)

The FDRV cubic producer window is now an exact 126-byte/eleven-packet profile:
10 authored preload bytes plus the stock 116-byte body at 378..3ec. Four
independent sources feed four x*(x*x+(3-abs(3*x))) results, preserving old-port
stores, shared literals and final reloads. All five Fantom FDRV bodies match.
Six additional short multiplies and two literal-minus-magnitude forms execute
only inside the strict checked profile. Destination/source/operand fields and
masked multiplication/add classes are recorded as partial maps; arbitrary class
matches and miscellaneous header grammar remain outside admission. The earlier
6547 coefficient-port ambiguity is retained because its candidate values coincide.

Every packet is checked with four asymmetric inputs. Native curve comparisons
cover 1,032 independent values, including signed zero and minimum subnormals.
A separate 12,000-frame full-callback fixture with declared .75 input gain supplies
four cubic input/result cutpoints: all 48,000 conditional results match, with
47,985 distinct input values. A provenance audit excludes later overwrites. These
captured inputs are not a new independent complete-FDRV reference. The existing
first-filter check independently matches another 96,000 values in that fixture.

The original filtered voice now has optional cubic shaping between gain and
lowpass. The five profiles occupy 510 logical bytes and 39 packets, stored as
512 bytes with padding only at the full body's end. Data extent 150 fits the
smallest recorded reservation exactly; ten initial data values and eleven
coefficients are unchanged. Amplitude is bounded to 0..0.5 for headroom and
actual shaper reads retain the checked [-1,1] domain. No sample-rate arithmetic
is performed on the host outside the packet interpreter.

The independent original-voice + scalar-cubic/filter render matches all 24,000
channel samples through 12,000 frames. Five owner-specific canary-ring renders
match another 120,000 values. The planner verifies 70 two-byte address fields,
protects 370 other bytes, exports distinct logical/stored sizes and hashes, and
includes storage alignment in the capacity check. Default 200-byte unfiltered
and 384-byte filtered behavior remain tested. Original local WAV and five plans
were generated and their exported sizes and hashes verified.

Qwen's read-only attempt hit its 60.2-second bound without review artifacts.
A smaller no-tool review completed in 6.3 seconds but miscopied right inputs and
made arithmetic errors; none of its code or conclusions were accepted. The
implementation, provenance and native/scalar checks were completed locally.
All 415 tests passed in 57.989 seconds. Twelve new tests cover actual byte windows,
packet timing, native/independent comparisons, strict boundaries, relocation,
padding, capacities, initialization and output preservation. Physical precision,
issue budget, live ownership, entry/return, output routing and usable transport
remain unverified. No device was accessed and no firmware package was built.

## Exact stock mute resolver/search limits (2026-11-11)

Focused on an execution gate rather than another audio block. The implemented
CORE1 SetMuteMode body at01133b38 and slot+e0 now has an offline checker with
instruction anchors and five actual FETDRIVE first-packet comparisons. Its label
resolution checks segment count but never reads capacity or verifies parity;
base+relative follows uint32 wrap. This differs from the counted label writer,
so the stricter resolver cannot be reused as a firmware behavior model.

The actual raw scan uses header&31, starts at following word one, and selects
the first word masked byfffc equaltoff70. It scans controls and payloads alike,
and replaces ff70/71/72/73 with ff70|bool, clearing bitone. FF75 and the return
forms do not supply a gate. Generic compact001f framing disagrees with the
firmware's 30 subsequent raw reads, so the offline checker rejects that input.
The invalid-segment assertion tailpath has no guard clear in this body; search
failure has a clear only if its assertion call returns. None of this proves
hardware halt, atomic exclusion, actual mute effects or safe live code replacement.

A bounded exploratory nonempty-label scan returned shape-only candidates without
label-type/caller ownership. Those remain local and unadmitted; no parent target
or continuation inference was accepted. Qwen's no-tool trace review returned in
3.0 seconds, correctly noting first-match replacement but confusing the header
and payload roles and the 14-bit extraction width. Actual instructions supplied
all accepted conclusions; no worker code was adopted.

Seven new tests cover the actual five entries, instruction mutations, all four
masked words, first-match order, payload collisions, excluded forms, missing
matches, compact framing, unchecked capacity, wrap and strict offline types.
All422 tests passed in58.036 seconds. Updated existing studies and queue; no new
opcode admission, firmware mutation or device access. Next useful evidence remains
an owner-proven incoming label/flow implementation or a controlled Fantom PC/state
observation, retaining the separately documented access/recovery prerequisites.

## Exact render-write geometry and queued-only completion (2026-11-11)

The pinned StackWriteDspProg and listed-copy bodies now have a pure offline
geometry checker. Destination word+2 uses the source word's low half and advances
the source by four bytes; a trailing halfword uses a full-word read with low bits
cleared. Both raw edges occur before the aligned bulk copy, whose post-edge
64-byte threshold selects CPU versus DMA. Descriptor lengths are bounded to4095
words, with32 shared slots including already queued descriptors.

For the original shaped voice, logical count510 reads a512-byte backing source,
writes the tail at421c first, then queues508 bytes at4020. Source padding is not
written. Passing count512 writes two additional bytes instead. A word+2 start
needs a two-byte logical source prefix before stored-word reversal; a four-byte
payload then requires eight source bytes. The two-byte-only edge reads only two
bytes despite a convenient four-byte stored buffer. Tests replay both alignments
and every even count0..130 with independent asymmetric bytes and neighbour canaries.

The completion helper at0112f6a4 returns immediately unless its initial state is1,
before examining wait. State1 clears event4, sets state2 and starts the list;
wait=true then polls a new event, clears it and resets state0. The callback only
sets event4. Thus a nonwaiting start followed by helper(true) is not an active
DMA drain, even with completion already signaled. The initial state2 assertion
in StackWriteDspProg is not treated as a synchronization API. No live exclusion,
source-cache policy, source lifetime or real-time completion was established.

Voice-plan manifests now include recorded-base write geometry and retain null
load/entry/return addresses and execution_ready=false. Program capacity uses
logical destination length again; the previous512-byte requirement was an
explicit conservative policy before this exact510-byte write was proved. A fresh
DSP4 export retains the prior logical/stored hashes and includes the new geometry.
The five relocation/canary checks pass with the metadata integration.

Qwen returned its supplied-trace review in4.1 seconds but confused source read
extent and halves, the state2 early return and the padded-count counterexample.
Those claims were rejected; actual instruction anchors and independent byte
replay supply accepted evidence. All429 tests passed in57.339 seconds. After
adding the explicit literal-address-window alias guard, all seven focused tests
passed again. This helper assumes an otherwise empty shared DMA list, restricts
nonwrapping/no-alias geometry, provides no live caller and performs no device IO.
Next trace SetExeMode callers and packed stock event/mode/start values, keeping
scheduler control separate from still-unproved render CALL/RETURN semantics.

## Active DMA drain and two-model execution enable (2026-11-11)

The separate active DMA drain at 0112f508 is now checked against instructions and
manager slot 48 (011324a2 tailbranch). It waits only from global state 2, accepts
an already-set completion bit, clears bit 4 and resets state 0. It does not start
state 1. Manager slot 44 (01132472) forwards its r1 wait argument to the queued
start helper, then may apply a per-DSP pending DRAM-IO update through slot 5c.
This side path and the global queue scope are retained explicitly. The all-program
nonwaiting upload skips the start helper entirely; a subsequent active drain
cannot complete a merely queued transfer. No manager routine was actually called.

The Jupiter comparison now reads the actual CORE1_DSPEnable suffix in both images,
validates both veneer chains and tracks all four fresh MOV-defined arguments.
Fantom calls DSP0/1/2/3/6 with modes 2/0/2/0/2; Jupiter uses mode 2 for all five.
Every call has argument 0 and event 3. Global masks 45c5 and 4fcf are passed to a
third exact shared code window: the 14-byte shadow-OR/MMIO writer. Its real shadow
addresses differ, while the port is 41100004. The mask's low seven bits and bits
14:8 both correlate with the mode-2 index set (45 versus 4f). This is a bounded
cross-image observation, not an admitted complete register specification, halt
operation or sample-execution proof. Argument zero cannot resolve entry units.

The MOV tracker rejects unknown/stale sources, missing producers, unrecognized
operations and a tail branch before the final call. An initially incorrect tail
position in that guard was fixed, the corpus checks rerun and exact rejection
messages added to the mutation regression. All 431 tests pass in 57.337 seconds;
the strengthened focused checks also pass. The shared window is compared back
to the original Jupiter member at 2f146, container 30146, with hash
4af08510153d36b624d4d5afe6c050b8a25c3621ed714b842ba2b1e29afb7d02.

Qwen's small supplied-contract boundary draft returned in 4.4 seconds. Seven
vectors were consistent; the final DSP6/mode2/event3 expected word omitted the
mode bits (30000000 instead of 32000000), which was corrected independently.
No worker hardware interpretation was accepted. The firmware comparisons and
active-drain implementation were completed locally. Existing Roland notes are
updated; no executable wrapper, on-device upload, hardware halt or saved-return
semantics is claimed. Next useful evidence remains an implemented event/mode
consumer or actual continuation/PC observation, subject to the access/recovery
requirements already documented.

## Exact half-sample interpolation and clipping (2026-11-11)

The strict emitter/interpreter now admits an 80-byte, six-packet clipped_half_pair:
14 authored preload bytes, 60 exact FDRV bytes at33c..378 and a six-byte final
store. It preserves unclipped current-history stores, averages before clipping,
and produces the four bounded samples feeding the existing cubic quad. The
following original cubic packet supplies the direct-right store provenance.
Two half/FMA forms, four exact self-limiters and data stores from ports2/6 execute
only inside complete checked profiles. The other 80-byte scratch-tail profile
retains its original exact structure. No general miscellaneous grammar is admitted.

Independent packet snapshots distinguish unclipped history and average-before-clip
order. Two register-only native extracts (24/40 bytes) match all 2,064 results over
1,032 input pairs, including signed zero, subnormals, maximum finite inputs and
random saturation cases. All five pinned Fantom 60-byte bodies and the outside
history/direct-right fields match. A 12,000-frame callback fixture matches 48,000
clipped results and 24,000 raw history values using conditional cutpoints, separate
from the first filter's 96,000 independently modeled values. Earlier resampling/
drive producers and a complete FDRV byte-execution path remain unresolved.

All436 tests passed in58.147 seconds. Focused tests passed again after adding
pinned-Fantom identity and changed-native-clamp rejection checks. The original JSON
example round-trips through the CLI as80 logical/stored bytes. Qwen's9.5-second
draft calculated the asymmetric example correctly but omitted inputs and assumed
caller-map mutation; its code was rejected and working tests implemented locally.
Updated the semantic ledger's stale cubic-admission statements and existing Roland
notes. No firmware package, live device, output wrapper or silicon-precision claim.

## Completed tonight's input-to-first-filter milestone (2026-11-11)

Resumed only the bounded stage after the owner explicitly requested continuation.
The saved draft's failed binding was corrected to the actual constructor aliases:
right history uses relative24, raw stores22/26, and mixed stores reuse1e/24.
The physical mixed-store operands at5a/5c are also checked; validation was not
weakened. The86-byte stereo_prefilter now matches all76 stock input bytes and
adds ten authored mixed stores. Three binary32 coefficients, six explicit data
reads and exact raw/mixed history aliases preserve the checked operation order.

Combined with the184-byte state-variable profile, the270-byte signal path runs
entirely through packet execution. Its separate persistent ring receives only
external input samples and packet writes, never native intermediate samples or
host-calculated mixed samples. The declared initial ring matches the fixture's
nonzero background; independent scalar equations remain validation only.
All120,000 raw/mixed/state/output comparisons match the native callback over
12,000 frames and five wraps, ending at origin1760. A2056-frame subprocess test
with auxiliary cursors1/2 independently crosses wrap. All five actual Fantom
input spans execute the asymmetric vector identically. Qwen's checked expected
outputs -1.875/5.625 agree, while its loose state/rounding claims were not used.

Five new tests cover every packet state/write, coefficient timing and binary32
rounding, exact fields/constants/resources, changed native arithmetic and aliases,
all five pinned Fantom spans, and independent native execution through wrap.
All441 tests pass in59.088 seconds; the focused suite passes again after refining
platform/corpus skip guards. The original example and reproducible command are
saved. Local270-byte logical/272-byte stored bodies have logical hash
9912f101df3714156894a3b9bb7feb3c6225c468e33e3179fc68ebcd783637bb.

The immediate milestone is complete. Broader research pauses after this verified
commit and note sync, per the owner's requested stopping point. No full-FDRV,
physical-precision, live-loading or entry/return claim is made, and no device
was accessed. Saved earlier WIP is historical and is superseded by this checkpoint.

## Completed second-filter/recombination milestone (2026-11-11)

Extended the input chain through the second stereo state-variable filter and its
recombination, stopping before the following filter. The composed496-byte body
uses86/194/216-byte exact profiles. The194-byte first-filter form supplies explicit
main-port data stores; the216-byte second form retains all178 stock bytes at
f8..1aa after authored preloads. All five pinned Fantom body substitutions match.
Four new arithmetic words execute only in the complete recombination profile.

Original native FMSUB/FMADD execution establishes fma(wet,g,fma(-dry,g,dry)), with
g read as binary32. Its dry2/wet5/g.25 result is2.75, and numerical endpoint
results are2/5. The future coefficient load cannot affect the current packet.
Pure tests compare independent filter states, recombination, incoming-port timing
and changed future coefficients. Qwen's6.3-second review got the arithmetic and
signs wrong; its conclusions were rejected against actual execution.

The extended native oracle is deliberately a prefix fixture:276 original sample
instructions through30553c plus the six original output/epilogue instructions.
Checks preserve x2 and the stack-pointer lifetime and bind the callee-save ABI;
no third-filter or later effect arithmetic executes. A mutation-test instruction
initially lacked Capstone detail metadata; that fixture was corrected, and both
output-pointer and stack clobber rejection are now exercised before execution.

The separate persistent packet ring matches192,000 native-prefix state/output
values over12,000 frames and five wraps, ending at origin1760. A2056-frame test
uses cursors2/1;1,029 native register-only boundary/random probes match the scalar
reference. All446 tests pass in59.860 seconds. Original JSON examples, reproduction
commands and local496-byte logical/stored bodies are saved. Body hash:
2501fa7b8c39b306d190478fdd6ede532ddf2689ba967f6d02813e235b738dd9.

This bounded milestone is complete. Broader research pauses after the verified
commit and Obsidian sync. Full FDRV, hardware precision, entry/return, ownership
and safe live loading remain unresolved; no instrument was accessed.

## Completed four-section filter-bank milestone (2026-11-11)

Extended the packet-only input chain through the third and fourth stereo filter
sections and their recombination, stopping before resampling arithmetic. The five
86/194/226/194/202-byte fragments compose 902 logical/904 stored bytes and 53
packets. The third 146-byte and terminal 154-byte stock bodies match the pinned
native-paired image and all five Fantom relocations. New exact profiles add
recombination output stores and the terminal short-packet context, reusing existing
arithmetic. Shared resource checks preserve strict alias/type/range validation.

Synthetic bridge cells 60/61 hexadecimal connect the independently initialized
second/third fragments; their stores are authored and excluded from native state
comparisons. They are not evidence of available on-device allocation. The raw
final 0/3 stores do match native history writes. The owned native fixture executes
494 original prefix instructions through 3058a4, plus the six original output and
epilogue instructions. Some next-packet loads/stores execute, but the first
resampling multiply is excluded. Pointer, stack and output lifetime checks remain
enforced. The complete original callback is not executed by this fixture.

The independent persistent packet ring matches 336,000 native-prefix values over
12,000 frames and five wraps, ending at origin 1760. Nonzero C8/C9 and distinct
nonzero C15..C19 prevent degenerate section/recombination coverage. A separate
2,056-frame subprocess checks 57,568 values with auxiliary cursors 1/2. Pure
terminal tests cover scalar recurrence/recombination, signed zeros, endpoints and
seeded random signals; strict decoder and native mutation tests reject altered
fields, arithmetic and provenance. One output-lifetime mutation initially targeted
d0 before its final assignment; the test was corrected to clobber the live d1
result, then extended to check d0 after its final assignment as well.

Qwen supplied six invalid-input mutations. All are rejected by the assembler,
but its intended T/S-adjacency case only repeats target mismatch. The actual
adjacency mutation was added independently. No Qwen arithmetic was needed.
All 452 tests pass in 62.903 seconds; tightened tag/duplicate-field and output
mutation assertions are also checked in the focused suite. Three original JSON
assignments and reproduction commands are saved. Local logical body SHA-256:
35975c7fd5f68ee68078e35812931dbef7b625d8a6a47d5dfa1b10fac69e0398.

This bounded milestone is complete. Save/push the verified checkpoint and sync
the Roland Markdown notes, then pause broader work as requested. Resampling/drive
and remaining full-FDRV integration, silicon precision/cadence, allocation,
entry/return and safe live loading remain open. No instrument was accessed.

## Completed connected resampling/drive milestone (2026-11-11)

Recovered the 102-byte stock FDRV window at 2d6..33c, including raw-history
writebacks, three-tap accumulation, mixed-history stores, fixed drive scaling,
binary32 live C0 gain and a real coissued clip-history prefetch. The strict
122-byte profile adds authored input/output transfers. Its short/long contexts
reuse 1428/552b with different roles; long 0424/4527 accumulates the third term,
and short 0426/4529 applies the fixed scale. All three tap coefficients must be
exactly representable by the 24-bit encoder; no general opcode admission is added.

The first Fantom comparison correctly failed: all five placements use duplicated
100000 literals (0.0625), while ZENOLOGY uses 0656d2. Both exact variants are now
supported and checked against their real bytes. ZENOLOGY's constructor double
0x1.95b489f0954cbp-6 differs slightly from the decoded DSP literal; the interpreter
uses that explicit native-reference constant, without claiming silicon precision.
Right-channel literal loads reuse left-channel constructor records, with wire
aliases retained rather than inventing independent records.

The eight-fragment chain reaches clipping and cubic outputs from external samples
and its own persistent packet ring: 1,230 logical/1,232 stored bytes, 77 packets.
Synthetic bridge cells 60/61 and 62/63 have no on-device allocation proof. Native
comparison runs the original complete callback in owned fixture memory but checks
only 38 packet-covered data values per frame through the last cubic store. Later
cutpoint writes fail provenance checks; native final output is not compared.

Stock 1/0/0 tap defaults would hide history arithmetic. Declared nonzero fixture
taps 0.5/0.25/-0.125, C0=8192 and each selected fixed scale match 456,000 data
values over 12,000 frames/five wraps, ending at origin 1760. The two runs supply
912,000 comparisons, with both varied nonsaturated values and clipped endpoints.
Separate stock/nonzero/Fantom-scale cases cross wrap over 2,056 frames with
cursors 1/2. These constructor substitutions are fixture inputs, not evidence of
Roland parameter setters or physical Fantom execution.

Qwen returned eight invalid-input suggestions in 4.0 seconds. Each is rejected,
but its cross-channel suggestion instead breaks adjacency and aliases an output;
an actual channel-alias case was added independently. A seventh source was needed
for the traced prefetch after the worker received its six-source baseline.
Pure tests cover the packet trace, pre-gain stores, delayed loads, both fixed
scales, independent scalar FMA order, signed zeros and seeded random signals.
Native mutations reject changed arithmetic, sub-quantum scale changes and later
cutpoint overwrites. All 458 tests pass in 69.342 seconds.

Default-tap logical hashes:
ZENOLOGY 457a7ceca95660a4cba18eadb5de872f0603102f3436be7deb46cea5efaaaa26;
Fantom 6a3aad1bfe9d00f180f8b07afd1b320df9bb3b861fd804ae96d439c9352601d1.
Original JSON examples, reproduction commands and local evidence are saved.
Pause broader research after the private commit and note sync. Full FDRV still
has 23 downstream packets/416 stock bytes at 3ec..58c. Broader ISA/control-flow
mapping, parameter behavior, numeric/timing calibration, entry/return, allocation
and safe loading remain unresolved. No instrument was accessed.

## Post-cubic mix and V-STAGE hardware inventory (2026-11-11)

Completed the two requested bounded tasks. The strict 110-byte post-cubic profile
retains 90 exact stock bytes at 3ec..446, mixing current averaged/direct cubic
values and preceding direct history with .5/.25/.25 weights. Raw mixed stores
precede binary32 live C1 gain and the fixed post scale. Explicit final stores at
6/a match cutpoints from the following stock packet without admitting that
packet's other operations. No new synthetic bridge cells are needed.

Fantom's five bodies use the exact 500000/16.0 scale; ZENOLOGY uses 628624 with
native constructor double 40.384 rather than decoded 40.3837890625. Both complete
input-chain fixtures match 504,000 data comparisons over 12,000 frames and five
wraps, ending at origin 1760. The chain is 1,340 logical/stored bytes and 84
packets. Two wrap-crossing subprocess cases use cursors 2/1; pure reference and
packet-trace tests retain signed-zero, gain/timing/store and resource checks.
There are now 18 stock packets/326 bytes remaining from 446 through 58c.

Qwen's 90.1-second V-STAGE pass found official update 1.11 and retained its ZIP
and UPA payload, but timed out with an interim report and unbounded-looking string
output. Its strings were not accepted as chip identification. Independently
retrieved the linked official page and ZIP, verified the same hashes, and parsed
the archive with the existing bounded member reader. ZIP hash:
8e883fa00fd083926716d2fd0f0cac6744eebda7f50fb905dc04ca4844ae6572.
UPA hash:145262c536dec1928c4652bec6c5c84318374445219832c34e864760377644a8.

The update has 15 components addressing bmc0..bmc4. Three distinct image groups
exist:0,1/2,3/4; all C0A/C1A/C1C images match within each paired group. The existing
CORE1 mapper accepts all three distinct vector/scatter layouts. C0A encrypted
header key-index b6 is not a recovered key. No separately named host/Linux image
identifies the UI processor; opaque CORE0 content remains unresolved. Roland's
engineering photograph was retrieved and inspected, but its obscured/unreadable
markings cannot verify exact chips or a physical five-package count.

Added a pinned read-only V-STAGE inventory tool and three tests for actual target
groups, hash-first rejection, missing members and changed footers. All 467 tests
pass in 77.501 seconds. No vendor images, photographs or raw listings are committed;
no firmware/updater was executed. The comparative keyboard note is updated to
distinguish verified BMC target names from unresolved physical/host identity.
Save the private checkpoint and sync Roland notes plus the separate cross-vendor
Obsidian note. Full FDRV, host/load compatibility, allocation and silicon behavior
remain open; no instrument was accessed.

## Cascaded FDRV filters and V-STAGE comparison (2026-11-11)

Completed both requested bounded tasks. The strict cascaded_history_pair profile
contains 164 bytes/eight packets, including 154 exact stock bytes at 446..4e0.
The composed independent packet chain is 1,504 logical/stored bytes, ten fragments
and 92 packets. All five actual Fantom relocations match. Six distinct nonzero
constructor coefficients expose both recurrences and old-port stores rather than
the stock identity defaults. Both fixed scale-pair runs match 552,000 memory
values over 12,000 frames/five wraps, ending at origin 1760. Native full callbacks
provide the oracle; their intermediate values never feed the packet model.
Current first/second stores are compared; evolving next-filter prefetch values
and final audio output remain explicitly outside coverage. Eleven stock packets/
172 bytes remain at 4e0..58c. Both original JSON examples assemble and inversely
decode exactly as 164 stored bytes.

Qwen's 110.2-second V-STAGE pass produced scripts/JSON but no final narrative.
Independently rebuilt the comparison with existing bounded mapping/scanner
helpers. Corrected a failed-candidate hash that inflated one distinct-content
count, and a raw/unrelocated FDRV search that missed the real relocated match.
Four exact service windows occur in groups 0 and 1/2. Shared whole-content hashes
include 11,572- and 51,542-byte candidate DSP segments; one real Fantom base8040
post-cubic body matches a bmc1/2 candidate at packet boundaries. Framing alone
does not establish caller/class ownership. Unseen encoding contexts are counted
and exemplified, without claiming new instruction meanings. Failed candidates
remain recorded but excluded from hashes/contexts. C1A source offsets include
the prefix, distinct from outer-tar offsets.

The structural scanner now loads native-image helpers only in native-specific
analysis functions. A regression checks it with an empty corpus directory, so
the firmware comparison requires no ZENOLOGY image. Native mutation, random
scalar, signed-zero, packet timing, wrap and pinned real-corpus checks cover
the new behavior. No Qwen implementation or vendor binary is committed.

All 477 tests pass in 90.751 seconds. Synced the six changed Roland notes with
concurrent-edit guards/backups; all 71 vault notes are verified. This checkpoint
contains only research tools, original examples, tests and documentation.
Physical hardware precision, timing, allocation, entry/return and safe loading
remain unresolved. No instrument was accessed or flashed.


## Complete FDRV arithmetic and V-STAGE caller provenance (2026-11-11)

Completed both bounded tasks. The strict fdrv_output_pair adds 188 bytes/twelve
packets, preserving 154 exact stock bytes at 4e0..57a with authored preloads and
final multiplies. All five Fantom relocations match. The eleven-fragment chain
is 1,692 logical/stored bytes and 104 packets. Final filter literals use distinct
nonzero constructor substitutions; live wet/dry/master gains are nonzero.
Contextual 1464/5567 under 420a performs FMA with incoming I2/I6, unlike plain
multiplication under cascade 5f0a. Exact inverse admission protects the distinction.

The standalone packet-only execute_frame runner returns new state/audio without
mutating inputs. Four synthetic bridges 60..63 are software temporaries, kept
outside the persistent ring; this is an arithmetic composition, not a hardware
wrapper. Independent cache contents/cursors follow packet save/restore controls.
Both 12,000-frame scale-pair runs match all 2,048 ring cells, six cache slots/two
cursors and final stereo audio bit for bit every frame: 24,696,000 scalar values
per variant, five wraps, final origin 1760. No native intermediate feeds the
packet model. Default/nonzero final filters cross wrap with all valid cursor
values, and pure tests cover signed zeros, asymmetric/random inputs and zero/
nonzero gain paths. Both original examples roundtrip as 188 stored bytes.

Qwen's 230.2-second caller study left an initial report and intermediate records.
Independently verified the list/table and pointer locations, then corrected its
ITCM-only scan and literal-pool disassembly mistakes. A pinned tool now proves
the matching bmc1/2 list611008a8 belongs to a RTTI-linked CFspMfxFDRV callback at
61053f1c: it passes the list in r1 through object vtable slot28. The parallel
Fantom callback/list chain is also checked. This proves static class/caller
provenance for the shared body, not whole-program or loading compatibility.

Shared 11,572-byte contents have slot18 dispatch with nearby TestEram assertion
readers, identifying diagnostic-associated reuse. The 51,542-byte program has
checked selected-list dispatch and a 16-byte segment-row reader in both Fantom
and V-STAGE bmc0. Its exact class/function owner remains unresolved. Three tests
check narrow/wide/negative literal loads, real caller/RTTI chains, diagnostic
and row-reader shapes, and changed-input rejection. No worker code was adopted.

All 486 tests pass in 114.547 seconds. Native output/full-state comparisons are
in local/fdrv-output-12000.json; caller evidence is in
local/vstage-program-ownership.json. Vendor files, raw listings, Qwen logs and
reports stay ignored. Synced the six changed Roland vault notes with backups
and concurrent-edit guards; all 71 notes are verified.
Stock 00f8, external IO-store timing, hardware arithmetic, allocation, entry/
return and safe loading are still unverified. No instrument was accessed.


## FDRV live controls and independent FETDRIVE cross-check (2026-11-11)

Traced all 20 native live slots and 14 grouped literal descriptors. The final
filter a group declares 4 copies at 4ea/4ed/536/539; grouped updates are no longer
inferred solely from equal defaults. The direct native live paths pass EnvTC 10
and wait=false. Checked setter target math for drive, wet balance, level and
slope, including Mach-O import metadata identifying dB2Gain's target as pow,
the cubic normalization/FMA order and the pinned 128-entry level table.

Added bounded scalar envelope behavior and owned native increment/VProcSync
fixtures. They cover all 16 selectors, rising/falling ramps, signed zeros,
endpoint/control clearing, interrupted ramps and float32 one-ULP stall escape.
Wait/event processing and synchronization registration remain disabled. Applying
one update before each audio fixture frame is an explicit test convention.
Both 12,000-frame scale pairs match 960,000 envelope fields and 24,696,000 complete
final audio/ring/cache values during 13 setter-derived events, five wraps,
final origin 1760. Native and model envelopes advance independently. The owned
adapter updates native callback coefficient records; it never feeds native
coefficients/intermediates into the packet model.

Fantom's actual RTTI-linked setters confirm local slots 0..4,8,9 and manager
slot b0; its level table equals the desktop table after float32 conversion.
Observed binary32 VMUL/VMLS/VMLA/VDIV target arithmetic differs from desktop
binary64/FMA. No equivalence of target values, execution of ARM32 setters or
hardware envelope timing is claimed. EqFaCal/EqVgCal coefficient generation,
interpolation policy and UI conversions are mapped as remaining work rather
than advertised as implemented control support.

Qwen's 126.5-second independent FETDRIVE review produced a report and scalar
probe. Corrected its packet load/store locations, transfer direction, IEEE-half
wording and fixed32 grid/gain statements. Its scale-insensitivity conclusion was
unsupported. A compact independent scalar/native cross-check now matches 8,224
mixed/shaped values over 2,056 frames, with 1,370 nonzero input-mix cases and
asymmetric inputs. Encoded versus constructor scale changes 3,255 of 4,112 shaped
outputs. No new opcode profile is admitted because the DSP prefix source/alias
and writeback relation remains unresolved. No worker code or raw vendor listing
is committed.

All 496 tests pass in 132.081 seconds. Detailed results are local/fdrv-dynamic-12000.json,
local/fdrv-parameter-static.json and local/fetdrive-independent-crosscheck.json.
Synced five changed Roland notes with backups and concurrent-edit guards;
all 71 vault notes are verified. Hardware loading, control flow, precision, scheduler
cadence and history initialization remain unresolved. No instrument was accessed.


## EqFaCal generation, UI dispatch and dynamic filter replay (2026-11-11)

Recovered the eight numbered EqFaCal branches plus bypass fallback at
20ae90..20b494, including cosine/tangent low-pass forms, shelving variants,
high-pass/all-pass, zero/default behavior and the upper cutoff guard. Scalar
math preserves original division/FMA order. The bounded native oracle executes
the audited original function with owned rate/output buffers, copied switch data
and host libm targets verified through Mach-O indirect symbols. Assertion paths
are excluded; no application, scheduler or hardware is initialized. The CLI
matrix matches 972 coefficient values; irregular-input tests cover both 44100 and
48000 rates. Checked setter stack reads prove structure order a/feedback/delayed
input becomes a/delayed input/feedback in all four three-coefficient stages.

Qwen's 220.2-second UI pass did not save a report and encountered interpreter/
path errors. No worker inference was accepted. Independently executed the original
CMfxFDRVPrm::VUpdatePrm against owned getter/setter recording callbacks. The
five-entry type table is 0/6/7/3/4. Input uses indices 0/1 and fixed type 3; resampling
uses 4/5/6, post0 uses 8/9/10 and post1 uses 11/12/13. Gain division occurs in
binary32 before double promotion; cutoff converts directly from signed integer.
Native checks cover every recovered changed field and all five selectors. The
indices are not claimed as Fantom front-panel or SysEx routing. Future local
worker launches now inherit the checked interpreter and module path.

Generated 38 original filter events from 35 source-checked UI updates, including
changes around 2048-cell wrap. Input C5/C6/C7 uses the existing envelope branch;
resampling/cascades update literal groups before the next fixture sample while
history is retained. The exact-input byte emitter is unchanged. Generated
nonrepresentable values are explicitly quantized before assembly; an optional
native reference policy accepts source doubles only when they encode to the
actual checked stereo fields. Wrong fields, encodings, profiles and nonfinite
substitutions fail closed. No new opcode profile is admitted.

Both 12,000-frame policy runs match 24,696,000 audio/ring/cache values and 960,000
envelope fields, plus 114 source-generator coefficients per run, ending at
origin 1760 through five wraps. Seventy generated literal coefficients differ
from their encoded values; maximum error 4.6971220202252084e-7. Native-double policy
matches the constructor semantics. Encoded policy also quantizes the owned
native callback coefficients; this is not proof of the hardware converter.
The two policies are not asserted to produce identical audio. Existing fixed
drive/post ZENOLOGY native scales stay unchanged; these two runs do not repeat
the preceding Fantom fixed-scale substitution checks. No native audio/state
intermediate feeds the independent packet model.

Eight focused tests pass in 83.952 seconds. The dual-wrap regression needed a
120-second budget: both 60-second attempts reached their time limit; profiling
identified repeated Capstone/constructor/export checks as significant setup work
in addition to sample stepping. No numerical comparison was removed.

The full 504-test run took 862.193 seconds: 499 passed, five older native replay
tests reached their existing 45/60-second subprocess limits. All five errors
were TimeoutExpired. Targeted reruns with unchanged assertions and a local-only
sixfold deadline allowance passed: four in 141.748 seconds, the resampling test
in 24.490 seconds. Thus all 504 tests' assertions passed across the run and
retries; the original full-suite invocation was not a clean pass. Existing
committed regression deadlines were not relaxed. Vendor-free coefficient/UI/
assembly/execution smoke checks and git diff checks also pass.

Synced six changed Roland notes with backups and concurrent-edit guards; all 71
vault notes verified. The attention chime failed with AudioQueueStart (-66680).
Source/numeric/UI reports remain ignored under local/eqfa-*.json; test logs are
local/eqfa-full-tests.txt, local/eqfa-timeout-rerun-tests.txt and
local/eqfa-resample-timeout-rerun-tests.txt. Vendor bytes, raw listings and worker
logs stay local.
EqVgCal/interpolation stability, physical UI routing, scheduler timing, literal
bus precision, entry/return and safe loading remain open. No instrument was
accessed or flashed.


## EqVg generation, setter sequencing and immediate replay (2026-11-11)

Recovered EqVgCal types 0/9..16, the seven active filter formulas, bypass behavior,
Q clamp 0.25..128 and source cutoff assertion boundary. The native oracle contains
only audited original math, copied constants, explicit rate and verified host-libm
imports. The matrix matches 5,400 coefficient values at 44100/48000. Irregular
inputs exposed a one-ULP difference between Darwin combined sincos and separate
sin/cos; the model now preserves the original combined operation. Other platforms'
fallback remains uncalibrated for bit identity. The checked API excludes subnormal
cutoff/rate arithmetic, assertion paths and nonfinite input.

Checked descriptor permutations: raw (g,b,c,d,e) maps to live (g-1,b,c,e,d) at
C10..14/C15..19 and output (g-1,b,d,c,e). Original EqVGenv and EqVG setters run
against owned recording callbacks, including the original generator and
four-argument interpolation predicate. A real pair of stable low-pass endpoints
has an unstable simultaneous interpolation path. The live setter chooses order
by damping change and requests a wait on the first update for unsafe paths. The
literal setter splits unsafe interpolated batches 1+4 versus safe 5, with raw
time argument 100. These are caller decisions; no manager scheduler ran.

Original UI dispatch verifies output table 0/13/14/16/9, binary32 gain/Q divide10,
and live1's fixed Q 0.7070000171661377. Companion slope calls are recorded and
checked. The live0 UI route remains unknown. The 48-event example contains 32
calls from 16 native UI snapshots plus 16 explicit live0 setter inputs. This
filter-only fixture retains fixed slope/wet/drive/level and ZENOLOGY scales;
companion slope changes are not applied. Fantom UI/MIDI/SysEx mapping is unproved.

Both 12,000-frame immediate-policy runs match 24,696,000 audio/ring/cache values,
240 generator coefficients and 240 original setter writes each, ending at origin
1760 through five wraps. Original setter records and source descriptors route
native writes; pure generated coefficients drive the independent packet model.
Thirty-eight output literals differ after explicit encoding; maximum absolute
error is 7.599686759895974e-6. The bounded native-literal reference validates both
occurrences of output coefficient a. No opcode profile or relaxed assembler gate
is introduced; the 1,692-byte/104-packet FDRV chain remains unchanged.

Qwen saved a report but timed out after 220.2 seconds. Several claimed proofs
were wrong (selector behavior, write count and permutation) and were rejected.
Parent independently checked source and executed bounded native fixtures.
All 513 tests pass in 158.000 seconds, without retries. The final nine-test pass
after the subnormal-domain guard also passes in 12.062 seconds. Vendor-free
coefficient/assembly/execution checks, compilation and diff checks pass. Synced
seven changed Roland notes with backups and concurrent-edit guards; all 72 vault
notes verified. The attention chime failed with AudioQueueStart (-66680).
Detailed validation reports remain ignored under local/eqvg-*.json and test logs
under local/eqvg-*-tests.txt. Vendor bytes, raw listings and worker logs stay local.

Remaining: actual manager wait/literal interpolation processing, the separate
six-argument predicate/callers, Fantom ARM32 correspondence, physical precision,
scheduler/history policy, entry/return and safe loading. No instrument accessed.


## Coefficient manager processing and connected EqVg waits (2026-11-11)

Linked 19 pinned original manager/core/envelope/scan/interrupt/wait/flag bodies
into an owned graph. Literal writes and OS mutex/unique-lock/condition-wait/thread
identity primitives are controlled callbacks; no app, task thread or hardware
starts. Original descriptor resolution, live setup, active-bank scan, pending
bitmaps/counts, completion dispatch, task states and sample counter logic execute.
Explicit fixture ticks run one role4 bank scan and one wait-counter update.

Literal amount normalization is max(abs(amount),1), not milliseconds. Unchanged
values skip intermediate writes but receive exact final targets. Amount 100 makes
99 unit-sample wait requests per batch. WaitXsample assigns request+1 to its
counter, so a fresh request 1 takes two explicit counter updates here. Disabled
or external-context sample waits return without time progression. Live wait=true
outside the current subtask takes the original immediate binary32 fallback.
These are software protocol results, not physical sample/block calibration.

Forty literal context cases and 410 wait-driven ticks match; 12,000 live ticks
with 95 interrupted writes match 960,000 record fields plus bitmap/task/counter
state. Source tests span bitmap word boundaries and the final role4 slot 1023.
Both original EqVg setters now optionally dispatch into the owned manager.
The fresh live unsafe-path guard waits 530 ticks, finishes at 1060 and retains
positive sampled Jury margins. Its synthetic preposted-flag counterpart bypasses
the wait and reaches margin about -1.159796856. This establishes a dependency on
flag state; it does not prove stock caller misuse or a runtime race. Literal
batches 1+4 issue 198 wait requests and take 396 explicit fresh-state ticks.

Qwen completed its 111.1-second static pass. Subtask gating/unit wait calls were
independently verified; zero-normalization and swapped count/amount claims were
wrong and rejected. Raw listings and worker logs remain ignored locally.
Eight focused tests pass in 25.376 seconds. All 521 regression tests pass in
363.671 seconds without retries. A direct five-coefficient amount100 check also
matches 500 writes, 99 wait requests and 198 explicit fixture ticks. Vendor-free
scalar/event checks, compilation and diff checks pass. Synced eight changed Roland
notes with backups and concurrent-edit guards; all 73 notes verified. The attention
chime failed with AudioQueueStart (-66680). Detailed reports and logs stay ignored
under local/coefficient-manager-*. The 18 opcode profiles and FDRV
1,692-byte/104-packet arithmetic chain remain unchanged.

Remaining: real caller/task ownership and sync cadence, Fantom ARM32 cross-check,
physical precision/interrupt delivery, history policy, entry/return and safe
loading. No instrument accessed or flashed.


## Fantom ARM32 EqVg and completion correspondence (2026-11-11)

Added a hash-pinned selected-entry Thumb oracle and independent scalar reference.
The original Fantom software binary64 arithmetic/libm helpers execute, then store
five floats. Four active types (9/13/14/16), fixed 48000, Q clamp .25..128 and
fallback (0,0,1,0,0) differ from transferring the desktop generator unchanged.
Float g rounds before subtracting 1. The four-argument stability predicate and
literal interpolation use non-fused binary32 operations. Actual descriptors,
manager slots and FDRV live/postfilter branches are checked; immediate setters
always write g first. The specific FDRV postfilter call selects immediate mode.

The oracle compares 4,080 regular and 500 irregular coefficient fields, 2,000
stability decisions, 48 setters, 48 live-control cases and 20 literal cases. The
latter match 2,160 physical-copy writes and 408 unit-sample wait requests. Original
manager/driver/poll/callback execution confirms stale bit1 clears before control
and target stores; the waited flags3 trace is 1/3/1, preserving bit0. A busy marker
remains 1 without delivered completion and returns 0 after synthetic callback.
This does not transfer the desktop preposted-flag counterexample to Fantom or
prove that the next untagged interrupt belongs to a particular caller.

Unicorn2.1.4 is pinned and kept project-local in this session. RX code, nonexecute
private RAM, fixed entries, write/access guards, assertion traps and a 250k
instruction cap bound execution. No firmware startup, OS task, interrupt
controller or physical MMIO runs. A sandbox SIGILL also reproduces with a
synthetic MOV/BX; execution requires the approved JIT scope. Initial automatic
review rejection was resolved by documenting existing user emulator authorization
and tightening the bounds. No permission or sandbox configuration was changed.

An unresolved negative-amount Thumb IT-path fault is explicitly excluded from
CPU execution; scalar normalization and positive stock amount 100 remain checked.
The fixture versus emulator cause is not isolated. A separate repeat-call fault
is avoided by clearing translation state between selected entries. Firmware bytes
and memory guards were not patched to make these cases pass.

Qwen completed a 43.1-second bounded static review on the Mac Studio. Its bit1
clear/ownership observations were independently verified; its nearby bit2 waiter
was not accepted as the requested bit0 mapping. No raw worker report or listing
is committed. Detailed checks stay ignored under local/fantom-eqvg-*.

Eight focused tests pass in 5.131 seconds. The full snapshot ran 528 tests in
543.402 seconds: 526 passed, and two existing cascade/output replay subprocesses
hit their 45/60-second deadlines. Only those two were rerun, with the same
workloads and assertions and a local 300-second deadline; both pass in 46.209
seconds combined. Repository test deadlines were not changed. The final
admission-only test added after full-suite discovery is included in the eight
focused checks. Vendor-free scalar checks pass (six tests, two corpus skips);
syntax, diff and changed-document links check clean. Eight unique Roland notes
were synced with backups/concurrent-edit guards; all 74 current hashes verify.
The attention chime failed with AudioQueueStart (-66680).

Remaining: concrete manager-query/task callers, actual sample-wait/IRQ ownership
and cadence, physical BMC precision, history policy, entry/return and safe
loading. The 18 opcode profiles and 1,692-byte/104-packet FDRV arithmetic chain
are unchanged. No instrument was accessed or flashed.


## Fantom mode-query binding and mute nesting (2026-11-11)

Resolved the FDRV envelope-selection query through actual source binding, not a
current-task assumption. Four 20-byte managers at 200a0d14 attach system+28 at
manager+10. RTTI links that embedded object to CMyDSPSysMfx; virtual slot4 reads
its per-slot mute nesting word. Original FDRV callers invert the Boolean, so
count 0 enables envelopes and a positive count selects immediate updates.
Constructor/mode paths are separately checked for FDRV, not its neighboring
FETDRIVE class. The source installer, descriptor stride, getter and query are
hash/instruction/RTTI checked.

Added the smallest shared-oracle change: the previous fixed entry tuple becomes
a class constant so the new bounded subclass can admit its four specific entries.
Original getter/query/FDRV/piece/stability/software-math execution matches 20 query
cases, 80 mute transitions and 40 original caller cases across four slots and both
live pieces. Nested on/on/off/off defers boundary helpers until first acquisition
and final release. An off at zero repeats boundary calls without decrementing
negative. Gate/skip helpers and coefficient reads/writes are recorded; their
hardware bodies, task dispatch and real IRQ preemption do not execute.

Explicitly separated three completion domains: timer/sample byte 200845b4 and
IRQ91; clear bit0 of 200847f8 and IRQ80; envelope bit1 of that word and its six DSP
sources. Timer units remain uncalibrated. No task identity test, atomic exclusion,
DSP halt or new safe live-call contract follows from the mode query.

Qwen timed out at 120.2 seconds with only an in-progress report. Its final partial
text incorrectly associated another constructor/vtable with the query. Parent
RTTI/dataflow checks reject it; no worker conclusion was accepted. Raw listings,
worker logs and reports stay ignored under local/fantom-context-*.

Six focused tests pass in 6.166 seconds; all eight existing Fantom EqVg tests pass
in 12.877 seconds after the shared whitelist change. Seventeen related timer,
registered-task, clear, coefficient-envelope and effect-lifecycle checks pass in
0.525 seconds: 31 relevant tests total. Corpus-free checks pass (four model tests,
two corpus skips). The broader unchanged audio/arithmetic suite was not repeated.
Syntax, diff and changed-document links are checked before commit. Markdown-only
vault updates use hash guards, backups and atomic writes. Six changed notes were
synced and all 75 current hashes verified. Detailed results are saved in ignored
local/fantom-context-checkpoint.json. The attention chime again failed with
AudioQueueStart (-66680).

Remaining: actual setter dispatch/task callbacks and masks/exclusion; hardware
completion cadence/precision; history, entry/return and safe engine loading. No
opcode profile or FDRV audio arithmetic changes. No instrument accessed/flashed.


## Fantom parameter dispatch and consolidated mapping status (2026-11-11)

Connected the original unchanged-algorithm outer update 011290ee through the
RTTI-linked CMfxFDRVPrm parameter callback 61032e90, logical live1 fields 2/3,
FDRV setter, manager/mute query and original coefficient math. Mode 0 selects
fallback; modes 1/2 select lowpass. Cutoff is converted to float, gain 0 and fixed
Q 0.7070000171661377. Mode changes also request slope mode-1; slope calls are
recorded rather than applied. Actual raw flags/buffer ABI and registered-task
routing remain unproved. Equal algorithm markers only select the unchanged
fixture path; replacement/RAMCLR/factory processing is excluded.

Ninety-six cases across edge slots 0/3, mute counts 0/2, three modes, two cutoffs
and four changed sets match 360 coefficient writes. Original outer/parameter/
FDRV/piece/stability/software-math bodies execute in the existing bounded
private-RAM oracle. Parameter-interface values/changed flags, coefficient reads/
writes and companion slope calls are controlled callbacks. No app startup, OS
or IRQ tasks, real MMIO or hardware scheduling executes.

Checked complete NVIC task-mask helper bodies: unconditional CPSID/CPSIE, no
incoming PRIMASK save/restore. Arm CMSIS documentation corroborates the instruction
semantics. Registration survey does not identify the nearby DEMO task as an
EFCT worker. Existing RXDT/ASGN bindings remain source facts, without a new
ASGN-to-setter edge. Timer byte+1 is a persistent registration indicator, not
a lock. Already-complete/zero-count cases also prevent a blanket masked-WFI
conclusion. Actual completion/preemption/exclusion still needs evidence.

Qwen saved a usable mask review; its wrapper returned 1 at 60.1 seconds. Parent
checks accept the narrow CPSID/CPSIE observations and reject/narrow the registration
byte-as-lock claim, one polling-PC attribution and unconditional deadlock claims.
Raw worker reports, source listings and numerical outputs remain ignored locally.

Added bmc-mapping-status.md to distinguish structural parsing (original 61,334
packets), the 18 exact DSP sequence profiles, complete offline FDRV arithmetic
(1,692 bytes/104 packets), authored voices/five placements, ARM interfaces and
unverified silicon/loading. Emitter dispatch independently counts 18 profile kinds.
No whole-chip percentage is justified. These control checkpoints add no DSP
opcode profile; no physical engine has run in this research.

All 35 focused/related regressions pass in 4.077 seconds, with no skips: new
parameter dispatch, both prior Fantom CPU studies, timer, registered tasks,
clear, coefficient envelope and effect lifecycle. Corpus-free tests pass (two
model tests, two corpus skips). Syntax/diff/changed-document links are checked.
The unchanged broader audio/arithmetic suite was not repeated. Guarded Markdown
sync updated 11 notes and verified all 77 current hashes. Final metadata is
recorded in ignored local/fantom-dispatch-checkpoint.json.
The attention chime again failed with AudioQueueStart (-66680).

Next: actual parameter-interface producer and raw flags/buffers, then a source-
proved registered callback path with masks and object lifetime. Broader DSP
semantics and hardware entry/return, precision/timing, history and safe loading
remain separate work. No instrument was accessed or flashed.

## Fantom raw snapshot ABI and original change detection (2026-11-11)

Resolved the intermediate parameter-buffer boundary that the previous dispatch
fixture supplied through callbacks. FDRV's factory branch statically binds a
CEfctPrmBufferTemplate<32> at wrapper+8 and stores that embedded interface at
wrapper+4. The original update consumes a signed-16 source array plus an element
count, copies the prefix and computes one changed byte per field. RTTI/vtables,
factory constants and source instructions are pinned to the existing CORE1 hash.

The 20/24/32-capacity routines share the checked behavior: reset sets count zero
and all flags without initializing values; first positive copy marks its prefix;
subsequent copies compare retained values; short updates preserve tail flags;
zero stores count zero, and oversize is a no-op. Original getters read signed
values/bytes without count/index guards. Negative counts and aliasing are excluded
from the safe fixture, rather than claimed rejected by the firmware.

Twenty-four original buffer cases match the independent model and object canaries.
Zero/oversize use null sources. Valid source buffers are preserved by the update,
then overwritten before original getters check the retained copies. The connected
fixture executes reset/baseline copy, original outer update, real value/change
getters, FDRV/mute query and coefficient generation: 96 cases match 360 writes.
Coefficient I/O and companion slope effects remain controlled as before. No
factory allocation, algorithm replacement, registered task or real MMIO executes.

Qwen returned a no-tool source review in 37.8 seconds. Narrow first-copy/zero/
oversize observations were independently verified; two-flag-array and reversed-
storage claims were rejected by address algebra and asymmetric CPU checks.
No worker code was accepted. Source listings and worker text remain ignored/local.

Six focused tests pass; all 27 related buffer/dispatch/mute/EqVg/task checks pass
in 14.402 seconds. The strengthened source-overwrite check is verified separately
by the direct CPU selfcheck. Four model tests pass without corpus (two skips).
Changed links, syntax and diff checks accompany the checkpoint. The unchanged
broader audio/arithmetic suite was not repeated. Markdown-only vault syncing uses
hash guards, local backups and atomic writes; its manifest is retained locally.
Five notes were updated and all 78 current hashes verified. The attention chime
again failed with AudioQueueStart (-66680).

Next trace the source/count producer and registered callback route, retaining
lifetime and priority/mask evidence. No DSP opcode profile is added; the 18 exact
profiles and 1,692-byte FDRV arithmetic reference remain the current DSP boundary.
Physical precision/timing, history policy, entry/return and safe loading remain
unverified. No instrument was accessed or flashed.

## EFCT registered source route and stock FDRV snapshot producer (2026-11-11)

Connected a concrete source path beyond the previous synthetic snapshot input.
Normal application setup calls 01126cec; it registers task 8 named EFCT, callback
01126a6d, priority argument 28 / byte e0. The map selects IRQ139 and vector0110026c
points to handler0110225c, which reads callback slot20084978. The callback consumes
pending/transition words20083e7c/80 and reaches producer610835d0 through a veneer
and adapter. It is distinct from ASGN/task5 and the nearby DEMO/task6.

Factory TBH entry algorithm 85 selects the checked FDRV construction branch.
Its typed store has an 84-byte part stride and descriptor range 2840..2865; the
producer supplies 22 values, IDs2844..2865, into the capacity 32 buffer. Logical
fields 2/3 are source IDs 2846/2847, halfwords at offsets14/16. The original reader
chooses signedness from the minimum and substitutes default values on range
failure. Cutoff 19000 becomes 3740; mode 3 becomes 2. This is not edge clamping or
an inference of physical panel labels. Earlier 32-field/direct-setter fixtures
remain distinct from this stock producer.

Original notifier01126d2e processes a local 21/84 part notification, sets the
pending bit and requests task 8. The bounded fixture runs that notifier, IRQ
handler body, callback, producer, original descriptor lookup/read, buffer and
FDRV/mute/coefficient math. All 288 selected route cases match 1,080 writes;
four further cases verify descriptor fallback. Dirty consumption and handler
invocation/activity state match. Only live1 fields 2/3 change; the type stays 85
and owner state selects the steady path, excluding replacement/RAMCLR.

Task signaling, NVIC helpers and post-apply hardware routing are recorded;
command-ring input is controlled empty. Actual exceptions, OS startup, preemption,
physical NVIC/peripherals, factory allocation/lifetime and external host commands
are not executed. The source calls enable-task5 before module apply: disabling
ASGN around acquisition does not establish exclusion during parameter application.

Qwen returned a no-tool review in 23.1 seconds. Scratch/source/count observations
were independently checked; its replacement-target identity, enable/apply order
and task5-consumer inference were rejected by source and event-order checks.
No worker code was accepted. Listings and detailed reports remain ignored/local.

All 32 related producer/buffer/dispatch/mute/EqVg/task regressions pass in 51.878 seconds.
All five final focused checks also pass in 19.507 seconds; three
model tests pass without corpus, with two skips. Syntax, diff and changed-note
links are checked. The unchanged broader DSP/audio suite was not repeated.
Markdown-only vault updates retain expected-hash guards, backups and atomic writes.
Six notes were updated and all 79 current note hashes verified.
The attention chime continues to fail with AudioQueueStart (-66680).

Next recover upstream typed-store writes and their notification/host boundary.
Runtime masks/exclusion, completion cadence, hardware precision/history,
entry/return and safe loading remain separate requirements. No new DSP execution
profile is added; the 18 profiles and 1,692-byte arithmetic chain are unchanged.
No instrument was accessed or flashed.

## Generic stream writes and original EFCT finalization (2026-11-11)

Replaced the producer fixture's prepared final store and constructed notification
with original CMUSE_PrmStmSF construction, scalar/block writes and finalization.
Generic live1 stream IDs 599/59a share store offsets 14/16 with FDRV typed
IDs b1e/b1f (2846/2847 decimal). Generic fields 597..5b6 are halfwords; block
prefixes are IDs relative to stream base 587, not raw store byte offsets.

The scalar base receives r0 object, r1 value, r2 ID. It stores low 16 bits without
range validation or equality checking, and expands dirty minimum/maximum using
the ID. The reader's later algorithm-specific validation remains distinct:
65537 writes mode 1; 65539 writes raw mode 3 then reads default 2; cutoff 66536
writes 1000; cutoff 65535 reads default 3740. Both writer forms match that pipeline.

The original finalizer emits 21/84 even for an empty write transaction. A single
dirty ID also emits 21/9f with that generic ID. Two repeated identical scalar
writes produce two notifications but zero coefficient writes. Finalization does
not reset dirty markers. Bits 6..12 of the part word retain prior stack contents;
a 5a stack canary disproves the assumed-zero interpretation. Type-header writes
request a separate transition path and are excluded, as is optional external
serialization selected by the finalizer's second argument.

All 576 selected scalar/block write-to-setter cases match 2,160 coefficient writes
and 864 local notifications. Eight boundary cases verify wrapping/defaults. Store
write guards permit only the requested parameter bytes; full part storage and
dirty ranges match the independent model. Original local notifications reach the
existing handler/EFCT/FDRV path. Hardware/OS/exception effects remain controlled
as in the preceding checkpoint; real IRQ arrival, preemption, object lifetime,
external commands and safe loading are not established.

Qwen returned a no-tool review in 19.6 seconds. Truncation/no-value-validation
observations were independently confirmed. Dirty-ID/value conflation, null-store
versus descriptor interpretation, reserved-zero assumption, argument numbering
and merged neighboring function claims were rejected. No worker code was accepted.
Listings and detailed reports stay ignored/local.

All 37 related store/producer/buffer/dispatch/mute/EqVg/task tests pass in 61.201
seconds. Three new pure tests pass without corpus, with two skips. Syntax, diff
and changed-document links are checked; the unchanged broader DSP/audio suite
was not repeated. Markdown-only vault updates use hash guards, backups and atomic
writes. The attention chime continues to fail with AudioQueueStart (-66680).

This checkpoint updated four vault notes and verified all 80 current note hashes.

Next trace block/finalizer veneers 01134574/0113457e and scalar/finalizer adapters
61080abc/61080ac4 to an incoming stream owner/caller. The latter reads serialization
flag 20081980; its runtime value/owner remain unproved. Host/CORE0 framing and the
physical entry/return, precision/history/timing and safe loading gaps remain.
No DSP profile was added: 18 exact profiles and 1,692-byte FDRV arithmetic remain
unchanged. No instrument was accessed or flashed.

## Assignment queue and original parameter-edit reception (2026-11-11)

Extended the control replay upstream through original assignment-word copying,
ring enqueue/dequeue, the registered ASGN handler/callback, CUMDWRxPRMEdit
reassembly and selector84 block dispatch. The same stock stream writer/finalizer
then reaches the checked EFCT/FDRV path. All 576 selected cases match 2,160
coefficient writes, consuming 1,584 words and producing 864 local notifications.
Empty-ring cursors 0 and 2047 exercise wrapping; overwriting input storage before
consumption verifies that the forwarder copies the word. All three terminal
tags and an all-ones cutoff/default case are checked.

The incoming selector explicitly finalizes with serialization false, including
with a nonzero global-flag canary. Separate scalar adapters bind to RTTI
CEZSNDTonePrmSFSub; their higher UI caller and flag runtime meaning remain open.
The receiver's stream object expires with its stack frame, so dirty ranges are
captured at finalizer entry. The RXDT forward edge is source-checked only.

Qwen supplied a no-tool encoder draft in 46.0 seconds. Review retained its
chunk/tag algorithm, tightened part validation and removed unnecessary branches
and commentary; independent tests replaced its incomplete tests. The first CPU
run exposed a fixture Thumb-resume bug at an intercepted NVIC store, which was
fixed before the successful checks. This was not a firmware defect.

All five focused tests pass in 61.560 seconds; all 42 related regressions pass
in 118.925 seconds. Without corpus, three tests pass and two skip. Syntax, diff
and changed-document links are checked. The unchanged broader DSP/audio suite
was not repeated. Vault synchronization uses Markdown-only expected-hash guards,
backups and atomic writes. The attention chime fails with AudioQueueStart (-66680).

Next bind the internal records to readable host block construction/serialization
across the missing CORE0 peer. Live IRQ delivery, preemption, concurrent queue
ownership, silicon precision/history and safe loading remain unverified. No new
DSP profile is added: 18 exact profiles and 1,692-byte FDRV arithmetic remain.
No instrument was accessed or flashed.

## Original Linux block constructor and serializer (2026-11-11)

Added a source-pinned AArch64 replay of mi078 kind-7 construction and serialization,
plus separate metadata/data fields in the existing offline capture decoder.
All 108 authored cases match an independent byte-layout model and the capture
reader: 12 payload sizes through 0x660, three scalar patterns and three canaries.
The original constructor copies input storage; overwriting it before serialization
preserves output. Inline block data is limited to three bytes because four metadata
bytes share the seven-byte payload. Larger records serialize native bytes0–7,
metadata at+16, length and copied data; the native pointer is omitted.

Canary tests show inline unused bytes and variable prefix bytes4–7 retain seeded
memory. They are opaque, not presumed zero; no live memory-disclosure claim follows.
An aligned direct B/BL scan pins 37 constructor sites. Source tracing identifies
the generic descriptor-derived byte-range helpers and their subsequent separate
kind8 packed notification. Neither the paired notification nor queue ownership was
executed, and no host-to-CORE1 selector84 transformation is established.

Qwen's no-tool review returned in 16.6 seconds. Its copying observation was
corroborated; incorrect inline limit, field placement, stack/register and wire-size
claims were rejected. No worker code was accepted. Source code, allocation/copy
ELF imports and actual private-CPU output independently establish the reported
layout. Allocator, memcpy, reference-count helper and output sink are intercepted;
no stock process, physical device or network transport runs in the fixture.

All 13 related host/IPC/SysEx tests pass in 27.088 seconds. Without corpus, six pass
and two skip. Syntax, changed-document links and diff whitespace are checked.
The unchanged broader DSP/audio and previous ARM control suites were not repeated.
Vault notes use Markdown-only expected-hash guards, backups and atomic writes.
The attention chime continues to fail with AudioQueueStart (-66680).

Next trace a particular host parameter family through its descriptor/getter and
paired notification, then correlate readable comparison-peer code or saved traffic.
CORE0 translation, physical scheduling, silicon precision/history, entry/return and
safe loading remain open. No DSP profile is added; 18 exact profiles remain.

## Registered host MFX families and paired range messages (2026-11-11)

Compared 48 generic MFX and 26 algorithm85/FDRV typed descriptor tuples between
mi078 and CORE1. Defaults, bounds, byte offsets and native widths match with a
2,071-ID shift in these ranges; other host encoding flags and a universal ID
conversion are not claimed. Host family6's fixed getter and family7 contexts0/1
select three contiguous 84-byte stores. Their CORE1 slot assignments remain open.

The private CPU fixture executes the original global binding constructor,
registered callbacks, parameter scope/getters, typed-to-generic conversion,
block/range constructors, message retaining wrapper, routing, temporary destruction
and serialization. All 432 matrix cases match: 216 no-send cases and 216 ordered
block/range pairs, totaling 432 messages and 8,928 block data bytes. Three separate
status-header force-full cases pass. Full generic updates cover 80 bytes, not the
entire 84-byte allocation stride. The block retains a 16-bit index; its kind8
notification retains 14 bits. Generic/typed IDs can send identical bytes with
different range notification payloads.

The first replay caught a reversed CSEL interpretation in the independent model:
byte3 bit0 forces the full range, and bit1 enables sending. A focused synthetic
register trace resolved it, followed by all four flag combinations. No firmware
or emulator instruction defect was inferred. Qwen returned a no-tool draft in
14.3 seconds; its nibble layout was corroborated, but family/index header packing
and boolean validation were wrong. No draft code was accepted.

Output queue storage, pthread mutex effects, allocation/copy/reference helpers
and free remain controlled. Native message/payload snapshots are captured at the
queue boundary and later restored for original serialization after the original
temporaries expire. Allocation/release counts, poisoned free storage, store
invariance, mutex nesting restoration, message order and payloads are checked.
The upstream host scalar writer, live Linux worker and missing CORE0 peer do not
execute; no physical device or interrupt is involved.

All 17 related family/block/IPC/SysEx tests pass in 31.069 seconds. Two model tests
pass without corpus, with two skips. Syntax, changed-document links and whitespace
are checked. The unchanged DSP/audio and earlier CORE1 control suites were not
repeated. Vault sync uses Markdown-only expected-hash checks, backups and atomic
writes. The attention chime continues to fail with AudioQueueStart (-66680).

Next execute the host scalar-write transaction and trace a readable comparison
peer's handling of this precise paired format. Host-to-CORE1 conversion, physical
store/slot identity, silicon precision/history, scheduling, entry/return and safe
loading remain unresolved. No DSP execution profile is added; 18 exact profiles
remain. No instrument was accessed or flashed.

## Original host scalar-edit wrappers and clamped writes (2026-11-11)

Executed original family6/7 wrappers 00478d60/00478dd8 through transaction
construction, descriptor-clamped scalar writing, dirty-ID tracking, destruction,
registered MFX callbacks, routing and original serialization. The wrappers set the
block-send bit themselves. All 648 cases match 2,268 captured messages: 1,296 BMC
output messages, 648 local route0a notifications and 324 optional local route4
notifications. Seventy-two unchanged stores still receive one original halfword
write and their notifications. Guards check the exact requested cell/value and
all bytes of the three selected stores afterward.

The host clamps signed32 input to descriptor bounds before storing. For value65537,
generic mode/cutoff IDs3504/3505 store20000, typed mode4917 stores2 and typed
cutoff4918 stores16000. This differs from CORE1's recovered low16 stream write.
The transaction initially notifies local route0a with supplied IDs, then its family
callback sends kind7/8 and records converted generic IDs. When byte04db0438 is
seeded nonzero, destruction emits another kind1 to local route4 with those
converted IDs. No live flag value/owner or external transmission follows.

Original parameter-scope nesting restores the counter after two intercepted lock
calls and one unlock. The local receiver list, route4 consumer and BMC output queue
are captured at their entries; no consumer, actual mutex effect, process thread,
physical device or peer bridge executes. Native message snapshots are restored for
original serialization after original temporaries expire. Multi-write transactions,
read-only parameters and type changes remain outside this fixture.

Qwen returned a small clamp-model draft in 6.5 seconds. Its exact integer/signed32
checks and boundary choices were reviewed and adopted; independent tests and
original-code comparisons verify them. The first negative-write guard incorrectly
compared Unicorn's full STRH source operand with a halfword. Comparing the low16
stored bits, while checking final memory independently, fixed that fixture error.
No firmware or instruction-emulation defect was inferred.

All 21 related write/family/block/IPC/SysEx tests pass in 108.297 seconds. Two new
model tests pass without corpus, with two skips. Syntax, changed-document links
and diff whitespace are checked. The unchanged DSP/audio and previous CORE1
control suites were not repeated. Markdown-only vault updates use expected hashes,
backups and atomic writes. The attention chime fails with AudioQueueStart (-66680).

Next bind local receiver/queue registration and drain behavior, and seek readable
peer evidence for the distinct host block/range formats. New independently
supported DSP encoding contexts remain useful offline work. Physical slot mapping,
silicon precision/history, interrupt timing, entry/return and safe loading remain
open. No DSP execution profile is added; 18 exact profiles remain. No instrument
was accessed or flashed.

## Original local range registry, coalescing and drain (2026-11-11)

Bound the host route4 receiver to its actual ELF static initializer and provider
registry. Initializer00438240 appears in init_array and installs the allocated
registry at0424bb20 after original constructor00c05580. Native execution performs
78 allocations, including77 provider objects. Family6 uses RTTI
CIDMinMaxBlock<1,1>; family7 uses CIDMinMaxBlock<1,2>. Their actual lookup/inverse
methods execute, rather than an authored provider table. The selected three records
have24-byte stride and min/max/family plus next/previous links.

All777 cases consume2,178 original packed/routed kind1 notifications and produce
1,488 coalesced emitter-entry calls. Repeated records merge numeric bounds and retain
first-arrival order; all min/max/link state resets for reuse. Every case includes a
second empty drain that emits nothing. The matrix spans length0–3 sequences from
six notifications, three stack canaries, interleaved contexts and bounded index/
context aliases. Source getter aliasing is observed, not a valid caller-domain or
physical BMC mapping claim. Original wake code sets its pending flag and requests
one condition signal per incoming message; drain delay requests are intercepted.

The SysEx emitter remains intercepted. Source tracing shows its Cff range/address
encoders, F0/41 header construction, kind2 wrapper and route08 output edge. This is
distinct from immediate kind7/8 block output and is not a proved CORE1 stream
translation. Route0a consumers, complete emitted bytes and live endpoint meanings
remain open. The worker's infinite loop and actual condition/mutex/sem behavior do
not run; setup, allocation, cleanup registration and OS effects are controlled.

The complete provider constructor exceeded the small-fragment instruction cap;
a separate bounded allowance and private FP/SIMD enablement permit its original
initialization stores. No firmware or arithmetic-emulation defect was inferred.
Qwen returned a model draft in4.6 seconds. Its FIFO/range-union algorithm was
retained, with redundant set/linear-search state replaced by an ordered dict;
independent tests and original-code results verify it.

All17 related receiver/block/IPC/SysEx tests pass in46.883 seconds. Two pure tests
pass without corpus, with two skips. Syntax, changed-document links and whitespace
are checked. Unchanged DSP/audio, host scalar/family and CORE1 control suites were
not repeated. Vault synchronization uses Markdown-only expected-hash guards,
backups and atomic writes. The attention chime fails with AudioQueueStart (-66680).

Next prioritize independent port/coissue proof for OSC's packet27a short5d50
candidate, preserving the known miscellaneous-family counterexample. Queued SysEx
and route0a consumers remain host leads. Missing peer/physical slot mapping,
silicon precision/history, interrupt timing, entry/return and safe loading remain
open. No DSP execution profile is added;18 exact profiles remain. No instrument
was accessed or flashed.

## OSC short literal add, FMA producer and signed32 fold (2026-11-11)

Added strict osc_bias_wrap assembly/disassembly and packet interpretation: 52
logical/stored bytes, six packets, comprising an authored preload and 42 stock
bytes at OSC264..28e. This raises the executable subset from18 to19 exact sequence
profiles. All four Fantom OSC body placements match the desktop context after
explicit resource substitution. This does not add a whole oscillator or general
5d4x/misc decoder, and the existing FDRV chain remains1,692 bytes.

Native source tracing resolves a hoisted quarter literal: d0 is defined as.25 at
29590 and preserved through the FMA at29748. The bounded path computes3*first,
FMA(second,.25,scaled), adds.203125, then performs the native signed32 fold and
stores P5 twice. A distinct old P2 marker store and coissued P4 load are checked.
Constructor records bind every native read/store to its program field. Short5d50
in this header remains distinct from JDMLT's miscellaneous-family use.

All8,460 native cutpoint checks pass:141 inputs, five layouts (desktop and four
Fantom), three ring origins and four endpoints. Every native call additionally
checks all2,048 ring cells for unintended writes. The packet interpreter matches
the intermediate values, marker and outputs. Native code is source-pinned and
branch-free; injected register-copy bridges and original pointer/literal setup are
checked. The fixture runs in private executable memory, without device access.

Qwen returned boundary-input generation in4.8 seconds. Its construction and exact
recomputation filter were reviewed and retained, with deterministic sorted output.
Thirteen exactly reconstructed boundary inputs supplement128 asymmetric random
triples. The reference preserves negative odd-integer endpoints and signed32
normalizer-overflow quirks; non-finite, overflow and out-of-domain inputs reject.
This is an explicit binary64/native-FMA policy, not silicon numeric calibration.

All42 focused OSC/subset/interpreter/corpus/phase/short-add tests pass in14.653
seconds. Three pure tests pass without corpus, with three skips. The original JSON
example emits52 stored bytes and decodes to the identical spec. Fixed-field
mutations, aliases, numeric boundaries, source identity, syntax, Markdown links
and whitespace are checked. Broader DSP/audio and unrelated ARM host/control
suites were not repeated. Vault sync uses expected hashes, Markdown-only writes,
backups and atomic replacement. The attention chime fails with AudioQueueStart
(-66680).

Next seek an independent negative-literal short-add/source-port context or another
self-contained OSC window. General opcode semantics, complete oscillator/state
flow, missing peer/physical ownership, precision/history, interrupt timing,
entry/return and safe loading remain unresolved. No instrument was accessed or
flashed. The marker preload is authored offline state, not proof of a free cell
or a hardware allocator/voice-planner integration.

## Paired negative-bias chains and nonunique opcode candidates (2026-11-11)

Corrected the short-add inventory: GASSPH, GASSDLY and GAMPSIM each contain two
native additions of the same -.25 constant, rather than one uniquely matched
add. The original first-add addresses remain candidates alongside14a680,
2fa200 and324fe8. Both native chains are now checked independently through
clip, magnitude, bias, zero floor and1.75-minus-floor gain. Every reused constant
and intermediate is checked across the original compiler interleaving. Native
temporaries are not treated as DSP port numbers.

Added negative_short_add_study.py, focused tests and the corresponding study.
All8,430 original ARM64 dependency-slice cutpoints match the scalar reference:
281 inputs, six chains and five endpoints. Inputs cover signed zeros, subnormals,
quarter/clip boundary neighbors, maximum finite values and256 deterministic
random values. These are register-only slices, not whole callbacks or a DSP
packet interpreter extension. Upstream producers, full multiplication/mixes,
memory effects and silicon behavior stay outside this probe.

The pinned Fantom scan covers377 render segments /36,793 packets. Thirteen
neighborhoods match the three desktop contexts after explicit resource-word
substitution: four GASSPH, four GASSDLY and five GAMPSIM. Four more uses under
header5e09 remain unresolved and receive no short-operand or semantic admission.
Earlier1c90/0d90 contexts also contain-.25; their header families and literal
consumption remain unproved. Constant equality alone cannot select the add that
implements5d52. The executable subset remains19 exact profiles.

Qwen's supplied-evidence review returned in25.5 seconds. It conflated compiler
temporaries with DSP ports, incorrectly required temporary results to be stored
to memory, and misquoted an immediate instruction. Its opcode conclusions were
discarded. Native checks, paired candidates and Fantom matches were independently
implemented and verified; no worker code was accepted.

All23 focused negative-bias/inventory/header/OSC tests pass in16.204 seconds,
including the original OSC native/ring regressions. Four pure tests pass without
the corpus, with four skips. Tests reject changed controls, malformed/unknown
contexts, changed image identity, changed arithmetic and clobbered constants.
The header corpus retains its previously documented named-width exception;
no generic layout change is made. Markdown links, Python syntax and whitespace
are checked. Unrelated full audio and ARM host/control suites were not repeated.
Vault synchronization uses Markdown-only expected hashes, backups and atomic
writes. The attention chime still fails with AudioQueueStart(-66680).

Next establish the earlier5a/b1 layouts and ded4/maximum producer effects,
accounting for coissued operations and both channels before binding short5d52.
No instrument was accessed or flashed. Physical arithmetic/timing, general ISA,
whole-engine execution, entry/return and safe loading remain open.

## Low-token handoff checkpoint (2026-11-11)

The owner requested the next priorities and a good stopping point for another agent.
Added agent-handoff.md with the verified179ebee research state, ordered ISA and
transport/loading work, reproducible commands, artifact identities and note-sync
constraints. No implementation or decoder change was made in this pass.

A scratch four-operation rank rule matches the six existing anchors and predicts
4b=0124,5a=1122,5c=1124,62=1224. It remains a fitted hypothesis, not a proof or
general header grammar. The handoff records an independently rejected direct
literal binding: GASSDLY native object+b8 represents field22b, not23c, despite
matching defaults. Shared representative ownership remains unproved. Both the
lead and the failed check are preserved in ignored local/mixed-bias-layout.

This documentation-only checkpoint checks Markdown links and whitespace. Native
tests were not rerun; the prior23-test and8,430-cutpoint results remain explicitly
attributed to179ebee. The full goal remains incomplete.

## Standalone maximum consumer and store checkpoint (2026-11-11)

Added max_control_study.py and tests for the known-family9450 contexts in VMCP
and SUST. Constructor records bind their three-byte biases1/0 to actual double
loads, and exact data records bind the output stores to fields a6/ca and cells3/6.
Original zero and clip constants are checked through the compiler interleaving.
The unknown incoming DSP port, preceding predicate and coissued long operation
are explicitly excluded. No new opcode/profile or whole-packet replay is claimed.

All5,058 native cutpoints pass:281 finite inputs, two contexts, three ring origins
and three endpoints. Each call checks the complete2,048-cell ring and unchanged
constructor context. Only the final cut may write its masked target. The original
40-byte native tails supply arithmetic and stores; checked register-copy bridges
provide the owned buffers and input ABI. The callback pointer graph is verified
statically. Signed-zero normalization is explicit: Python max(-0.,0.) retains
negative zero, while the original FMAXNM with +0 returns +0. VMCP's final stock
output is constant1, so intermediate comparisons remain necessary. Stock bias0/1
never exercises the lower-clamp selection; it is checked statically here.

The Fantom scan matches eight complete consumer neighborhoods, four for each
stock bias, out of44 control occurrences across377 segments /36,793 packets.
The other36 control packets receive no inherited meaning. Structural relocated
matches are not BMC execution. General source-port identity and mixed-header
ded4/maximum effects remain the next arithmetic proof; the subset remains19
exact execution profiles.

Qwen's bounded scalar/test review returned in6.7 seconds. Its signed-zero claim
was disproved by Python and original native execution, and its suggested negative
test was already covered. No worker code was accepted. All14 focused maximum,
negative-bias and limit-control tests pass in10.944 seconds; two pure tests pass
without corpus and four skip. Input/context mutations, image identity, native
arithmetic changes and a clobbered zero are rejected. Syntax, relative Markdown
links and whitespace are checked; unrelated full audio/host suites were not
repeated. Handoff and Roland notes include this follow-up. Markdown-only note
writes retain expected hashes, backups and atomic replacement. The attention
chime still fails with AudioQueueStart(-66680).
