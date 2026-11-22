# Render program indexed-transfer census: which memory spaces stock programs address

2026-11-13, run 21. Lane A5 scoping step named by run 19: a census of which
memory spaces render programs address through the admitted indexed-transfer
control form, over all six prepared corpus images. Inventory only: no
instruction semantics, no opcode admission, no hardware claim.

## What was examined

> **Correction 2026-11-20 (review of the first 2026-11-13 series).** The counts
> below are counts of **fe0-form controls**, not of memory accesses: a control
> whose low bits select a pool word that is really the high half of a 24-bit
> literal (`xfe4`/`xfe6` forms) is counted here as a transfer. Which reading
> applies to an `xfe4`/`xfe6` control is ambiguous (transfer vs literal
> reference); `gassdly-62-trap-study.md` reads the same `6fe4` as a literal
> reference. The withdrawn claims are marked below.

Every framed render program segment in six hash-pinned images:

| Image | SHA-256 (first 16) | framed segments | framed packets |
|---|---|---:|---:|
| `zen_arm64` (desktop) | `b8ba7f41e26bef91` | 177 | 12,365 |
| `b0c1a.bin` | `6d95449ae2a2df48` | 377 | 36,793 |
| `b1c1a.bin` | `c8d150b9cfe13d8e` | 1,632 | 132,135 (12,176 under `analyze.core_lists`, see below) |
| JUPITER-X `MI077` | `9368ef3243567cbd` | 979 | 86,857 |
| MC-101 `RPG69` | `6de1e182e531d672` | 1,561 | 125,927 |
| SH-4d `DD013` | `57466624effa7b78` | 909 | 79,912 |

The control form is the fragment emulator's admitted indexed transfer
(`tools/bmc_emulator.py` line 110, `tools/alu_study.py` line 35): a control
word with bits 4..11 equal `0xfe0` and bit 0 clear. Its low nibble halves to a
shared-pool halfword index; its top nibble is the port. The direction
convention is the emulator's: ports 0..7 load, 8..15 store. The 16-bit pool
word's top nibble is reported as the address tag.

## Method

`tools/render_transfer_census.py` frames every segment
(`program_slot_census.frame_lists` for the CORE1 payloads and the QSPI
cross-model images, `local/zenology_inventory.json` lists for the desktop
image — the framings runs 4/11/19 already accepted), decodes each segment's
stored bytes with the admitted packet subset, and classifies every control
word. Unknown shapes are counted, never guessed: segments whose stored bytes
do not packet-decode are counted `unframeable_segments`; a transfer whose pool
index exceeds the packet's pool is counted `pool_index_overflow`; the odd
bit-0 form is counted `odd_form_controls`. Every access to a rare tag
(`1`, `3`, `f`) is recorded verbatim with its packet words, so rare-syntax
questions stay inspectable without a rerun.

## Exact evidence (this run's command, trimmed output)

Run from a checkout **outside** the repository's `local/` (a separate clone or
a `git archive` export), with `BMC_CORPUS_DIR` pointing at the corpus. Never run
from a worktree inside `local/` and never symlink `local/` into a checkout: a
branch that tracks `local` as a path can destroy the corpus on merge (the
first version of this note ran from a worktree under `<repo>/local/`).

```sh
S=$(mktemp -d); git -C <repo> archive <ref> | tar -x -C "$S"
cd "$S" && PYTHONPATH=tools BMC_CORPUS_DIR="<repo>/local" \
  <repo>/.venv/bin/python \
  tools/render_transfer_census.py > "$S/render-transfer-census.json"
# exit=0
```

```json
"transfer_controls": 529931, "framed_segments": 5635,
"framed_packets": 473989, "unframeable_segments": 136,
"odd_form_controls": 88, "pool_index_overflow": 0,
"observed_tags": ["0","1","2","3","4","6","8","a","c","e","f"],
"absent_tags": ["5","7","9","b","d"],
"native_provenanced_tags": ["0","2","4","c"]
```

fe0-form controls by tag (all six images; "accesses" below means fe0-form
controls, see the correction above):

