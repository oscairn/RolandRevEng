# Instruction classes in the FANTOM-0 DSP programs

Generated 2026-11-21 by `tools/fantom_instruction_classes.py`; the same numbers are in
[data/fantom-instruction-classes.json](data/fantom-instruction-classes.json). Class numbers and
counts only: no program words. Roland firmware is not included in this repository.

## Corpus, method and comparison

- **Corpus.** Every nonempty program segment in the program lists of the two CORE1 images of the
  FANTOM-0 v1.08 update: `b0c1a.bin` (36,793 packets in 377 segments, SHA-256 `6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154`), `b1c1a.bin` (12,176 packets in 34 segments, SHA-256 `c8d150b9cfe13d8e091ed5f3d79786d084bdb7a6ae6d360582f32d5d223268bd`).
  48,969 packets in all. The segments are the boot programs and the tone and effect
  programs alike; the script does not separate them. Each image is the `bmc*_MI078_C1A_up.bin`
  member of the update with its first 32 container bytes removed (README, "Optional local corpus").
- **Method.** A packet starts with a 16-bit header: class in bits 15..5, length in words in bits
  4..0. The one-word forms `0001` and `001f` are counted as class 0. `bmc_dsp.packets()` tiles
  every segment; a segment that does not tile is left out (none here).
- **Our decode status** (`tools/bmc_isa.py`, [bmc-isa-decoder](bmc-isa-decoder.md)).
  *EXACT*: packets of the class ran against Roland's native code (the plug-in's software port of
  the chip, not silicon) and the decoder reproduces them bit for bit. *shape known*: the decoder
  has a unit template for the class, with no native run behind it. *unknown*: no template.
  The status is per class. "EXACT packets" counts the packets in which every word also decodes
  to a variant our native pairs reproduce, so it can be smaller than the class count.
- **External table.** `asm/isa.json` of <https://github.com/enorrmann/roland-plugout-reveng> at commit `83ead8f92d3f9cf5fedfbb57a543dadcc9cc11c2`,
  SHA-256 `bf0b84ca26f7e271eacb1c7a01b2989c321470be14de0583784c7b00482d9b7d`, 139 classes. That repository is the work of
  Emilio Norrmann on the SYSTEM-8 and SYSTEM-1, under the MIT License. Only the list of class
  numbers in its `classes` object is used here. "Missing" means only that the class number is
  not a key of that object.

## Totals

| | classes | packets |
|---|---:|---:|
| seen in the FANTOM-0 images | 237 | 48,969 |
| listed in the external table | 129 | 46,512 |
| **missing from the external table** | **108** | **2,457** (5.02%) |
| status EXACT | 32 | 28,925 |
| status shape known | 102 | 17,730 |
| status unknown | 103 | 2,314 |
| packets graded EXACT word by word | | 17,150 |

10 classes of the external table do not occur in these images.
With the ZENOLOGY plug-in's programs added (the whole corpus of the decoder note): 61,334 packets,
251 classes, 130 of them in the external table and 121 missing.

## Classes missing from the external table, by packet count

