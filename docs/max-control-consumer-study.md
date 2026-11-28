# Standalone 9450: native consumer and output-store evidence

2026-11-11. This follow-up to the [paired negative-bias study](negative-short-add-study.md)
checks two contexts where `9450` already occupies a known miscellaneous-family
slot. VMCP and SUST each have a native floor/bias/clip/store tail corresponding
to the same four-packet neighborhood. All 5,058 native cutpoint/store checks pass;
eight Fantom neighborhoods match. No new DSP profile or general opcode is admitted.

## Source-bound facts

`tools/max_control_study.py` pins the desktop native image SHA-256
`b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30`.
Both programs contain these successive contexts:

```text
0a03 9450 0000                 # known family2 slot
0904 1c60 <three-byte bias + padding>
0a02 bed9
1408 04e4 bfe2 0027 <target> 0000 0000 0000
```

The last packet also contains a long operation whose effects remain outside this
study. Its `bfe2` transfer stores incoming functional port3 through pool word1.
That transfer is independently tied to the native output access by its actual
constructor record, pointer/index roots, ring mask and scaled double-store form.

| Class | First packet | Bias field / value | Native window, exclusive end | Output field / cell | Native object address field |
|---|---|---|---|---|---|
| VMCP | `8c` | `96 / 1` | `39db10..39db38` | `a6 / 3` | `1cc` |
| SUST | `b0` | `ba / 0` | `3b0440..3b0468` | `ca / 6` | `164` |

Each native window contains exactly: `FMAXNM(input,+0)`, a constructor-double
load, `FADD`, an upper minimum and lower compare/select, and the masked ring
store. The ordinary short reference in `1c60` identifies the three-byte bias;
`check_constructor_literal()` independently verifies the native field's recorded
relative address and value. Positive/negative clip bounds and zero definitions
are checked through all intervening native instructions before use.

These facts constrain the consumer of the earlier predicate result. They do not
identify that incoming value with DSP port1 or establish every side effect of
`9450`, `1c60` or `bed9`. In particular, this is not proof that arbitrary `9450`
words implement a universal maximum instruction. The mixed-header occurrences
in GASSPH/GASSDLY still need their separate producer and operation-family proof.

## What ran

The original contiguous 40-byte native tail runs against an owned constructor
buffer and 2,048-cell ring. Checked register-copy bridges pass those buffers and
the origin; original instructions perform all arithmetic, address masking and
stores. Original constant definitions precede the tail. The original callback's
pointer graph is checked statically, rather than executed by this fixture.

For each of 281 finite inputs, both contexts run at origins0,1,2047 with cuts
after the floor, after bias addition and after the store: **5,058 checks**.
Every call additionally checks the entire ring and unchanged constructor buffer.
Only the final cut may write, and only to the masked target cell. Inputs reuse
the negative-bias boundary set plus 256 deterministic random values, covering both
signed zeros, subnormals, extreme finite values and clip/quarter neighbors.

Python `max(-0.0,0.0)` retains negative zero; native `FMAXNM` with positive zero
selects positive zero. The finite reference handles that distinction explicitly.
VMCP's stock bias1 makes every correct final clipped result1. Checking all three
cutpoints prevents that constant result from hiding incorrect floor/bias values.
SUST's bias0 additionally exposes the positive-part/clipping curve.
The stock bias0/1 cases never activate the lower-clamp selection; its instruction
and operands are checked statically, while negative-bias scalar cases are separate.

These are native binary64/current-process results, not BMC numeric calibration.
The preceding predicate, whole callback, coissued long operation and complete
DSP packet execution are excluded. No device was accessed or flashed.

## Fantom comparison and reproduction

The pinned Fantom CORE1 payload SHA-256 is
`6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154`.
Across 377 framed render segments / 36,793 packets, the scan finds44 `9450`
control occurrences. Eight complete consumer neighborhoods match: four bias0
placements at descriptor `611303dc` and four bias1 placements at `6113d2b8`.
The remaining36 control packets receive no inherited interpretation. This is a
structural comparison; the eight relocated Fantom contexts were not run on BMC.

```sh
PYTHONPATH=local/fantom-python:tools python3.13 tools/max_control_study.py --core1 local/b0c1a.bin --execute-native > local/max-control/report.json
PYTHONPATH=local/fantom-python:tools:tests python3.13 -m unittest test_max_control_study test_negative_short_add_study test_limit_control_study -v
```

Use the existing Capstone interpreter; native execution requires macOS ARM64 and
private executable-memory permission. Corpus-free tests cover finite arithmetic,
signed zero, invalid values and strict neighborhood rejection. Corpus tests check
constructor/store bindings, changed identity/arithmetic, a clobbered zero and
matched versus unmatched Fantom contexts. Vendor data and detailed output remain
under ignored `local/`.

Qwen's bounded scalar/test review returned in6.7 seconds. It correctly noted that
the constant VMCP output is insufficient alone, but incorrectly treated Python's
`max` as positive-zero normalization. Python and original native execution
independently settle that difference. Its proposed negative-input case was already
covered. No worker code or unsupported opcode conclusion was accepted.