| tag | accesses | loads | stores | distinct low-12 addresses | programs | native provenance |
|---|---:|---:|---:|---:|---:|---|
| 0 | 381,028 | 205,159 | 175,869 | 1,843 (RPG69) | 45 (RPG69) | yes (transfer-spaces-study.md) |
| 2 | 40,997 | 23,141 | 17,856 | 1,302 (RPG69) | 46 (RPG69) | yes (transfer-spaces-study.md) |
| 4 | 33,066 | 25,015 | 8,051 | 656 (RPG69) | 40 (RPG69) | yes (transfer-spaces-study.md) |
| c | 55,850 | 55,850 | 0 | 869 (RPG69) | 43 (RPG69) | yes (transfer-spaces-study.md) |
| a | 8,107 | 3,160 | 4,947 | 811 (RPG69) | 36 (RPG69) | no |
| e | 8,474 | 8,474 | 0 | 40 (DD013) | 37 (MI077) | no |
| 8 | 1,299 | 982 | 317 | 346 (RPG69) | 8 (RPG69) | no |
| 6 | 725 | 370 | 355 | 176 (b0c1a) | 4 (b0c1a) | no |
| 1 | 134 | 134 | 0 | 1 (`0x999` low 12 of `1999`) | — | no (all literal halves, see below) |
| 3 | 134 | 134 | 0 | 1 (`0x69f` low 12 of `369f`) | — | no (all literal halves, see below) |
| f | 117 | 24 | 93 | 2 (`f000`, `f801`) | — | no |

Tags 5, 7, 9, b, d never occur. Ports 0..15 all occur corpus-wide
(port 11 only in corpus images, never in an admitted fragment profile).

## What is established (from the tool run above)

* Every indexed transfer in every framed stock render program resolves to a
  pool word inside its own packet: `pool_index_overflow` is 0 across all
  529,931 transfers (tool run above). This extends `analyze.py`'s per-image
  operand-boundary assertions to the whole census.
* The address space is sparse: of 16 possible top-nibble tags, 11 occur; 4 of
  the 11 carry 510,941 of 529,931 fe0-form controls (96.4%) (0/2/4/c), and
  those four are exactly the tags the transfer-spaces study proved natively.
  The other 18,990 (3.6%) use tags without native provenance. Because
  `xfe4`/`xfe6` controls that are really literal references are included,
  these percentages count fe0-form controls, not memory accesses.
* **Withdrawn (2026-11-20): tags 1 and 3 are not memory spaces.** The tool's
  own `rare_contexts` show that all 268 tag-1/tag-3 controls are `xfe4`
  controls whose pool word is the high half of a 24-bit literal: `369f be00`
  is `0x369fbe` (1.414, GASSDLY field 0x23c in `gassdly-62-trap-study.md`)
  and `1999 9900` is `0x199999`. They occur in the `6209` packet (offsets
  `0x22e`/`0x29c`) and the `2e08` packets (offsets `0x1a`/`0x5e`), in
  dsp4/dsp5 programs (dsp0 for the desktop image).
* **Withdrawn (2026-11-20): tag f is not the home of the `6fe4` trap.** The
  trap packet's pool word is `369f` (tag 3) in every image. The 117 tag-f
  controls (addresses `f000`/`f801`, 93 stores) come from other headers
  (`c28f`, `6908`, `c58c`, `5f07`, …).
* The odd bit-0 form (`0xfe1`-class) occurs 88 times corpus-wide and was never
  admitted; the census counts it instead of guessing.
* All six image hashes re-pinned before use; the tool fails closed on any hash
  or inventory-pin change (one-bit flip → `SystemExit: Unexpected b0c1a
  SHA-256 40fdbbf2…`).

## What is not established

* No instruction semantics: a tag census does not say what loads/stores mean
  on silicon, nor that the port direction convention holds on the chip.
* No wave-memory answer yet: this run bounds *which* spaces exist and their
  use counts; identifying which instructions read DRAM-IO/wave apertures
  (the `0x411/0x412/0x414/0x415` ports of the program-read study) and whether
  any tag here is the wave path remains open — none of the six images' render
  programs reference an address whose tag could be wave memory under the
  current (unproved) assumptions.
* Native provenance for tags 6/8/a/e/f: `transfer-spaces-study.md` proved
  only tags 0/2/4/c in the desktop model. (Tags 1/3 are literal halves, not
  targets for a memory-space provenance check.)
* Whether a given `xfe4`/`xfe6` control is a transfer or a literal reference.
* 136 unframeable segments (128 desktop, 6 MC-101, 1 b1c1a data segment, 1
  SH-4d) are counted, not decoded; their contents are not in the census.
* b1c1a framing uses run 19's count<=64 relaxation; b1c1a framed segment count
  differs from `analyze.core_lists` (1,632 vs 34) because the latter caps
  count at 16 and drops b1c1a's long dsp0..3 base-0 lists. This is the same
  accepted framing run 19 pinned, not a new one. Side by side, b1c1a packets:
  **132,135 under count<=64 framing (this census) vs 12,176 under
  `analyze.core_lists`**; `header-family-crosscheck-study.md` and the
  61,334-packet total elsewhere use 12,176.

Reproduce the pinned numbers:

```sh
BMC_CORPUS_DIR="$PWD/local" PYTHONPATH=tools:tests \
  <repo>/.venv/bin/python \
  -m unittest discover -s tests -p test_render_transfer_census.py -v
# Ran 18 tests in 25.6s — OK (8 corpus-pinned, 10 pure)
```