| class | packets | share | our status | EXACT packets |
|---|---:|---:|---|---:|
| `0d0` | 154 | 0.314% | unknown | 0 |
| `5b6` | 126 | 0.257% | unknown | 0 |
| `5d6` | 126 | 0.257% | unknown | 0 |
| `718` | 119 | 0.243% | unknown | 0 |
| `47c` | 110 | 0.225% | unknown | 0 |
| `5e8` | 92 | 0.188% | unknown | 0 |
| `230` | 90 | 0.184% | unknown | 0 |
| `440` | 82 | 0.167% | unknown | 0 |
| `628` | 82 | 0.167% | unknown | 0 |
| `614` | 68 | 0.139% | unknown | 0 |
| `5c6` | 67 | 0.137% | EXACT | 28 |
| `5ba` | 65 | 0.133% | unknown | 0 |
| `5e4` | 62 | 0.127% | unknown | 0 |
| `470` | 61 | 0.125% | unknown | 0 |
| `582` | 47 | 0.096% | unknown | 0 |
| `1c8` | 46 | 0.094% | unknown | 0 |
| `562` | 39 | 0.080% | unknown | 0 |
| `4d8` | 38 | 0.078% | unknown | 0 |
| `150` | 36 | 0.074% | unknown | 0 |
| `58a` | 34 | 0.069% | EXACT | 20 |
| `604` | 34 | 0.069% | unknown | 0 |
| `1e0` | 30 | 0.061% | unknown | 0 |
| `308` | 30 | 0.061% | unknown | 0 |
| `6e2` | 30 | 0.061% | unknown | 0 |
| `3b0` | 29 | 0.059% | unknown | 0 |
| `450` | 28 | 0.057% | unknown | 0 |
| `4a8` | 28 | 0.057% | unknown | 0 |
| `532` | 28 | 0.057% | unknown | 0 |
| `390` | 24 | 0.049% | unknown | 0 |
| `4a2` | 24 | 0.049% | unknown | 0 |
| `4dc` | 23 | 0.047% | unknown | 0 |
| `580` | 21 | 0.043% | unknown | 0 |
| `58e` | 21 | 0.043% | unknown | 0 |
| `446` | 20 | 0.041% | EXACT | 20 |
| `6f0` | 18 | 0.037% | unknown | 0 |
| `442` | 17 | 0.035% | EXACT | 5 |
| `41a` | 16 | 0.033% | unknown | 0 |
| `4a4` | 16 | 0.033% | unknown | 0 |
| `5b2` | 16 | 0.033% | unknown | 0 |
| `338` | 15 | 0.031% | unknown | 0 |
| `474` | 15 | 0.031% | unknown | 0 |
| `486` | 15 | 0.031% | unknown | 0 |
| `564` | 15 | 0.031% | unknown | 0 |
| `200` | 12 | 0.025% | unknown | 0 |
| `4a6` | 12 | 0.025% | unknown | 0 |
| `4b2` | 12 | 0.025% | unknown | 0 |
| `5ea` | 12 | 0.025% | unknown | 0 |
| `71c` | 12 | 0.025% | unknown | 0 |
| `58c` | 11 | 0.022% | unknown | 0 |
| `5bc` | 11 | 0.022% | unknown | 0 |
| `1a8` | 10 | 0.020% | unknown | 0 |
| `45c` | 10 | 0.020% | unknown | 0 |
| `57a` | 10 | 0.020% | unknown | 0 |
| `1c0` | 9 | 0.018% | unknown | 0 |
| `434` | 9 | 0.018% | unknown | 0 |
| `6dc` | 9 | 0.018% | unknown | 0 |
| `6e4` | 9 | 0.018% | unknown | 0 |
| `6ea` | 9 | 0.018% | unknown | 0 |
| `708` | 9 | 0.018% | unknown | 0 |
| `428` | 8 | 0.016% | unknown | 0 |
| `444` | 8 | 0.016% | unknown | 0 |
| `472` | 8 | 0.016% | unknown | 0 |
| `476` | 8 | 0.016% | unknown | 0 |
| `552` | 8 | 0.016% | unknown | 0 |
| `5b4` | 8 | 0.016% | unknown | 0 |
| `5be` | 8 | 0.016% | unknown | 0 |
| `6a2` | 8 | 0.016% | unknown | 0 |
| `594` | 7 | 0.014% | unknown | 0 |
| `5ac` | 7 | 0.014% | unknown | 0 |
| `298` | 6 | 0.012% | unknown | 0 |
| `452` | 6 | 0.012% | unknown | 0 |
| `528` | 6 | 0.012% | unknown | 0 |
| `6d4` | 6 | 0.012% | unknown | 0 |
| `71a` | 6 | 0.012% | unknown | 0 |
| `210` | 5 | 0.010% | EXACT | 5 |
| `360` | 5 | 0.010% | unknown | 0 |
| `542` | 5 | 0.010% | unknown | 0 |
| `5d8` | 5 | 0.010% | unknown | 0 |
| `60e` | 5 | 0.010% | unknown | 0 |
| `6a4` | 5 | 0.010% | unknown | 0 |
| `6c0` | 5 | 0.010% | unknown | 0 |
| `6e0` | 5 | 0.010% | unknown | 0 |
| `6ec` | 5 | 0.010% | unknown | 0 |
| `218` | 4 | 0.008% | unknown | 0 |
| `402` | 4 | 0.008% | unknown | 0 |
| `43a` | 4 | 0.008% | unknown | 0 |
| `454` | 4 | 0.008% | unknown | 0 |
| `492` | 4 | 0.008% | unknown | 0 |
| `4ac` | 4 | 0.008% | unknown | 0 |
| `4c6` | 4 | 0.008% | unknown | 0 |
| `50c` | 4 | 0.008% | unknown | 0 |
| `52c` | 4 | 0.008% | unknown | 0 |
| `534` | 4 | 0.008% | unknown | 0 |
| `54c` | 4 | 0.008% | unknown | 0 |
| `554` | 4 | 0.008% | unknown | 0 |
| `560` | 4 | 0.008% | unknown | 0 |
| `57c` | 4 | 0.008% | unknown | 0 |
| `61c` | 4 | 0.008% | unknown | 0 |
| `6cc` | 4 | 0.008% | unknown | 0 |
| `49c` | 3 | 0.006% | unknown | 0 |
| `6ca` | 3 | 0.006% | unknown | 0 |
| `370` | 2 | 0.004% | unknown | 0 |
| `5da` | 2 | 0.004% | unknown | 0 |
| `602` | 2 | 0.004% | unknown | 0 |
| `634` | 2 | 0.004% | unknown | 0 |
| `44c` | 1 | 0.002% | unknown | 0 |
| `468` | 1 | 0.002% | unknown | 0 |
| `61a` | 1 | 0.002% | unknown | 0 |

