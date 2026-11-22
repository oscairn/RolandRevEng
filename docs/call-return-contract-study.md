# Implicit call/return contract and saved continuation

2026-11-19. Static file/Capstone 5.0.7, no target, REA or native execution.
Pins the prepared ZENOLOGY arm64 image (SHA-256
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`) and the
Fantom-0 bmc0 CORE1 payload (SHA-256
`6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154`).
`tools/call_return_study.py` reproduces the counted and decoded facts below
deterministically and emits `local/call-return-study.json`; text marked cited or
hypothesis is not produced by it.

**Result: the `0080` packet's doubled-address reading is supported but not
resolved, and a complete call/return execution rule does not land.**
The control word `0080` occurs once in the 75 primary render streams. If it owns
the pool halfword `0x43c2` (the literals do not claim it; that ownership assumes the
packet has no padding, which is not tested), that operand doubled is the absolute
byte address of the terminal standalone `00f8` return stub. The tool checks only
that `0080` is unique as a control word; it does not show that no other packet
carries a program address. The earlier
[condition-fields study](condition-fields-and-implicit-return-study.md) already
reports a DSP5 parent numeric reference to `8000` at `3f02` (`00aN`) and already
described the doubled-address match, with ownership as the open question. `00f8` itself is a family-3 operation with **no explicit operand
in any observed packet**, so its return destination must come from implicit
architectural saved-continuation state whose identity is not yet identified.
That `SetExeMode` is CORE1 per-DSP schedule control rather than the render
CALL/RETURN mechanism is a hypothesis (section 3).

## What this study checks

### 1. `0080` occurs once, and its unclaimed pool halfword doubles to the terminal `00f8`

Across all 75 primary render streams (5,101 packets: `call_anchor.primary_streams`
and `call_anchor.primary_packets` in the report), the control word `0080`
appears exactly once, at JDMLT_B primary segment packet `0x11c` (header `2d08`,
families `(1, 1, 3)`). Its packet:

```
0x11c: 2d08  1462  5565  0080  43c2  3000  0030  0000
         │     │     │     │     └ pool byte 0-1 (unclaimed)
         │     │     │     └─ family-3 control 0080
         └ family-1 controls (three-byte literals)
```

The two family-1 controls `1462`/`5565` reference three-byte literals at pool
offsets 2 and 5 (re-decoded by `header_study.reference`; width 3 each). That
leaves pool bytes 0-1 (`43c2`) **unclaimed by the literal operations**, so the
single family-3 control `0080` is the only remaining control in the packet. This
ownership argument assumes every byte not claimed by a literal belongs to a control,
that is, that the packet has no padding; nothing here tests that assumption.

The CORE1 label writer ([label-target encoding](label-target-encoding-study.md))
converts an even byte target to a halfword value by a logical right shift of one
before counted field writes. Applying that convention to `0080`'s operand gives:

```
2 * 0x43c2  = 0x8784            (restore the byte target from halfword >> 1)
0x8784 - 0x8000 = 0x784         (JDMLT_B primary segment base 0x8000)
packet at 0x784  = [0x0b02, 0x00f8]   ← terminal standalone 00f8 return stub
packet at 0x788  = [0x0001]           ← compact NOP successor
```

So under the halfword-scaled addressing convention the `0080` operand names
exactly the final standalone `00f8` in the same segment. `0x43c2` as a *direct*
(undoubled) relative is `0x43c2`, far outside the `0x78a`-byte segment; as a
direct absolute it is below the `0x8000` base. The doubled interpretation is
the only one that lands on an in-segment packet boundary, and it lands on the
terminal `00f8` — which is the entire reason this is treated as a return-stub
reference rather than a coincidence. The report checks both undoubled readings and
rejects them (`call_anchor.undoubled_readings_rejected`; the tool fails if either
lands inside the segment).

**Does this prove `0080` is CALL or JUMP? No.** The doubled-address reading
would specify *which architectural value the operand denotes* (the halfword-scaled
byte address of the terminal `00f8`) and *which op supports a halfword address
operand* (`0080`). It does not say whether `0080` saves a return continuation
(a call) or transfers without one (a jump), what register/stack holds a saved
continuation, or when the next instruction issues. Those remain the exact
unresolved boundary.

### 2. `00f8` carries no explicit operand

`00f8` is a family-3 operation. `return_inventory` (from the condition/return
study) finds 79 occurrences across 75 primary render streams, 70 classified
family-3 and 9 in unresolved headers. Two concrete proven forms:

- **Standalone** `0b02 00f8` — header `0b02` is family 3, one control word,
  and the packet has an **empty pool** (4 occurrences, including the JDMLT_B
  terminal stub and DSP4's six-byte empty-effect stub).
- **LINEDRIVE/FETDRIVE suffix** `3d06 00f8 8fe0 cfe2 2018 2019` — families
  `(3, 4, 4)`, `00f8` is the family-3 control, and the two pool halfwords
  `2018`/`2019` are the indexed-transfer address fields for the sibling
  `8fe0`/`cfe2` operations. `00f8` takes **no pool byte of its own**
  (32 occurrences, also in LINEDRIVE `0x232` and FETDRIVE `0x1ba`).

Both forms are required by the study and both are exercised by the test suite.
49 of the 79 occurrences have `ff70` in the following packet — the stock mute
gate that `SetMuteMode` patches (see [kernel ABI](kernel-audio-abi-study.md)).
45 of them are the plain packet `0a02 ff70`; the other 4 have `ff70` co-issued
under headers `3a06` (2) and `1b04` (2)
(`return_placeholder.following_ff70_by_successor_header`). In all 49, `ff70` is in
the next packet, never in `00f8`'s own packet.

Because `00f8` never carries an explicit destination, if it returns it must
read an implicit saved-continuation value (a numbered BMC register or a return
stack) populated by whatever invoked the segment. That value's location is the
single identified gap.

### 3. `SetExeMode` callers (read from CORE1) and a hypothesis about their layer

Read from the pinned CORE1 payload by `trace_setexemode` (digest `6d95449a…`
checked): the veneer `0x61076aaa` targets `0x01130b6c`, whose assertion string is
`void CBmcDspDrv::SetExeMode(`, and routine `0x610016b0` makes five calls through
that veneer with `(dsp, mode, argument, event)` = `(0,2,0,3)`, `(1,0,0,3)`,
`(2,2,0,3)`, `(3,0,0,3)`, `(6,2,0,3)` (decoded by `jupiter_c1_study.enable_calls`).

Cited, not re-derived by this tool: `SetExeMode` packs
`event << 28 | mode << 24 | argument` into a per-DSP execution-control register
(`0x4110X310` for DSP 0-5, `0x41102310` for MDSP), and `GetExeMode` (`0x01130be6`)
reads mode bits 25:24 ([loader map](BMC%20DSP%20packet%20and%20loader%20map.md),
[JUPITER-X CORE1 study](jupiter-crossmodel-c1-study.md)). Mode 0 = stop and
mode 2 = run are **not established**.

**Hypothesis, no evidence here:** these are host-side schedule-control writes and
not the render CALL/RETURN mechanism of `00f8`/`0080`. Nothing in this study tests
the relation between the two layers.

## The precise unresolved boundary

Proven (this and prior studies):

1. Halfword label-target encoding: even byte targets are stored `>> 1`
   (CORE1 label writer).
2. `0080` occurs once as a control word in the primary render streams; the pool
   halfword its packet's literals leave unclaimed, `0x43c2`, doubles to `0x8784`,
   the terminal `00f8`. (Ownership of that halfword assumes no padding.)
3. `00f8` is a family-3 operation with no explicit packet operand in any
   observed packet (standalone empty pool; co-issued pool is sibling
   indexed-transfer addresses).
4. The JDMLT_B sequence selector dispatches four callee regions; each ties a
   native store to a `00f8` near site (jdmlt study), constraining the state a
   matching DSP execution must produce.
5. The five stock `SetExeMode` caller tuples (read from CORE1). That they are
   distinct from render control flow is a hypothesis.

Not yet proven (the exact saved-continuation gap):

- A numbered BMC register or condition bitfield that selects/holds the saved
  continuation for `00f8`.
- Whether a return stack exists, how calls nest, and whether `0080` saves a
  continuation (CALL) or not (JUMP).
- Transfer/issue delay and the number of packets executed per return (`00f8`
  is one family-3 control; whether a `0001` compact NOP after it is a delay
  slot, a filler, or genuinely later execution is undetermined).
- Whether `00f8`'s destination is per-DSP static state or a dynamic stack; the
  four JDMLT callee `00f8` sites are in different regions, so the same `00f8`
  opcode serves multiple return sites and must be resolving a per-invocation
  value, but that value's location is still unknown.

**No native SIMD/native-ordering evidence is used as DSP return proof.** The
native predicate anchors and def-use checks in the condition/return study are
probe oracles, not DSP PC/link implementations.

## Concrete requirement for a complete stock placeholder (G3) / wrapper (G1)

The smallest complete callable stock placeholder is the six-byte program:

```
0b02 00f8      ; family-3 00f8 return stub (standalone, empty pool)
0001           ; compact NOP successor
```

What it needs to become callable:

1. **A caller that reaches it with a saved continuation.** The candidate in
   JDMLT_B is `0080`, if it owns the halfword-scaled operand
   `(target_byte >> 1)` (section 1). A G1/wrapper launch must either use that same
   halfword-scaled operand form to reference the stub's absolute byte address,
   or populate the implicit architectural saved-continuation state directly.
2. **The implicit return state `00f8` consumes.** This is the blocker. Until a
   numbered BMC register / condition bitfield / return stack is identified, an
   emulator cannot know where `00f8` reads its continuation. A stock placeholder
   that is *reached but cannot return* is not yet a complete callable program;
   it is an unreturnable stub.
3. **Transfer/issue delay.** Whether the placing `0001` after `00f8` is a delay
   slot, a filler, or later execution must be resolved before the emulator can
   guarantee control returns to the caller's next instruction.

Consequently the G3 emulator blocker is precisely stated: **decoding the stub is checked; reaching it through `0080` rests on the
pool-ownership reading; the return destination register/stack/delay is
missing.**

## Reproduce

```sh
cd research/RolandRevEng
PY=./.venv/bin/python
BMC_CORPUS_DIR="$PWD/local" $PY tools/call_return_study.py --out local/call-return-study.json
BMC_CORPUS_DIR="$PWD/local" $PY -m unittest discover -s tests -p 'test_call_return_study.py' -v
```

The report is deterministic (two `study()` calls serialize identically), checks
the native image digest and reads and checks the CORE1 payload digest, and reuses `condition_return_study.return_inventory`,
`header_study.families/reference`, `emulator_target_study.segment_stream/
verify_list` and `bmc_dsp.packets` — no second decoding convention is added.
The `trace_setexemode` section reads the caller tuples from `local/b0c1a.bin`; the
register packing in it is labeled `cited_not_rederived`. It adds no
mode-to-stop/run claim.
