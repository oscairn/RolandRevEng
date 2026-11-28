# JUNO-D hardware and firmware

2026-11-16. Static reading of Roland's official JUNO-D6/D7/D8 System Program 1.20 and of
Roland's public pages. No unit was opened, connected or updated, no part of the update was
executed and nothing was decrypted. Claims are marked **measured** (seen on a unit),
**static** (read from Roland's files), **inferred** or **guessed**. Nothing here is measured:
this pass had no JUNO-D.

Short answer: the update carries **one** BMC image set and **one** small Cortex-M
microcontroller image, and nothing that belongs to Linux. The JUNO-D is not a Linux
instrument like the FANTOM-0, so it cannot host Oscairn; only the BMC track applies.

## Source and identity

- [Update page](https://www.roland.com/global/support/by_product/juno-d6/updates_drivers/39aa0f88-d71a-48d1-80ba-7b0137a84ad1/),
  "JUNO-D6/D7/D8 System Program (Ver.1.20)", update history dated SEP 2025. The D7 and D8
  support pages link the same entry.
- [junod_sys_v120.zip](https://static.roland.com/assets/media/zip/junod_sys_v120.zip):
  6,142,152 bytes, SHA-256 `a1a1b71a88d21cfa0c5699386c0205735631824d487dc88a433a41b82e177a54`.
- Its only file, `junod_sys_v120/JUNOD_UPA_up.bin`: a 25,528,320-byte GNU tar, SHA-256
  `1170b590cd2ccdafe3fa657fee207ad08d4f943e621e6f18e71a6ad4e0bdddc5`.

The ZIP has no other member: no `update_*` script and no `_DATA_*` tar (static).

## Members

All five are regular files under `./_tmp/`, mode 0777, uid/gid 1000 (static).

| Member | Bytes | SHA-256 | First bytes / format | Trailer |
|---|---:|---|---|---|
| `MI089_SUB_up.bin` | 20,512 | `9529ea33…80138e` | `00004ff0`, then a Cortex-M vector table | `Roland MI089_SUB`, `VER.1.02-BLD.018` |
| `MI089_C1A_up.bin` | 4,194,144 | `7301d2ce…7af29e` | QSPI wrapper, 2 entries, first `idm1.bin` | `VER.1.20BLD.0045` |
| `MI089_C1C_up.bin` | 4,194,144 | `1c25b525…5d1119` | QSPI wrapper, 34 entries, first `kit_pcmx_cmn.bin` | `VER.1.20BLD.0093` |
| `MI089_C0A_up.bin` | 4,524,176 | `3654b3fa…dd976b` | `App1_Main` header, crypto control `b6020001` | `VER.1.20BLD.0093` |
| `MI089_C0C_up.bin` | 12,582,880 | `0a27ccff…5ea3d4` | QSPI wrapper, 344 entries, first `tone_pcmx_cmn.bi` | `VER.1.20BLD.0093` |

The member names carry Roland's model code **MI089**. The last 48 bytes of every member are a
plain-text trailer: `Roland <name>`, version and build, then a commit or date field (static).

## Entropy, magics and the encryption check

Following the rule that an image counts as unencrypted until a format check proves otherwise,
every member was scanned for ELF, device tree, uImage, ARM64 Image, `Linux version`, gzip, xz,
zstd, LZ4, LZO, bzip2, SquashFS, CramFS, UBI/UBIFS, cpio, ustar, ZIP, Android sparse, OpenPGP,
`BusyBox`, `go.sh` and `#!/bin/sh` at every offset (static).

| Member | Whole-file entropy (bits/byte) | 64 KiB windows | Magic hits |
|---|---:|---|---|
| SUB | 6.686 | one window, 6.69 | none |
| C1A | 6.496 | 0.0 to 7.08 | none |
| C1C | 3.929 | 0.0 to 6.29 | none |
| C0A | 7.873 | 5.02 to 8.00, 40 of 70 windows at 7.9 or more | none |
| C0C | 2.676 | 0.0 to 6.86 | none |

C1A, C1C, C0C and SUB are plain: low or mixed entropy, readable file tables and strings.

C0A is the one encrypted member, and that is shown rather than assumed (static):

- Its `App1_Main` header matches the FANTOM-0's CORE0 images field for field
  ([packet and loader map](BMC%20DSP%20packet%20and%20loader%20map.md)): payload at `0x60`, load destination `60000000`,
  crypto control `b6020001` (enabled, mode 2, key index `b6`). Words `0x40..0x5f` are
  `000c0060 004507f0 60000000 00000000 0606102a b6020001 00000000 ffffffff`.
- Its first 32 payload bytes (`77d5dfd2 9e24d26b …`) equal those of both FANTOM-0 CORE0
  images, of the JUNO-X's and of all five V-STAGE CORE0 images. The FANTOM-0 images are
  proven encrypted: [decrypted with the recovered B6 material](fantom-core0-key-recovery.md),
  plaintext CRC matching the header.
- zlib, raw deflate, gzip, xz/LZMA and bzip2 all fail at offsets `0`, `0x60`, `0x80` and
  `0x100`. No compression magic occurs anywhere in it.
- Its low-entropy windows are repeated **8-byte blocks aligned to the payload**. In window
  `0x2c0000..0x2f0000` (entropy about 5.0), 24,575 blocks have only 179 distinct values, one of
  them repeated 17,071 times. Compressed data does not do that; an 8-byte block cipher over
  repetitive plaintext does, in ECB mode. This matches `tools/fantom_c0a_decrypt.py`, which
  decrypts the FANTOM-0's images with 3DES in ECB mode.

## Comparison with the FANTOM-0 and the JUNO-X

FANTOM-0 figures are from its official 1.08 update (`fantom060708_sys_v108.zip`) and the
repository's earlier notes. JUNO-X figures are from `junox_sys_v112.zip`, see the
[AX-Edge and JUNO-X study](ax-edge-and-juno-x-firmware-study.md).

| | FANTOM-0 1.08 | JUNO-X 1.12 | JUNO-D 1.20 |
|---|---|---|---|
| ZIP members | `FNTM0_UPA.BIN`, `update_fntm0`, `_DATA_FNTM0` | one UPA tar | one UPA tar |
| BMC image sets | two: `bmc0_MI078_*`, `bmc1_MI078_*` | one, unprefixed `JUNOX_*` | one, unprefixed `MI089_*` |
| Roles per set | C0A, C1A, C1C | C0A, C0C, C1A, C1C | C0A, C0C, C1A, C1C |
| CORE0 crypto control | `b6020001` (both) | `b6020001` | `b6020001` |
| Microcontroller image | none | `JUNOX_SUB`, 21,200 bytes | `MI089_SUB`, 20,512 bytes |
| GPG-wrapped script | `update_fntm0` (OpenPGP symmetric session packet, `8c0d04…`) | none | none |
| Linux payload | `_DATA_FNTM0` tar, 346 files, with `_DATA/go.sh` | none | none |
| Application processor | i.MX8M Mini, four Cortex-A53, Linux ([measured](fantom-kernel-and-timing-measurements.md)) | not established | not established |

The FANTOM-0's `update_fntm0` is decrypted by the Linux recovery image and runs as a shell
script; it unpacks `_DATA_FNTM0` and installs `go.sh`
([updater decryption](fantom-linux-updater-decryption.md)). The JUNO-D update has no
counterpart to either: no script, no Linux files, nothing a modified package could hook
(static).

## How many BMCs

**One image set**, unprefixed, with one CORE0 and one CORE1 image (static). The FANTOM-0's
two chips appear in its update as two prefixed sets, and the V-STAGE's five targets as
`bmc0_`..`bmc4_`.

What this proves: the update programs one BMC target. What it does not prove: the number of
BMC packages on the board. A second identical chip loaded from the same images, or a chip
with no updatable firmware, would not show in the update. Treat "one BMC" as strong static
evidence, not a board count. No board photo was found to settle it.

## The microcontroller image

`MI089_SUB_up.bin` (static):

- A 4-byte prefix word `f04f0000`, then a Cortex-M vector table at offset 4: initial stack
  pointer `20001698`, reset handler `080000d5` (Thumb), NMI `08003589`, HardFault `08002d7f`.
- Code runs from `0x08000000` and its SRAM reaches at least `0x20001698` (about 5.6 KiB).
  `0x08000000` is the usual on-chip flash base of STM32 parts (inferred; the part is not named
  anywhere in the update).
- Version string `MI089_SUB` / `VER.1.02-BLD.018`.

The JUNO-X's SUB image has the same shape: stack `200018f8`, reset `080001a1`,
`VER.1.02-BLD.003`. Its job (panel scanning, keyboard, power) is not established.

## Hardware from public sources

| Item | Finding | Source and strength |
|---|---|---|
| Sound engine | ZEN-Core, 8 parts | [Roland specifications](https://www.roland.com/global/products/juno-d6/specifications/), manufacturer |
| Display | 480 x 272 color LCD | same, manufacturer |
| USB | Type-C, class compliant audio and MIDI; Type-A for USB memory | same, manufacturer |
| Power | 700 mA from the AC adaptor, 2,000 mA from USB bus power | same, manufacturer |
| Wireless | none listed, so no FCC filing with internal photos is expected | same, manufacturer (absence) |
| CPU or application processor | not found | no teardown, board photo or service notes found |
| RAM, flash | not found | as above |
| BMC package count | not found publicly | as above |
| Open-source notice | Roland lists no open-source download for the JUNO-D | [updates page](https://www.roland.com/global/support/by_product/juno-d6/updates_drivers/), manufacturer (absence) |

A JUNO-D that runs from 2 A of USB bus power, with no GPL source offer, fits a design without
a Linux SoC (inferred). The firmware gives the stronger reason.

## Not established, and the cheapest way to settle each

| Open question | Cheapest evidence |
|---|---|
| CPU running the user interface, RAM, flash | a main-board photo with readable markings |
| Number of BMC packages | the same photo |
| Microcontroller part | the same photo; the vector table only fixes the memory map |
| What CORE0 runs (likely the user interface, given no other application image) | decrypt `MI089_C0A` locally with `tools/fantom_c0a_decrypt.py` and the B6 material recovered in [CORE0 key recovery](fantom-core0-key-recovery.md); the header CRC confirms the result. The shared first ciphertext block points to the same key. Not done in this pass; no key material is in this repository. |

## Conclusion for Oscairn

The JUNO-D cannot host Oscairn: Oscairn needs a Linux application processor, and nothing in
the update belongs to one (static, high confidence). Work on the JUNO-D would be BMC work:
own code on the chip's cores, by the routes this repository studies for the FANTOM-0.

## Reproduce

With the official ZIP downloaded to ignored local storage:

```sh
python3 -I tools/roland_update_inventory.py local/juno-d/junod_sys_v120.zip --windows --out local/juno-d/inventory.json
python3 -m unittest discover -s tests -p 'test_roland_update_inventory.py' -v
```

The tool reads the ZIP in memory and writes only the JSON report. The test builds its own
synthetic archives and needs no Roland file.
