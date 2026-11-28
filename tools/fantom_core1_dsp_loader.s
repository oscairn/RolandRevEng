@ bmc0 CORE1 DSP program readback and loader: the bounded ROM reader
@ (fantom_core1_rom_reader.s) unchanged for its five 15-byte requests, plus three
@ longer requests that call the stock driver: READ (ReadDspProg), WRITE and RESTORE
@ (StackWriteDspProg, the routine the boot upload chain calls per segment).
@ Every driver call is word-aligned, a multiple of 4 and under 64 bytes, so both
@ routines take their CPU copy loop: no literal-port edge access and no DMA.
@ Request and reply layout: docs/fantom-core1-dsp-loader.md.
.syntax unified
.cpu cortex-m4
.thumb
.equ DMA,       0x40001000
.equ LATCH,     0x6102d330
.equ PATTERN,   0x6102d340
.equ BOUNCE,    0x6102d380
.ifndef PACKETIZE
.equ PACKETIZE, 0x0111f0bf
.endif
.ifndef READ_PROG
.equ READ_PROG, 0x0112f74d          @ CBmcDspDrv::ReadDspProg(int, uint, uint, uint *)
.endif
.ifndef WRITE_PROG
.equ WRITE_PROG, 0x0112f583         @ CBmcDspDrv::StackWriteDspProg(int, uint, uint, const uint *)
.endif
.ifndef BOOT_SOURCE
.equ BOOT_SOURCE, 0x610849d0        @ DSP0 boot program's stored words (list 0x61085dc4)
.endif
.ifndef BOOT_LENGTH
.equ BOOT_LENGTH, 0x13e4            @ its length: every byte WRITE may touch, RESTORE rewrites
.endif
.equ DMA_STATE, 0x200847f0          @ driver DMA state byte (0 idle)
.equ PROG_LOCK, 0x2008480c          @ WriteDspProgAllImpl's exclusion flag (0 free)
.equ READ_MAX,  120                 @ bytes per READ request: five replies
.equ READ_SPAN, 0x10000             @ READ stays below this byte address
.equ SLOT_LOW,  0x3000              @ WRITE window on DSP1/4/5: the effect slots
.equ SLOT_HIGH, 0xc000

.section .entry,"ax",%progbits
.global reader_entry
.thumb_func
reader_entry:
    movw ip, #:lower16:rom_reader
    movt ip, #:upper16:rom_reader
    bx ip