## All classes seen, by packet count

| class | packets | share | our status | EXACT packets | in the external table |
|---|---:|---:|---|---:|---|
| `000` | 4,601 | 9.396% | shape known | 0 | yes |
| `060` | 3,672 | 7.499% | EXACT | 2,265 | yes |
| `048` | 2,447 | 4.997% | EXACT | 1,266 | yes |
| `0f0` | 2,366 | 4.832% | EXACT | 2,022 | yes |
| `158` | 1,973 | 4.029% | EXACT | 1,075 | yes |
| `040` | 1,868 | 3.815% | EXACT | 877 | yes |
| `0c0` | 1,763 | 3.600% | EXACT | 809 | yes |
| `050` | 1,705 | 3.482% | EXACT | 328 | yes |
| `0a0` | 1,697 | 3.465% | EXACT | 817 | yes |
| `058` | 1,489 | 3.041% | shape known | 0 | yes |
| `0a8` | 1,395 | 2.849% | EXACT | 1,072 | yes |
| `0d8` | 1,171 | 2.391% | EXACT | 308 | yes |
| `1a0` | 1,102 | 2.250% | EXACT | 771 | yes |
| `2c0` | 1,092 | 2.230% | shape known | 0 | yes |
| `2f8` | 1,080 | 2.205% | EXACT | 825 | yes |
| `170` | 1,010 | 2.063% | EXACT | 695 | yes |
| `238` | 826 | 1.687% | EXACT | 800 | yes |
| `128` | 799 | 1.632% | shape known | 0 | yes |
| `1f0` | 704 | 1.438% | EXACT | 448 | yes |
| `3c0` | 666 | 1.360% | EXACT | 513 | yes |
| `1e8` | 650 | 1.327% | shape known | 0 | yes |
| `088` | 609 | 1.244% | shape known | 0 | yes |
| `080` | 586 | 1.197% | EXACT | 566 | yes |
| `0e8` | 563 | 1.150% | shape known | 0 | yes |
| `0b8` | 528 | 1.078% | shape known | 0 | yes |
| `270` | 507 | 1.035% | shape known | 0 | yes |
| `0e0` | 482 | 0.984% | shape known | 0 | yes |
| `5c0` | 444 | 0.907% | EXACT | 347 | yes |
| `188` | 442 | 0.903% | shape known | 0 | yes |
| `0b0` | 399 | 0.815% | shape known | 0 | yes |
| `110` | 393 | 0.803% | EXACT | 353 | yes |
| `160` | 360 | 0.735% | EXACT | 56 | yes |
| `5c2` | 349 | 0.713% | EXACT | 328 | yes |
| `1d0` | 321 | 0.656% | EXACT | 37 | yes |
| `478` | 320 | 0.653% | EXACT | 286 | yes |
| `168` | 300 | 0.613% | shape known | 0 | yes |
| `198` | 289 | 0.590% | shape known | 0 | yes |
| `118` | 285 | 0.582% | shape known | 0 | yes |
| `348` | 246 | 0.502% | shape known | 0 | yes |
| `2e0` | 234 | 0.478% | EXACT | 22 | yes |
| `558` | 233 | 0.476% | shape known | 0 | yes |
| `328` | 228 | 0.466% | shape known | 0 | yes |
| `4e0` | 227 | 0.464% | shape known | 0 | yes |
| `388` | 188 | 0.384% | shape known | 0 | yes |
| `47a` | 165 | 0.337% | EXACT | 150 | yes |
| `530` | 157 | 0.321% | shape known | 0 | yes |
| `5a0` | 156 | 0.319% | shape known | 0 | yes |
| `140` | 155 | 0.317% | shape known | 0 | yes |
| `0d0` | 154 | 0.314% | unknown | 0 | no |
| `258` | 143 | 0.292% | shape known | 0 | yes |
| `2a0` | 133 | 0.272% | EXACT | 22 | yes |
| `090` | 129 | 0.263% | shape known | 0 | yes |
| `5b6` | 126 | 0.257% | unknown | 0 | no |
| `5d6` | 126 | 0.257% | unknown | 0 | no |
| `3b8` | 121 | 0.247% | shape known | 0 | yes |
| `398` | 120 | 0.245% | shape known | 0 | yes |
| `718` | 119 | 0.243% | unknown | 0 | no |
| `4c0` | 117 | 0.239% | shape known | 0 | yes |
| `598` | 116 | 0.237% | shape known | 0 | yes |
| `190` | 112 | 0.229% | shape known | 0 | yes |
| `47c` | 110 | 0.225% | unknown | 0 | no |
| `2f0` | 107 | 0.219% | shape known | 0 | yes |
| `0c8` | 105 | 0.214% | shape known | 0 | yes |
| `5b8` | 105 | 0.214% | shape known | 0 | yes |
| `5e8` | 92 | 0.188% | unknown | 0 | no |
| `340` | 91 | 0.186% | shape known | 0 | yes |
| `230` | 90 | 0.184% | unknown | 0 | no |
| `588` | 85 | 0.174% | shape known | 0 | yes |
| `440` | 82 | 0.167% | unknown | 0 | no |
| `628` | 82 | 0.167% | unknown | 0 | no |
| `4c2` | 81 | 0.165% | shape known | 0 | yes |
| `59e` | 70 | 0.143% | shape known | 0 | yes |
| `614` | 68 | 0.139% | unknown | 0 | no |
| `5c6` | 67 | 0.137% | EXACT | 28 | no |
| `5ba` | 65 | 0.133% | unknown | 0 | no |
| `5e4` | 62 | 0.127% | unknown | 0 | no |
| `470` | 61 | 0.125% | unknown | 0 | no |
| `5a2` | 60 | 0.123% | shape known | 0 | yes |
| `120` | 51 | 0.104% | shape known | 0 | yes |
| `2b8` | 51 | 0.104% | shape known | 0 | yes |
| `5f0` | 51 | 0.104% | shape known | 0 | yes |
| `630` | 51 | 0.104% | shape known | 0 | yes |
| `610` | 49 | 0.100% | shape known | 0 | yes |
| `582` | 47 | 0.096% | unknown | 0 | no |
| `5a4` | 47 | 0.096% | shape known | 0 | yes |
| `1c8` | 46 | 0.094% | unknown | 0 | no |
| `268` | 46 | 0.094% | shape known | 0 | yes |
| `378` | 46 | 0.094% | shape known | 0 | yes |
| `310` | 44 | 0.090% | shape known | 0 | yes |
| `1b8` | 43 | 0.088% | shape known | 0 | yes |
| `2d0` | 43 | 0.088% | shape known | 0 | yes |
| `178` | 42 | 0.086% | shape known | 0 | yes |
| `2e8` | 42 | 0.086% | shape known | 0 | yes |
| `638` | 41 | 0.084% | shape known | 0 | yes |
| `562` | 39 | 0.080% | unknown | 0 | no |
| `4d8` | 38 | 0.078% | unknown | 0 | no |
| `1b0` | 37 | 0.076% | shape known | 0 | yes |
| `150` | 36 | 0.074% | unknown | 0 | no |
| `240` | 35 | 0.071% | shape known | 0 | yes |
| `58a` | 34 | 0.069% | EXACT | 20 | no |
| `604` | 34 | 0.069% | unknown | 0 | no |
| `2d8` | 33 | 0.067% | shape known | 0 | yes |
| `720` | 33 | 0.067% | shape known | 0 | yes |
| `722` | 33 | 0.067% | shape known | 0 | yes |
| `180` | 32 | 0.065% | shape known | 0 | yes |
| `5c4` | 32 | 0.065% | EXACT | 14 | yes |
| `320` | 31 | 0.063% | shape known | 0 | yes |
| `1e0` | 30 | 0.061% | unknown | 0 | no |
| `308` | 30 | 0.061% | unknown | 0 | no |
| `4aa` | 30 | 0.061% | shape known | 0 | yes |
| `6e2` | 30 | 0.061% | unknown | 0 | no |
| `3b0` | 29 | 0.059% | unknown | 0 | no |
| `550` | 29 | 0.059% | shape known | 0 | yes |
| `450` | 28 | 0.057% | unknown | 0 | no |
| `458` | 28 | 0.057% | shape known | 0 | yes |
| `4a8` | 28 | 0.057% | unknown | 0 | no |
| `532` | 28 | 0.057% | unknown | 0 | no |
| `098` | 27 | 0.055% | shape known | 0 | yes |
| `45a` | 26 | 0.053% | shape known | 0 | yes |
| `570` | 26 | 0.053% | shape known | 0 | yes |
| `59a` | 25 | 0.051% | shape known | 0 | yes |
| `148` | 24 | 0.049% | shape known | 0 | yes |
| `390` | 24 | 0.049% | unknown | 0 | no |
| `4a2` | 24 | 0.049% | unknown | 0 | no |
| `4ba` | 24 | 0.049% | shape known | 0 | yes |
| `612` | 24 | 0.049% | shape known | 0 | yes |
| `108` | 23 | 0.047% | shape known | 0 | yes |
| `4dc` | 23 | 0.047% | unknown | 0 | no |
| `208` | 22 | 0.045% | shape known | 0 | yes |
| `59c` | 22 | 0.045% | shape known | 0 | yes |
| `55a` | 21 | 0.043% | shape known | 0 | yes |
| `580` | 21 | 0.043% | unknown | 0 | no |
| `58e` | 21 | 0.043% | unknown | 0 | no |
| `446` | 20 | 0.041% | EXACT | 20 | no |
| `572` | 19 | 0.039% | shape known | 0 | yes |
| `2c8` | 18 | 0.037% | shape known | 0 | yes |
| `318` | 18 | 0.037% | shape known | 0 | yes |
| `4e2` | 18 | 0.037% | shape known | 0 | yes |
| `6f0` | 18 | 0.037% | unknown | 0 | no |
| `100` | 17 | 0.035% | shape known | 0 | yes |
| `442` | 17 | 0.035% | EXACT | 5 | no |
| `510` | 17 | 0.035% | shape known | 0 | yes |
| `632` | 17 | 0.035% | shape known | 0 | yes |
| `41a` | 16 | 0.033% | unknown | 0 | no |
| `4a4` | 16 | 0.033% | unknown | 0 | no |
| `5b2` | 16 | 0.033% | unknown | 0 | no |
| `608` | 16 | 0.033% | shape known | 0 | yes |
| `1d8` | 15 | 0.031% | shape known | 0 | yes |
| `338` | 15 | 0.031% | unknown | 0 | no |
| `474` | 15 | 0.031% | unknown | 0 | no |
| `486` | 15 | 0.031% | unknown | 0 | no |
| `514` | 15 | 0.031% | shape known | 0 | yes |
| `564` | 15 | 0.031% | unknown | 0 | no |
| `584` | 14 | 0.029% | shape known | 0 | yes |
| `250` | 13 | 0.027% | shape known | 0 | yes |
| `60a` | 13 | 0.027% | shape known | 0 | yes |
| `200` | 12 | 0.025% | unknown | 0 | no |
| `4a6` | 12 | 0.025% | unknown | 0 | no |
| `4b2` | 12 | 0.025% | unknown | 0 | no |
| `4c4` | 12 | 0.025% | shape known | 0 | yes |
| `5ea` | 12 | 0.025% | unknown | 0 | no |
| `5f2` | 12 | 0.025% | shape known | 0 | yes |
| `71c` | 12 | 0.025% | unknown | 0 | no |
| `220` | 11 | 0.022% | shape known | 0 | yes |
| `58c` | 11 | 0.022% | unknown | 0 | no |
| `5bc` | 11 | 0.022% | unknown | 0 | no |
| `1a8` | 10 | 0.020% | unknown | 0 | no |
| `45c` | 10 | 0.020% | unknown | 0 | no |
| `57a` | 10 | 0.020% | unknown | 0 | no |
| `586` | 10 | 0.020% | shape known | 0 | yes |
| `1c0` | 9 | 0.018% | unknown | 0 | no |
| `434` | 9 | 0.018% | unknown | 0 | no |
| `490` | 9 | 0.018% | shape known | 0 | yes |
| `6dc` | 9 | 0.018% | unknown | 0 | no |
| `6e4` | 9 | 0.018% | unknown | 0 | no |
| `6ea` | 9 | 0.018% | unknown | 0 | no |
| `708` | 9 | 0.018% | unknown | 0 | no |
| `428` | 8 | 0.016% | unknown | 0 | no |
| `444` | 8 | 0.016% | unknown | 0 | no |
| `472` | 8 | 0.016% | unknown | 0 | no |
| `476` | 8 | 0.016% | unknown | 0 | no |
| `482` | 8 | 0.016% | shape known | 0 | yes |
| `4b8` | 8 | 0.016% | shape known | 0 | yes |
| `552` | 8 | 0.016% | unknown | 0 | no |
| `5b4` | 8 | 0.016% | unknown | 0 | no |
| `5be` | 8 | 0.016% | unknown | 0 | no |
| `6a2` | 8 | 0.016% | unknown | 0 | no |
| `594` | 7 | 0.014% | unknown | 0 | no |
| `5ac` | 7 | 0.014% | unknown | 0 | no |
| `298` | 6 | 0.012% | unknown | 0 | no |
| `452` | 6 | 0.012% | unknown | 0 | no |
| `528` | 6 | 0.012% | unknown | 0 | no |
| `6d4` | 6 | 0.012% | unknown | 0 | no |
| `71a` | 6 | 0.012% | unknown | 0 | no |
| `210` | 5 | 0.010% | EXACT | 5 | no |
| `360` | 5 | 0.010% | unknown | 0 | no |
| `542` | 5 | 0.010% | unknown | 0 | no |
| `5d8` | 5 | 0.010% | unknown | 0 | no |
| `5ee` | 5 | 0.010% | shape known | 0 | yes |
| `60c` | 5 | 0.010% | shape known | 0 | yes |
| `60e` | 5 | 0.010% | unknown | 0 | no |
| `63a` | 5 | 0.010% | shape known | 0 | yes |
| `6a4` | 5 | 0.010% | unknown | 0 | no |
| `6c0` | 5 | 0.010% | unknown | 0 | no |
| `6e0` | 5 | 0.010% | unknown | 0 | no |
| `6ec` | 5 | 0.010% | unknown | 0 | no |
| `218` | 4 | 0.008% | unknown | 0 | no |
| `402` | 4 | 0.008% | unknown | 0 | no |
| `43a` | 4 | 0.008% | unknown | 0 | no |
| `454` | 4 | 0.008% | unknown | 0 | no |
| `492` | 4 | 0.008% | unknown | 0 | no |
| `4ac` | 4 | 0.008% | unknown | 0 | no |
| `4c6` | 4 | 0.008% | unknown | 0 | no |
| `50c` | 4 | 0.008% | unknown | 0 | no |
| `52c` | 4 | 0.008% | unknown | 0 | no |
| `534` | 4 | 0.008% | unknown | 0 | no |
| `54c` | 4 | 0.008% | unknown | 0 | no |
| `554` | 4 | 0.008% | unknown | 0 | no |
| `560` | 4 | 0.008% | unknown | 0 | no |
| `568` | 4 | 0.008% | shape known | 0 | yes |
| `57c` | 4 | 0.008% | unknown | 0 | no |
| `590` | 4 | 0.008% | shape known | 0 | yes |
| `61c` | 4 | 0.008% | unknown | 0 | no |
| `6c8` | 4 | 0.008% | shape known | 0 | yes |
| `6cc` | 4 | 0.008% | unknown | 0 | no |
| `49c` | 3 | 0.006% | unknown | 0 | no |
| `6ca` | 3 | 0.006% | unknown | 0 | no |
| `370` | 2 | 0.004% | unknown | 0 | no |
| `5da` | 2 | 0.004% | unknown | 0 | no |
| `602` | 2 | 0.004% | unknown | 0 | no |
| `634` | 2 | 0.004% | unknown | 0 | no |
| `6e8` | 2 | 0.004% | shape known | 0 | yes |
| `44c` | 1 | 0.002% | unknown | 0 | no |
| `468` | 1 | 0.002% | unknown | 0 | no |
| `4da` | 1 | 0.002% | shape known | 0 | yes |
| `5a6` | 1 | 0.002% | shape known | 0 | yes |
| `61a` | 1 | 0.002% | unknown | 0 | no |
