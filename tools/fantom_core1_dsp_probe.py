"""Host side of the bmc0 CORE1 DSP loader diagnostic: requests, reply decoding, chunking.

Request and reply layout: docs/fantom-core1-dsp-loader.md. The functions above main()
build bytes and decode bytes only. main() talks to the instrument over USB MIDI; only the
owner runs it, one operation per call, after flashing the loader build.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import time

from core1_sysex import inspect

HEADER = bytes.fromhex('f0 41 10 4e 11')
READ, WRITE, RESTORE = 0x52, 0x57, 0x58
PEEK, POKE = 0x50, 0x4b      # probe build only (fantom_core1_dsp_loader.s assembled with PROBE=1)
APERTURES = {d: 0x41480000 + 0x100000 * d for d in range(6)} | {6: 0x41260000}
READ_MAX, WRITE_MAX, BOOT_LENGTH, SLOTS = 120, 60, 0x13e4, (0x3000, 0xc000)
STATUS = {1: 'complete', 11: 'rejected request', 12: 'chunk sum mismatch, nothing written',
          13: 'driver DMA or program lock busy, nothing written',
          14: 'written, read-back differs'}


def groups(value, count):
    """Seven-bit groups, high first."""
    if not 0 <= value < 1 << (7 * count):
        raise ValueError('Value does not fit its seven-bit groups')
    return bytes((value >> (7 * (count - 1 - i))) & 127 for i in range(count))


def nibbles(word):
    return bytes((word >> shift) & 15 for shift in range(28, -1, -4))


def message(op, dsp, address, count, extra=b''):
    body = bytes(8) + bytes([op, dsp]) + groups(address, 4) + groups(count, 2) + extra
    return HEADER + body + bytes([-sum(body) & 127, 0xf7])


def read_request(dsp, address, count):
    if not 0 <= dsp <= 6 or address % 4 or count % 4 or not 0 < count <= READ_MAX:
        raise ValueError('READ takes DSP 0..6, a word-aligned address and 4..120 bytes')
    return message(READ, dsp, address, count)


def write_request(address, stored, dsp=0):
    """One WRITE chunk: `stored` is program bytes in stored (LE32 word) order. DSP0 below
    0x13e4, or DSP1/4/5 inside the effect slot region 0x3000..0xc000."""
    low, high = (0, BOOT_LENGTH) if dsp == 0 else SLOTS if dsp in (1, 4, 5) else (1, 0)
    if address % 4 or len(stored) % 4 or not 0 < len(stored) <= WRITE_MAX or not low <= address <= address + len(stored) <= high:
        raise ValueError('WRITE takes 4..60 word-aligned bytes inside DSP0 0..0x13e4 or DSP1/4/5 0x3000..0xc000')
    words = struct.unpack(f'<{len(stored) // 4}I', stored)
    extra = nibbles(sum(words) & 0xffffffff) + b''.join(nibbles(w) for w in words)
    return message(WRITE, dsp, address, len(stored), extra)


def restore_request():
    return message(RESTORE, 0, 0, 0)


def stock_read_request(dsp, address, count):
    """Unmodified CORE1's own read service (command 11) on DSP program RAM: no flash needed.
    Its reply frame holds at most 32 bytes (larger counts overrun the stock helper's stack)."""
    if dsp not in APERTURES or address % 4 or count % 4 or not 4 <= count <= 32 or address + count > 0x10000:
        raise ValueError('stock read takes DSP 0..6, word-aligned, 4..32 bytes below 0x10000')
    body = groups(APERTURES[dsp] - 0x41100000 + address, 4) + groups(count, 4)
    return HEADER + body + bytes([-sum(body) & 127, 0xf7])


def stock_read_bytes(packet):
    result = inspect(packet)
    if result['form'] != 'debug_mmio_read_reply':
        raise ValueError('Not a stock read reply')
    return result['address'], b''.join(w.to_bytes(4, 'little') for w in result['words'])


def read_plan(dsp, address, count):
    return [read_request(dsp, a, min(READ_MAX, address + count - a)) for a in range(address, address + count, READ_MAX)]


EMPTY = bytes.fromhex('f800020b00000100')   # stored 0b02 00f8 0001 0000: the stock empty-slot stub
HEAD = len(EMPTY)


def upload_plan(stored):
    """WRITE chunks for a whole program placed at DSP0 address 0, in a safe order: first the
    empty program (the stub) over the head, so the DSP returns at once while the rest is
    rewritten; then the body from byte 8 on; the head last. A running program that jumps
    back into code being rewritten can hang the DSP until a power cycle (the external
    SYSTEM-8 study saw it; stock bmc0 DSP0 has only forward jumps, our programs have none)."""
    if len(stored) % 4 or not stored or len(stored) > BOOT_LENGTH:
        raise ValueError('Program must be 4..0x13e4 bytes, a multiple of four')
    if len(stored) <= HEAD:
        return [write_request(0, stored)]
    return ([write_request(0, EMPTY)] +
            [write_request(a, stored[a:a + WRITE_MAX]) for a in range(HEAD, len(stored), WRITE_MAX)] +
            [write_request(0, stored[:HEAD])])


def decode(packet):
    """One 75-byte reply -> dict. READ replies carry `data` (stored-order bytes)."""
    result = inspect(packet)
    words = result.get('words', [])
    if result['form'] != 'debug_mmio_read_reply' or result['offset'] != 0 or len(words) != 8:
        raise ValueError('Expected an eight-word diagnostic reply')
    op, status = words[0] >> 16 & 0xff, words[0] & 0xff
    if words[0] >> 24 != 0x44 or op not in (READ, WRITE, RESTORE, PEEK, POKE) and status != 11:
        raise ValueError('Not a DSP loader reply')
    report = dict(op=chr(op) if 32 <= op < 127 else op, status=status,
                  status_text=STATUS.get(status, 'unknown'), complete=status == 1)
    if op == READ and status == 1:
        report.update(chunk=words[0] >> 8 & 0xff, dsp=words[1] >> 28, address=words[1] & 0x0fffffff,
                      words=words[2:])
    elif op == WRITE:
        report.update(dsp=words[1] >> 28, address=words[1] & 0x0fffffff, count=words[2], sum_sent=words[3],
                      sum_read_back=words[4], first_difference=words[5], busy=words[6])
    elif op == PEEK and status == 1:
        report.update(dsp=words[1] >> 28, address=words[1] & 0x0fffffff, words=words[2:])
    elif op == POKE:
        report.update(dsp=words[1] >> 28, address=words[1] & 0x0fffffff, count=words[2], sum_sent=words[3],
                      sum_read_back=words[4], first_difference=words[5])
    elif op == RESTORE:
        report.update(source=words[1], length=words[2], differing_words=words[3],
                      bytes_written=words[4], sum_read_back=words[5], busy=words[6])
    return report


def read_bytes(replies, address, count):
    """Assemble READ replies (duplicates allowed, they must agree) into `count` bytes."""
    chunks = {}
    for reply in replies:
        if reply['op'] != 'R' or not reply['complete']:
            continue
        data = b''.join(w.to_bytes(4, 'little') for w in reply['words'])
        if chunks.setdefault(reply['address'], data) != data:
            raise ValueError('Duplicate replies disagree')
    out = b''
    while len(out) < count:
        data = chunks.get(address + len(out))
        if data is None:
            raise ValueError(f'Missing READ chunk at {address + len(out):#x}')
        out += data[:min(24, count - len(out))]
    return out


def program_image(name):
    """Stored bytes for DSP0 address 0: examples/programs/<name>.bmc in the boot programs' framing;
    `stub` is the stock empty-slot stub 0b02 00f8 0001 alone."""
    import bmc_asm
    import bmc_framing
    if name == 'stub':
        return bmc_framing.stored(bmc_framing.STUB)
    source = Path(__file__).resolve().parents[1] / 'examples' / 'programs' / f'{name}.bmc'
    return bmc_framing.stored(bmc_framing.wrap_parent(bmc_asm.assemble(source.read_text())))


# ---- single-step probe (probe build) ------------------------------------------------------
# Bank 5 (CORE1's dump table: "DPCn (RAW)", DSP n at 0x41116000 + n*0x4000) is plain memory the
# DSP reads and writes with tag-A addresses (A000 + word) and the CPU reads and writes as RAW
# words. A step program loads r0..r7 from STEP_OPERANDS, runs one instruction, and stores r0..r7
# to STEP_RESULTS, every sample. One bank-5 transfer per instruction: the external SYSTEM-8
# study measured that bank 5 serves only one load and one store per instruction.
STEP_RESULTS, STEP_OPERANDS = 0x100, 0x110        # bank-5 word indices (A100.., A110..)
SENTINEL = 0x7fffffff                             # poked into the results first: a change proves a run


def raw_word(value):
    from bmc_dsp import encode_literal
    return int.from_bytes(encode_literal(value, 4), 'big')


def raw_value(word):
    from bmc_dsp import literal
    return literal(word.to_bytes(4, 'big'))


def peek_request(dsp, address, count):
    if not 0 <= dsp <= 6 or address % 4 or count % 4 or not 0 < count <= 24 or address + count > 0x1000:
        raise ValueError('PEEK takes DSP 0..6, a word-aligned bank-5 byte address and 4..24 bytes below 0x1000')
    return message(PEEK, dsp, address, count)


def poke_request(dsp, address, words):
    if not 0 <= dsp <= 6 or address % 4 or not 0 < len(words) <= 6 or address + 4 * len(words) > 0x1000:
        raise ValueError('POKE takes DSP 0..6, a word-aligned bank-5 byte address and 1..6 words below 0x1000')
    extra = nibbles(sum(words) & 0xffffffff) + b''.join(nibbles(w) for w in words)
    return message(POKE, dsp, address, 4 * len(words), extra)


def step_program(instruction):
    """Logical body: load r0..r7 from bank 5, `instruction` (one packet's words), a 0001, store
    r0..r7 to bank 5. Framed for DSP0 address 0 by step_plan."""
    from bmc_dsp import assemble
    rows = [[0x0c03, (k << 12) | 0x0fe0, 0xa000 | (STEP_OPERANDS + k)] for k in range(8)]
    rows += [list(instruction), [0x0001]]
    rows += [[0x0c03, ((8 + k) << 12) | 0x0fe0, 0xa000 | (STEP_RESULTS + k)] for k in range(8)]
    return assemble(rows)


def step_plan(instruction, registers, dsp=0):
    """Requests, in order, for one single-step measurement on DSP0: sentinel into the results,
    the operands, the step program (empty program first, head last), then two PEEKs."""
    import bmc_framing
    if len(registers) != 8:
        raise ValueError('eight register values')
    words = [raw_word(v) for v in registers]
    plan = [poke_request(dsp, 4 * STEP_RESULTS, [SENTINEL] * 6), poke_request(dsp, 4 * STEP_RESULTS + 24, [SENTINEL] * 2),
            poke_request(dsp, 4 * STEP_OPERANDS, words[:6]), poke_request(dsp, 4 * STEP_OPERANDS + 24, words[6:])]
    plan += upload_plan(bmc_framing.stored(bmc_framing.wrap_parent(step_program(instruction))))
    plan += [peek_request(dsp, 4 * STEP_RESULTS, 24), peek_request(dsp, 4 * STEP_RESULTS + 24, 8)]
    return plan


def step_result(replies):
    """The eight result registers from the two PEEK replies (None where the sentinel stayed)."""
    peeks = {r['address']: r['words'] for r in replies if r['op'] == 'P' and r['complete']}
    words = peeks[4 * STEP_RESULTS][:6] + peeks[4 * STEP_RESULTS + 24][:2]
    return [None if w == SENTINEL else raw_value(w) for w in words]


def exchange(outgoing, incoming, packet, settle=0.5, timeout=3.0):
    import mido
    outgoing.send(mido.Message.from_bytes(packet))
    replies, deadline, last = [], time.monotonic() + timeout, None
    while time.monotonic() < deadline and (last is None or time.monotonic() - last < settle):
        for message_ in incoming.iter_pending():
            data = bytes(message_.bytes())
            if message_.type == 'sysex' and data[:5] == bytes.fromhex('f041104e13') and len(replies) < 32:
                replies.append(decode(data))
                last = time.monotonic()
        time.sleep(0.005)
    return replies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--out', type=Path, required=True, help='New report (or image) path')
    sub = parser.add_subparsers(dest='operation', required=True)
    r = sub.add_parser('read', parents=[common])
    r.add_argument('--dsp', type=int, default=0)
    r.add_argument('--address', type=lambda s: int(s, 0), default=0)
    r.add_argument('--count', type=lambda s: int(s, 0), default=0x20)
    u = sub.add_parser('upload', parents=[common])
    u.add_argument('--program', type=Path, required=True, help='stored-order bytes for DSP0 address 0')
    w = sub.add_parser('write', parents=[common], help='one chunk; reads it first and refuses unless it equals --expect')
    w.add_argument('--dsp', type=int, required=True)
    w.add_argument('--address', type=lambda s: int(s, 0), required=True)
    w.add_argument('--data', type=bytes.fromhex, required=True, help='stored-order bytes, hex')
    w.add_argument('--expect', type=bytes.fromhex, required=True, help='current bytes, hex')
    sub.add_parser('restore', parents=[common])
    s = sub.add_parser('stock-read', parents=[common], help='stock CORE1 only: 4..32 bytes, no flash')
    s.add_argument('--dsp', type=int, default=0)
    s.add_argument('--address', type=lambda s: int(s, 0), default=0)
    s.add_argument('--count', type=lambda s: int(s, 0), default=0x20)
    st = sub.add_parser('step', parents=[common], help='probe build only: run one instruction on DSP0 and read r0..r7')
    st.add_argument('--words', required=True, help='the instruction as dotted hex words, header first')
    st.add_argument('--registers', required=True, help='r0..r7 as eight comma-separated numbers')
    i = sub.add_parser('image', parents=[common], help='write a program image file; no device')
    i.add_argument('--name', required=True)
    args = parser.parse_args()
    if args.out.exists() or not args.out.parent.is_dir():
        parser.error('Output must be a new file in an existing directory; nothing sent')
    if args.operation == 'image':
        data = program_image(args.name)
        args.out.write_bytes(data)
        print(json.dumps(dict(name=args.name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                              chunks=len(upload_plan(data)))))
        return
    import mido
    source, destination = 'FANTOM-06 07 08 MIDI OUT1', 'FANTOM-06 07 08 MIDI IN1'
    if source not in mido.get_input_names() or destination not in mido.get_output_names():
        parser.error('Exact Fantom MIDI endpoints are not present; nothing sent')
    report = dict(operation=args.operation, complete=False)
    with mido.open_input(source) as incoming, mido.open_output(destination) as outgoing:
        if args.operation == 'read':
            replies = []
            for packet in read_plan(args.dsp, args.address, args.count):
                replies += exchange(outgoing, incoming, packet)
            data = read_bytes(replies, args.address, args.count)
            report.update(dsp=args.dsp, address=args.address, count=args.count,
                          sha256=hashlib.sha256(data).hexdigest(), hex=data.hex(), complete=True)
        elif args.operation == 'upload':
            stored = args.program.read_bytes()
            report.update(program_sha256=hashlib.sha256(stored).hexdigest(), chunks=[])
            for packet in upload_plan(stored):
                replies = [x for x in exchange(outgoing, incoming, packet) if x['op'] == 'W']
                report['chunks'].append(replies)
                if not replies or any(x != replies[0] for x in replies) or not replies[0]['complete']:
                    report['aborted'] = exchange(outgoing, incoming, restore_request(), settle=1.0, timeout=10)
                    break
            else:
                report['complete'] = True
        elif args.operation == 'step':
            instruction = [int(w, 16) for w in args.words.split('.')]
            registers = [float(v) for v in args.registers.split(',')]
            replies = []
            for packet in step_plan(instruction, registers):
                got = exchange(outgoing, incoming, packet)
                replies += got
                if not got or not all(x['complete'] for x in got):
                    report['aborted'] = exchange(outgoing, incoming, restore_request(), settle=1.0, timeout=10)
                    break
            else:
                report.update(instruction=args.words, registers=registers, results=step_result(replies), complete=True)
                report['restore'] = exchange(outgoing, incoming, restore_request(), settle=1.0, timeout=10)
        elif args.operation == 'stock-read':
            import mido
            outgoing.send(mido.Message.from_bytes(stock_read_request(args.dsp, args.address, args.count)))
            deadline, found = time.monotonic() + 3, []
            while time.monotonic() < deadline:
                for message_ in incoming.iter_pending():
                    data = bytes(message_.bytes())
                    if message_.type == 'sysex' and data[:5] == bytes.fromhex('f041104e13') and len(found) < 8:
                        found.append(stock_read_bytes(data))
                time.sleep(0.005)
            want = APERTURES[args.dsp] + args.address
            data = [d for a, d in found if a == want]
            report.update(dsp=args.dsp, address=args.address, count=args.count, replies=len(found))
            if data and all(d == data[0] for d in data):
                report.update(sha256=hashlib.sha256(data[0]).hexdigest(), hex=data[0].hex(), complete=True)
        elif args.operation == 'write':
            packet = write_request(args.address, args.data, args.dsp)    # validates before sending anything
            if len(args.expect) != len(args.data):
                parser.error('--expect and --data differ in length; nothing sent')
            replies = []
            for request in read_plan(args.dsp, args.address, len(args.data)):
                replies += exchange(outgoing, incoming, request)
            before = read_bytes(replies, args.address, len(args.data))
            report.update(dsp=args.dsp, address=args.address, before=before.hex(), data=args.data.hex())
            if before == args.expect:
                report['replies'] = [x for x in exchange(outgoing, incoming, packet) if x['op'] == 'W']
                report['complete'] = bool(report['replies']) and all(x['complete'] for x in report['replies'])
            else:
                report['refused'] = 'current bytes differ from --expect; nothing written'
        else:
            report['replies'] = exchange(outgoing, incoming, restore_request(), settle=1.0, timeout=10)
            report['complete'] = bool(report['replies']) and all(x['complete'] for x in report['replies'])
    args.out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'hex'}, indent=2))
    if not report['complete']:
        parser.exit(1, 'Not complete; see the report\n')


if __name__ == '__main__':
    main()