.section .text,"ax",%progbits
.balign 4
.global rom_reader
.thumb_func
rom_reader:
    push.w {r4-r11, lr}
    sub sp, #116
    mrs r1, primask
    cmp r1, #0
    bne finish
    ldr r1, [r0]
    cmp r1, #10
    bne dsp_ops
    ldr r5, [r0, #8]
    lsls r1, r5, #8
    bne finish
    lsrs r5, r5, #24
    cmp r5, #3
    bhi finish
    ldrb r1, [r0, #13]
    cmp r1, #0xf7
    bne finish
    add r1, r0, #4
    movs r2, #9
    movs r3, #0
check_sum:
    ldrb r4, [r1], #1
    cmp r4, #128
    bhs finish
    adds r3, r4
    subs r2, #1
    bne check_sum
    tst r3, #127
    bne finish
    ldr r4, [r0, #4]
    cmp r5, #1
    beq snapshot_check
    cmp r4, #0
    beq address_ok
    ldr r1, =0x40690000
    cmp r4, r1
    bne finish
    cmp r5, #3
    bne finish
address_ok:
    cmp r5, #0
    beq marker
    b init_report
snapshot_check:
    lsls r1, r4, #8
    bne finish
    lsrs r4, r4, #24
    cmp r4, #7
    bhi finish
init_report:
    add r0, sp, #80
    movs r1, #8
    movs r2, #0
clear_report:
    str r2, [r0], #4
    subs r1, #1
    bne clear_report
    cmp r5, #1
    beq snapshot
    ldr r8, =PATTERN
    movs r0, #1
    mov r9, r0
    cmp r5, #2
    beq source_ready
    ldr r8, =0x01200000
    movs r0, #2
    mov r9, r0
    cmp r4, #0
    beq source_ready
    ldr r8, =0x012034c0
    movs r0, #6
    mov r9, r0
source_ready:
    str r8, [sp, #84]
    ldr r0, =0x5244ff00
    str r0, [sp, #80]
    ldr r0, =LATCH
    ldr r1, [r0]
    cmp r1, #0
    bne latched
    ldr r0, =0xe000ed14
    ldr r0, [r0]
    tst r0, #0x10000
    bne cache_on
    ldr r6, =DMA
    ldr r0, [r6]
    tst r0, #0x80000000
    beq disabled
    mrs r10, primask
    cpsid i
    movs r7, #7
find_channel:
    add r6, r7, #1
    lsls r6, #4
    ldr r0, =DMA
    adds r6, r0
    ldm r6, {r0-r3}
    orrs r0, r1
    orrs r0, r2
    orrs r0, r3
    beq channel_ready
    subs r7, #1
    bpl find_channel
    movs r0, #3
    b restore_mask
channel_ready:
    ldr r0, =0x52440000
    orr r0, r0, r7, lsl #8
    str r0, [sp, #80]
    movs r0, #0
    mov r11, r0
next_word:
    ldm r6, {r0-r3}
    orrs r0, r1
    orrs r0, r2
    orrs r0, r3
    bne channel_changed
    ldr r1, =BOUNCE
    ldr r0, =0xa5a5a5a5
    movs r2, #32
fill_bounce:
    str r0, [r1], #4
    subs r2, #1
    bne fill_bounce
    add r0, r8, r11, lsl #2
    str r0, [r6, #8]
    ldr r0, =BOUNCE
    str r0, [r6, #12]
    mov r0, #0x08000000
    str r0, [r6, #4]
    mov r0, #0xa0000000
.global dma_trigger
dma_trigger:
    str r0, [r6]
    dsb sy
    movw r4, #8192
.global dma_poll
dma_poll:
    ldr r0, [r6, #4]
    and r0, r0, #0x70000
    cmp r0, #0
    beq poll_again
    ldr r1, [r6]
    tst r1, #0x80000000
    beq terminal
poll_again:
    subs r4, #1
    bne dma_poll
    ldr r0, [r6]
    bic r0, r0, #0x80000000
    str r0, [r6]
    dsb sy
    movs r0, #5
    b latch_error
terminal:
    cmp r0, #0x50000
    bne dma_error
    ldr r0, [r6, #8]
    add r1, r8, r11, lsl #2
    adds r1, #4
    cmp r0, r1
    bne count_error
    ldr r0, [r6, #12]
    ldr r1, =BOUNCE + 4
    cmp r0, r1
    bne count_error
    ldr r2, =0xa5a5a5a5
    movs r3, #31
guard_loop:
    ldr r0, [r1], #4
    cmp r0, r2
    bne canary_error
    subs r3, #1
    bne guard_loop
    ldr r0, =BOUNCE
    ldr r0, [r0]
    cmp r5, #2
    bne store_result
    ldr r1, =PATTERN
    ldr r1, [r1]
    cmp r0, r1
    bne pattern_error
store_result:
    add r1, sp, #88
    str r0, [r1, r11, lsl #2]
    bl clear_channel
    add r11, #1
    cmp r11, r9
    blo next_word
    movs r0, #1
    b restore_mask
dma_error:
    movs r0, #6
    b terminal_error
count_error:
    movs r0, #9
    b terminal_error
canary_error:
    movs r0, #7
    b terminal_error
pattern_error:
    movs r0, #10
terminal_error:
    mov r4, r0
    bl clear_channel
    mov r0, r4
latch_error:
    ldr r1, =LATCH
    movs r2, #1
    str r2, [r1]
    b restore_mask
channel_changed:
    movs r0, #3
restore_mask:
    msr primask, r10
    b status
latched:
    movs r0, #8
    b status
cache_on:
    movs r0, #4
    b status
disabled:
    movs r0, #2
status:
    ldr r1, [sp, #80]
    orrs r0, r1
    str r0, [sp, #80]
    b send_report
clear_channel:
    movs r1, #0
    str r1, [r6]
    str r1, [r6, #4]
    str r1, [r6, #8]
    str r1, [r6, #12]
    dsb sy
    bx lr
snapshot:
    ldr r0, =0x444d0000
    orrs r0, r4
    str r0, [sp, #80]
    ldr r0, =DMA
    ldr r1, [r0]
    str r1, [sp, #84]
    adds r4, #1
    add r0, r0, r4, lsl #4
    ldm r0, {r1-r4}
    add r0, sp, #88
    stm r0, {r1-r4}
    ldr r0, =0xe000ed00
    ldr r1, [r0]
    str r1, [sp, #104]
    ldr r1, [r0, #20]
    str r1, [sp, #108]
send_report:
    bl emit
    b finish
marker:
    adr.w r0, marker_data
    movs r1, #19
    ldr r3, =PACKETIZE
    blx r3
finish:
    add sp, #116
    pop.w {r4-r11, pc}

@ emit: the eight report words at caller sp+80 as one 75-byte nibble reply built at
@ caller sp+0, through the stock packetizer. Keeps the caller's 8-byte alignment.
.thumb_func
emit:
    push {r3-r7, lr}
    add r4, sp, #24
    ldr r0, =0x4e1041f0
    str r0, [r4]
    movs r0, #0x13
    str r0, [r4, #4]
    movs r0, #0
    strb r0, [r4, #8]
    add r5, r4, #80
    add r6, r4, #9
    movs r3, #8
    movs r7, #0
emit_word:
    ldr r0, [r5], #4
    movs r1, #8
emit_nibble:
    lsrs r2, r0, #28
    adds r7, r2
    strb r2, [r6], #1
    lsls r0, #4
    subs r1, #1
    bne emit_nibble
    subs r3, #1
    bne emit_word
    rsbs r7, #0
    and r7, #127
    strb r7, [r4, #73]
    movs r0, #0xf7
    strb r0, [r4, #74]
    mov r0, r4
    movs r1, #75
    ldr r3, =PACKETIZE
    blx r3
    pop {r3-r7, pc}

@ ---- DSP program operations (payload longer than the reader's ten bytes) ----
@ payload p = r0+4: p[0..7] zero (stock helper: count 0, no read), p[8] op,
@ p[9] dsp, p[10..13] byte address (7-bit groups, high first), p[14..15] byte count,
@ WRITE only: p[16..23] word-sum nibbles, p[24..] data nibbles; then checksum, F7.
dsp_ops:
    add r4, r0, #4
    mov r9, r1
    cmp r9, #18
    blo finish
    cmp r9, #255
    bhi finish
    add r0, r4, r9
    ldrb r1, [r0, #-1]
    cmp r1, #0xf7
    bne finish
    sub r2, r9, #1
    movs r3, #0
    mov r0, r4
ops_sum:
    ldrb r1, [r0], #1
    cmp r1, #128
    bhs finish
    adds r3, r1
    subs r2, #1
    bne ops_sum
    tst r3, #127
    bne finish
    ldr r0, [r4]
    ldr r1, [r4, #4]
    orrs r0, r1
    bne finish
    ldrb r5, [r4, #8]
    ldrb r6, [r4, #9]
    ldrb r7, [r4, #10]
    ldrb r0, [r4, #11]
    orr r7, r0, r7, lsl #7
    ldrb r0, [r4, #12]
    orr r7, r0, r7, lsl #7
    ldrb r0, [r4, #13]
    orr r7, r0, r7, lsl #7
    ldrb r8, [r4, #14]
    ldrb r0, [r4, #15]
    orr r8, r0, r8, lsl #7
    add r0, sp, #80
    movs r1, #8
    movs r2, #0
ops_clear:
    str r2, [r0], #4
    subs r1, #1
    bne ops_clear
    mov r0, #0x44000000
    orr r0, r0, r5, lsl #16
    str r0, [sp, #80]
    orr r0, r7, r6, lsl #28
    str r0, [sp, #84]
    cmp r6, #6
    bhi reject
    tst r7, #3
    bne reject
    tst r8, #3
    bne reject
    cmp r5, #0x52
    beq op_read
    cmp r5, #0x57
    beq op_write
    cmp r5, #0x58
    beq op_restore
.ifdef PROBE
    cmp r5, #0x50
    beq op_peek
    cmp r5, #0x4b
    beq op_poke
.endif
reject:
    movs r0, #11
ops_status:
    ldr r1, [sp, #80]
    orrs r0, r1
    str r0, [sp, #80]
    b send_report

@ READ: count bytes from (dsp, address) in calls of up to 24 bytes, one reply each.
@ Reply: [id 'D''R' chunk status][dsp<<28|address][six data words, stored order].
op_read:
    cmp r9, #18
    bne reject
    cmp r8, #0
    beq reject
    cmp r8, #READ_MAX
    bhi reject
    add r0, r7, r8
    cmp r0, #READ_SPAN
    bhi reject
    movs r0, #0
    mov r11, r0
read_chunk:
    cmp r8, #24
    ite hi
    movhi r9, #24
    movls r9, r8
    add r0, sp, #88
    movs r1, #6
    movs r2, #0
read_clear:
    str r2, [r0], #4
    subs r1, #1
    bne read_clear
    mrs r10, primask
    cpsid i
    mov r0, r6
    mov r1, r7
    mov r2, r9
    add r3, sp, #88
    ldr ip, =READ_PROG
    blx ip
    msr primask, r10
    ldr r0, =0x44520001
    orr r0, r0, r11, lsl #8
    str r0, [sp, #80]
    orr r0, r7, r6, lsl #28
    str r0, [sp, #84]
    bl emit
    add r7, r9
    add r11, #1
    subs r8, r9
    bne read_chunk
    b finish

@ WRITE: one chunk of 4..60 bytes into DSP0 below BOOT_LENGTH, or into the effect
@ slot region SLOT_LOW..SLOT_HIGH of DSP1, DSP4 or DSP5 (stock effect placements at
@ 0x3020, 0x4020, 0x8040, 0x9040, 0xa040). Decode and check the word sum first
@ (nothing is written on a mismatch), refuse while the driver's DMA or the manager's
@ program lock is busy, write with StackWriteDspProg, read the chunk back with
@ ReadDspProg and compare.
@ Reply: [id 'D''W' status][dsp<<28|address][count][sum sent][sum read back]
@        [first differing byte offset or ffffffff][dma state | lock<<8][0].
op_write:
    cmp r8, #0
    beq reject
    cmp r8, #60
    bhi reject
    add r0, r7, r8
    cmp r6, #0
    bne write_slot
    ldr r1, =BOOT_LENGTH
    cmp r0, r1
    bhi reject
    b write_length
write_slot:
    cmp r6, #1
    beq slot_dsp
    cmp r6, #4
    blo reject
    cmp r6, #5
    bhi reject
slot_dsp:
    cmp r7, #SLOT_LOW
    blo reject
    cmp r0, #SLOT_HIGH
    bhi reject
write_length:
    add r0, r8, #13
    cmp r9, r0, lsl #1
    bne reject
    add r0, r4, #16
    bl nibbles_word
    bcs reject
    str r0, [sp, #60]
    add r4, r4, #24
    movs r5, #0
    movs r11, #0
write_decode:
    mov r0, r4
    bl nibbles_word
    bcs reject
    str r0, [sp, r11]
    add r5, r0
    add r4, #8
    add r11, #4
    cmp r11, r8
    blo write_decode
    ldr r0, [sp, #60]
    str r8, [sp, #88]
    str r0, [sp, #92]
    str r5, [sp, #96]
    cmp r0, r5
    itt ne
    movne r0, #12
    bne ops_status
    mrs r10, primask
    cpsid i
    bl busy_word
    str r0, [sp, #112]
    cbz r0, write_now
    msr primask, r10
    ldr r0, [sp, #112]
    str r0, [sp, #104]
    movs r0, #13
    b ops_status
write_now:
    mov r0, r6
    mov r1, r7
    mov r2, r8
    mov r3, sp
    ldr ip, =WRITE_PROG
    blx ip
.global write_done
write_done:
    msr primask, r10
    movs r4, #0
    movs r5, #0
    mov r11, #-1
verify_chunk:
    sub r9, r8, r4
    cmp r9, #24
    it hi
    movhi r9, #24
    mrs r10, primask
    cpsid i
    mov r0, r6
    add r1, r7, r4
    mov r2, r9
    add r3, sp, #88
    ldr ip, =READ_PROG
    blx ip
    msr primask, r10
    movs r0, #0
verify_word:
    add r1, sp, #88
    ldr r1, [r1, r0]
    add r5, r1
    add r3, r4, r0
    ldr r2, [sp, r3]
    cmp r1, r2
    beq verify_next
    cmp r11, #-1
    it eq
    moveq r11, r3
verify_next:
    adds r0, #4
    cmp r0, r9
    blo verify_word
    add r4, r9
    cmp r4, r8
    blo verify_chunk
    ldr r0, [sp, #60]
    str r8, [sp, #88]
    str r0, [sp, #92]
    str r5, [sp, #96]
    str r11, [sp, #100]
    ldr r0, [sp, #112]
    str r0, [sp, #104]
    movs r0, #0
    str r0, [sp, #108]
    cmp r11, #-1
    ite eq
    moveq r0, #1
    movne r0, #14
    b ops_status

@ RESTORE: DSP0's stock boot program back from CORE1's own boot list source, through
@ StackWriteDspProg in 60-byte pieces, then compared word by word via ReadDspProg.
@ Reply: [id 'D''X' status][source][length][differing words][bytes written]
@        [sum read back][dma state | lock<<8][0].
op_restore:
    cmp r6, #0
    bne reject
    cmp r7, #0
    bne reject
    cmp r8, #0
    bne reject
    cmp r9, #18
    bne reject
    ldr r0, =BOOT_SOURCE
    str r0, [sp, #84]
    ldr r0, =BOOT_LENGTH
    str r0, [sp, #88]
    movs r4, #0
restore_chunk:
    ldr r0, =BOOT_LENGTH
    sub r9, r0, r4
    cmp r9, #60
    it hi
    movhi r9, #60
    mrs r10, primask
    cpsid i
    bl busy_word
    cbz r0, restore_now
    msr primask, r10
    str r0, [sp, #104]
    str r4, [sp, #96]
    movs r0, #13
    b ops_status
restore_now:
    movs r0, #0
    mov r1, r4
    mov r2, r9
    ldr r3, =BOOT_SOURCE
    add r3, r4
    ldr ip, =WRITE_PROG
    blx ip
    msr primask, r10
    add r4, r9
    ldr r0, =BOOT_LENGTH
    cmp r4, r0
    blo restore_chunk
.global restore_written
restore_written:
    str r4, [sp, #96]
    movs r4, #0
    movs r5, #0
    movs r11, #0
restore_verify:
    ldr r0, =BOOT_LENGTH
    sub r9, r0, r4
    cmp r9, #20
    it hi
    movhi r9, #20
    mrs r10, primask
    cpsid i
    movs r0, #0
    mov r1, r4
    mov r2, r9
    mov r3, sp
    ldr ip, =READ_PROG
    blx ip
    msr primask, r10
    movs r0, #0
restore_word:
    ldr r1, [sp, r0]
    add r5, r1
    ldr r2, =BOOT_SOURCE
    add r2, r4
    ldr r2, [r2, r0]
    cmp r1, r2
    it ne
    addne r11, #1
    adds r0, #4
    cmp r0, r9
    blo restore_word
    add r4, r9
    ldr r0, =BOOT_LENGTH
    cmp r4, r0
    blo restore_verify
    str r11, [sp, #92]
    str r5, [sp, #100]
    cmp r11, #0
    ite eq
    moveq r0, #1
    movne r0, #14
    b ops_status

.ifdef PROBE
@ ---- Probe build only (assembled with --defsym PROBE=1; the flash kit is built without) ----
@ PEEK and POKE: 4..24 bytes of a DSP's bank-5 RAW view (CORE1's own dump table names it
@ "DPCn (RAW)": DSP n at 0x41116000 + n*0x4000, DSPM (dsp 6) at 0x41112000; 0x1000 bytes).
@ With WRITE these make a single-step probe: the host pokes operands into bank 5, writes a
@ test program that loads them, runs one instruction and stores the registers back, then
@ peeks the results (docs/fantom-core1-dsp-loader.md, "Single-step probe").
@ PEEK reply:  [id 'D''P' 1][dsp<<28|address][six words].
@ POKE (payload as WRITE): [id 'D''K' status][dsp<<28|address][count][sum sent]
@              [sum read back][first differing byte offset or ffffffff][0][0].
op_peek:
    cmp r9, #18
    bne reject
    cmp r8, #0
    beq reject
    cmp r8, #24
    bhi reject
    add r0, r7, r8
    cmp r0, #0x1000
    bhi reject
    bl dpc_base
    movs r1, #0
peek_word:
    ldr r2, [r0, r1]
    add r3, sp, #88
    str r2, [r3, r1]
    adds r1, #4
    cmp r1, r8
    blo peek_word
    ldr r0, =0x44500001
    str r0, [sp, #80]
    b send_report

op_poke:
    cmp r8, #0
    beq reject
    cmp r8, #24
    bhi reject
    add r0, r7, r8
    cmp r0, #0x1000
    bhi reject
    add r0, r8, #13
    cmp r9, r0, lsl #1
    bne reject
    add r0, r4, #16
    bl nibbles_word
    bcs reject
    str r0, [sp, #60]
    add r4, r4, #24
    movs r5, #0
    movs r11, #0
poke_decode:
    mov r0, r4
    bl nibbles_word
    bcs reject
    str r0, [sp, r11]
    add r5, r0
    add r4, #8
    add r11, #4
    cmp r11, r8
    blo poke_decode
    ldr r0, [sp, #60]
    str r8, [sp, #88]
    str r0, [sp, #92]
    cmp r0, r5
    itt ne
    movne r0, #12
    bne ops_status
    bl dpc_base
    movs r1, #0
    movs r5, #0
    mov r11, #-1
poke_word:
    ldr r2, [sp, r1]
    str r2, [r0, r1]
    ldr r3, [r0, r1]
    add r5, r3
    cmp r2, r3
    beq poke_next
    cmp r11, #-1
    it eq
    moveq r11, r1
poke_next:
    adds r1, #4
    cmp r1, r8
    blo poke_word
    str r5, [sp, #96]
    str r11, [sp, #100]
    cmp r11, #-1
    ite eq
    moveq r0, #1
    movne r0, #14
    b ops_status

@ dpc_base: r0 = bank-5 RAW view of DSP r6 (0..5, 6 = DSPM) + byte address r7. Uses r0 only.
.thumb_func
dpc_base:
    ldr r0, =0x41116000
    add r0, r0, r6, lsl #14
    cmp r6, #6
    bne dpc_offset
    ldr r0, =0x41112000
dpc_offset:
    add r0, r7
    bx lr
.endif

@ nibbles_word: r0 -> eight bytes, high nibble first. Returns the word in r0, carry
@ clear; carry set if a byte is above 15. Uses r1-r3 only.
.thumb_func
nibbles_word:
    mov r1, r0
    movs r0, #0
    movs r2, #8
nibbles_next:
    ldrb r3, [r1], #1
    cmp r3, #16
    bhs nibbles_bad
    orr r0, r3, r0, lsl #4
    subs r2, #1
    bne nibbles_next
    cmp r2, #1          @ 0 - 1 borrows: carry clear
    bx lr
nibbles_bad:
    cmp r3, #0          @ r3 >= 16: no borrow, carry set
    bx lr

@ busy_word: DMA state byte | program lock << 8 in r0 (0 = both idle). Uses r1.
.thumb_func
busy_word:
    ldr r0, =DMA_STATE
    ldrb r0, [r0]
    ldr r1, =PROG_LOCK
    ldrb r1, [r1]
    orr r0, r0, r1, lsl #8
    bx lr

.balign 4
marker_data:
    .byte 0xf0,0x41,0x10,0x4e,0x13,0,0,0,0,4,15,5,3,4,3,5,2,0x57,0xf7
.balign 4
.ltorg
