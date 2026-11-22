FANTOM-07 v1.08 — CORE1 DSP PROGRAM READBACK AND LOADER (bmc0)

This extends the bounded ROM diagnostic. Its five requests (marker, snapshot,
selftest, vectors, key) behave as before. Three new requests call Roland's own
DSP driver inside bmc0 CORE1:

    READ     ReadDspProg: up to 120 bytes of a DSP's program RAM per request
    WRITE    StackWriteDspProg: one 4..60-byte chunk, then read back and compared;
             DSP0 below 0x13e4, or DSP1/4/5 effect slots 0x3000..0xc000 only
    RESTORE  DSP0's stock boot program rewritten from CORE1's own copy, then compared

Every driver call is word-aligned, a multiple of four and under 64 bytes, so the
driver uses its CPU copy loop: no DMA and no literal-port access. Nothing here
writes flash, the CORE1 image or any other persistent storage; DSP program RAM
is the only target, and a power cycle reloads DSP0 from the CORE1 image.

These requests were tested only in emulation (Unicorn, stock image at its real
addresses, program RAM modelled as plain memory). They have NOT run on the
Fantom. The DSP keeps running while its program is rewritten: expect noise or
silence from that DSP during WRITE. Keep the volume down.

REQUIREMENTS AND SCOPE

Same as the ROM diagnostic kit: the owner's Fantom-07 on v1.08 with persistent SSH.
The board1 step only checks the existing installation and this kit's UPA hash.

FLASH-DRIVE PREPARATION AND INSTALL

Exactly as for the ROM diagnostic: copy ONLY the two files inside flash-drive/
to the USB root (update_fntm0, FNTM0_UPA.BIN), WRITE + USB MEMORY at power-on,
require this exact line before moving the drive:

    OSCAIRN BMC CHECK OK: DSP LOADER bmc0 CORE1

then keep power on, move the drive to EXT DEVICE, wait for board2 End, power off,
start normally. If CHECK FAILED appears, do not proceed to EXT DEVICE.

AFTER NORMAL BOOT

The owner runs tools/fantom_core1_dsp_probe.py, one operation per call, in the
order of notes/bmc-emu/RUNBOOK.md: marker first (the reader's), then READ of DSP0
0..0x20, before any WRITE.

RESTORE

restore-drive/ contains the exact stock v1.08 BMC UPA and its matching board1
checker. Replace BOTH root files with that pair and use the same two-stage
procedure. The earlier marker and ROM diagnostic kits remain known-working
custom images. Stock restoration through this route has not been tried on the
instrument. Do not initialize the keyboard or perform a factory reset.

Firmware flashing can leave the keyboard unable to start. Use stable power.
This is a custom research payload, not an official Roland release.
