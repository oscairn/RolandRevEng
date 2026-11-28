# V-STAGE hardware and firmware

2026-11-16. Static reading of Roland's official V-STAGE System Program 1.11, of Roland's
open-source license notice for the V-STAGE and of Roland's public pages. No unit was opened,
connected or updated, no part of the update was executed and nothing was decrypted. Claims are
marked **measured**, **static** (read from Roland's files), **inferred** or **guessed**, as in
the [JUNO-D note](juno-d-hardware-and-firmware.md). Nothing here is measured.

This note answers the platform questions: microcontroller or Linux processor, which CPU, how
many BMCs, and whether it could run Oscairn. The deeper CORE1 and DSP-program comparison with
the FANTOM-0 is in the [V-STAGE firmware study](vstage-firmware-hardware-study.md), which
inspected the same update; every hash below agrees with it.

## Short answer

| Question | Answer | Strength |
|---|---|---|
| Microcontroller or Linux processor | No Linux processor is evidenced. The update holds only BMC images; Roland's license notice lists CMSIS, two STM32L4 HAL versions, jansson and Roboto, and no Linux, GPL or other OS component | static, manufacturer document; high |
| Which CPU | Not established. The notice shows STM32L4 firmware exists in the product (an STM32L4-family microcontroller, part and count unknown). Whether the user interface runs there or on bmc0's CORE0 is not known | static for STM32L4 family; rest open |
| How many BMCs | **Five** update targets, `bmc0_`..`bmc4_`, in three distinct image groups (0; 1 and 2; 3 and 4) | static; physical package count not seen |
| RAM | Not established | nothing public |
| Script hook like the FANTOM-0's `go.sh` | None: no `update_*` script, no `_DATA_*` tar, no shell script anywhere | static, high |
| Would it run Oscairn | No: no Linux application processor to host it. Only the BMC track applies | follows from the above; high |

## Source and identity

- [Update page](https://www.roland.com/global/support/by_product/v-stage_88/updates_drivers/d33f4b4f-4ca5-4a6a-9703-8fb3ef3a3354/),
  "V-STAGE System Program (Ver.1.11)", for the V-STAGE 76 and 88, update history dated
  MAY 2026 (1.10 was AUG 2025).
- [vstage_sys_v111.zip](https://static.roland.com/assets/media/zip/vstage_sys_v111.zip):
  13,066,431 bytes, SHA-256 `8e883fa00fd083926716d2fd0f0cac6744eebda7f50fb905dc04ca4844ae6572`.
- Its only file, `VSTAGE_UPA.BIN`: a 52,008,960-byte GNU tar, SHA-256
  `145262c536dec1928c4652bec6c5c84318374445219832c34e864760377644a8`.
- [License notice page](https://www.roland.com/global/support/by_product/v-stage_88/updates_drivers/f0370ca7-b0f2-4576-a481-3e754c344dc1/),
  "V-STAGE License Documentation of Open Source Software":
  [vstage_lic01.zip](https://static.roland.com/assets/media/zip/vstage_lic01.zip), 6,782 bytes,
  SHA-256 `7cb68286f6085863e07785a14f6f41592bb868007ddbaed7fac053e39125c378`, holding one
  19,667-byte text, `vstage_lic01.txt`.

## Members

Fifteen regular files under `./_tmp/`, mode 0777, uid/gid 0. Model code **MI087**. Every
member ends with a plain-text trailer `Roland MI087_<role>`, `VER.1.11BLD.0098`, then a
commit field (static).

| Target | C0A bytes | C1A bytes | C1C bytes | C1C first entry, entry count | C1A/C1C commit |
|---|---:|---:|---:|---|---|
| bmc0 | 5,218,400 | 3,108,960 | 8,388,704 | `tone_pcmEx_mi087`, 18 | `d64720810` |
| bmc1, bmc2 | 1,161,232 | 2,431,040 | 8,388,448 | `waveQSPIInfo.bin`, 39 | `b451c2c47` |
| bmc3, bmc4 | 848,976 | 1,660,704 | 3,145,824 | `pianowpf.bin`, 30 | `d2cb63f4c` |

| Member | SHA-256 |
|---|---|
| bmc0 C0A / C1A / C1C | `a358b2df…443172` / `4254b5d8…bdd6a1` / `0a85d23d…964f36` |
| bmc1 and bmc2 C0A / C1A / C1C | `23587a12…396e6b` / `d0c0c54e…e55b0c` / `1c76c065…87ae41` |
| bmc3 and bmc4 C0A / C1A / C1C | `9a1ec6fe…c5ca93` / `dd70f2fe…0f6eba` / `bdf8b7f7…16b3f8` |

Within each pair all three members are byte-identical. All five C0A trailers carry the same
commit, `09095bec8`. There is no C0C role and no SUB (microcontroller) image (static).

The C1C file tables hint at the division of work (inferred from file names only): bmc0's
holds tone and factory tables for every engine (`tone_dcw_*`, `tone_pbme_mi087`,
`tone_vtw_mi087`, `fctry_synthA_mi0…`, `scene_mi087.bin`, `vocoder_mi087.bi`); bmc1/2's
holds wave and electric-piano data (`spf_`/`wpf_` sets, `*_pbme_*`, `inst_pbme_mi087`);
bmc3/4's holds acoustic-piano data only (`pianowpf`, `pianotone`, `velocurve`, `cwtune`).
Roland's [engineering article](https://articles.roland.com/roland-engineering-v-stage/) says
the instrument has four dedicated sound engines and that "the number of CPU/DSP systems has
increased" (manufacturer statement, no chip named).

## Entropy, magics and the encryption check

Every member was scanned for the same Linux, filesystem, compression, OpenPGP and script
magics as in the [JUNO-D note](juno-d-hardware-and-firmware.md#entropy-magics-and-the-encryption-check).

| Member group | Whole-file entropy | 64 KiB windows | Magic hits |
|---|---:|---|---|
| bmc0 C0A | 7.895 | 5.30 to 8.00 | one 3-byte OpenPGP pattern at `0x8b200`; 0.31 such hits are expected by chance in this much random data |
| bmc1/2 C0A | 7.953 | 7.47 to 8.00 | none |
| bmc3/4 C0A | 7.916 | 7.36 to 8.00 | none |
| C1A (all) | 6.22 to 6.66 | 1.85 to 7.17 | none |
| C1C (all) | 1.45 to 2.59 | 0.0 to 6.26 | none |

No ELF, device tree, kernel image, `Linux version` banner, filesystem, compressed stream,
cpio, `BusyBox` or shell script appears in any member (static).

C1A and C1C are plain. The existing CORE1 mapper reads all three C1A groups
([firmware study](vstage-firmware-hardware-study.md)).

The C0A images are encrypted, shown the same way as for the JUNO-D (static):

- `App1_Main` header with crypto control `b6020001` (enabled, mode 2, key index `b6`), as on
  the FANTOM-0 and JUNO-D.
- The first 32 payload bytes at `0x60` (`77d5dfd2 9e24d26b …`) are identical in all five, and
  identical to the FANTOM-0's two CORE0 images, which the repository has
  [decrypted with matching CRCs](fantom-core0-key-recovery.md).
- zlib, raw deflate, gzip, xz/LZMA and bzip2 fail at offsets `0`, `0x60`, `0x80`, `0x100`.
- The low-entropy windows are repeated 8-byte blocks on the payload's 8-byte grid (bmc0 window
  `0x330000`: 8,191 blocks, 1,821 distinct, one value 5,570 times), the mark of an 8-byte block
  cipher in ECB mode over repetitive plaintext.

## Comparison with the FANTOM-0 and the JUNO-D

| | FANTOM-0 1.08 | JUNO-D 1.20 | V-STAGE 1.11 |
|---|---|---|---|
| Model code | MI078 | MI089 | MI087 |
| ZIP members | `FNTM0_UPA.BIN`, `update_fntm0`, `_DATA_FNTM0` | one UPA tar | one UPA tar |
| BMC image sets | 2 (`bmc0_`, `bmc1_`), distinct | 1, unprefixed | 5 (`bmc0_`..`bmc4_`), 3 distinct |
| Roles per set | C0A, C1A, C1C | C0A, C0C, C1A, C1C | C0A, C1A, C1C |
| CORE0 crypto control | `b6020001` | `b6020001` | `b6020001` |
| Shared first CORE0 ciphertext block | yes | yes | yes |
| Microcontroller image in update | none | `MI089_SUB`, Cortex-M, flash `0x08000000` | none |
| GPG-wrapped script | `update_fntm0` | none | none |
| Linux payload, `go.sh` | `_DATA_FNTM0`, 346 files, `_DATA/go.sh` | none | none |
| Open-source offer | GPL source code download | none listed | license text only: CMSIS, STM32L4 HAL, jansson, Roboto |
| Application processor | i.MX8M Mini, four Cortex-A53, Linux ([measured](fantom-kernel-and-timing-measurements.md)) | not established | not established; no Linux |

## The CPU question in detail

What is known:

- Roland's license notice lists exactly five components: CMSIS 5.3.0 (Arm), jansson 2.7 (a C
  JSON library), STM32L4 HAL 1.11.1 and 1.7.0 (STMicroelectronics) and the Roboto font 3.004
  (static, manufacturer document). A Linux system ships GPL and LGPL components and Roland
  publishes their source for the FANTOM-0; none is listed here.
- STM32L4 HAL means at least one STM32L4-family microcontroller runs Roland firmware (strong
  inference). Two HAL versions suggest two separately built images, so possibly two such
  parts (guessed). Neither image is in the system update, so it is either not field-updated
  or updated another way (static absence, cause unknown).
- jansson and Roboto belong to the application side: settings files and the 4.3-inch
  graphic LCD's text. Where they run is not established. The update carries no separate
  application image; bmc0's CORE0 image is four to six times the size of the others, as the
  JUNO-D's single CORE0 image is three times the FANTOM-0's, where Linux runs the interface.
  That makes bmc0's CORE0 a candidate for the user interface (inferred, not shown). The
  STM32L4 is the other candidate.

What is not known: the CPU part, clock, RAM and flash, and which chip drives the display.
Roland's engineering article includes an internal photo; the copy the earlier study retrieved
had unreadable markings. No teardown, repair video, service note or forum post naming the
chips was found in this pass.

## Hardware from public sources

| Item | Finding | Source and strength |
|---|---|---|
| Sound engines | four: acoustic piano (V-Piano technology), electric piano (SuperNATURAL), organ (Virtual Tone Wheel), ZEN-Core synth | [specifications page](https://www.roland.com/global/products/v-stage_88/specifications/), manufacturer |
| Display | 4.3-inch graphic LCD | [specifications](https://www.roland.com/global/products/v-stage_88/specifications/), manufacturer |
| USB | Type-C computer port, class compliant audio and MIDI; Type-A memory port; two Type-A external device ports for Roland A-49 / A-PRO controllers | same, manufacturer |
| Power | 30 W | same, manufacturer |
| Wireless | none listed in the specifications or the reference manual's contents, so no FCC filing with internal photos is expected. The FCC mirrors fccid.io and fcc.report refused automated access, so the FCC database itself was not checked | manufacturer (absence) |
| CPU, RAM, flash | not found | no board photo with readable markings, teardown or service notes found |
| BMC package count | not found publicly | the five targets are firmware evidence only |

## Not established, and the cheapest way to settle each

| Open question | Cheapest evidence |
|---|---|
| Physical BMC count, STM32L4 part(s), any other processor, RAM | a main-board photo with readable markings, or a clearer copy of the engineering article's photo |
| Whether the interface runs on bmc0's CORE0 | decrypt `bmc0_MI087_C0A` locally with `tools/fantom_c0a_decrypt.py` and the B6 material from [CORE0 key recovery](fantom-core0-key-recovery.md); look for jansson, display and USB-host code. The shared first ciphertext block points to the same key. Not done in this pass; no key material is in this repository. |
| Where the STM32L4 firmware lives | the decrypted CORE0 images (an embedded image or a loader for one), or the board photo |

## Conclusion for Oscairn

The V-STAGE cannot host Oscairn. Oscairn needs a Linux application processor; the update has
no Linux side and the license notice lists no OS (static, high confidence). It is the most
BMC-rich product inspected so far, with five targets and a piano engine split over two
identical ones, so it is a strong subject for the BMC track and for comparing engine code
against the FANTOM-0's. Running own code there would follow the FANTOM-0's CORE1 route, and
the V-STAGE offers no Linux shell from which to start it.

## Reproduce

With the official ZIP and the license ZIP downloaded to ignored local storage:

```sh
python3 -I tools/roland_update_inventory.py local/v-stage/vstage_sys_v111.zip --windows --out local/v-stage/inventory.json
python3 -m unittest discover -s tests -p 'test_roland_update_inventory.py' -v
```

The same tool reads the FANTOM-0, JUNO-X and JUNO-D updates for the comparison table.
