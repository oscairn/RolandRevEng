"""Text assembler for the exact packet shapes (and their inverse).

One packet per line:   op operand, operand, ...   ; comment
  op       an alias from ALIASES, or the shape spelled as hex words joined by dots
           (header first: 1e05.0fe0.4fe2). Only shapes of class `exact` are accepted
           unless assemble(..., allow_assumed=True).
  operand  one per transfer control and per literal-reading arithmetic control, in
           control-word order:
             io:16     tag-2 cell (address 0x2016)    d:10   tag-0 cell (0x0010)
             c:3       live coefficient (0xc003)      $2018  raw 16-bit address
             #0.75     literal; width (2 or 3 bytes) comes from the control word
           Extension words are filled in from the shape table (the checked values).
  .equ name value      defines a symbol usable as an operand (e.g. .equ y d:20)

disassemble(bytes) prints the same syntax; assemble(disassemble(b)) == b.
"""
import re

import bmc_interp as interp
from bmc_dsp import assemble as pack, command_count, encode_literal, literal, packets

ALIASES = {
    'ld.p0.p4': (0x1e05, 0x0fe0, 0x4fe2),
    'ld.p0.p3': (0x1e05, 0x0fe0, 0x3fe2),
    'ld.p0.p1.p2': (0x3e07, 0x0fe0, 0x1fe2, 0x2fe4),
    'ld.p4.p5.p6': (0x3e07, 0x4fe0, 0x5fe2, 0x6fe4),
    'mul.p0p4.by.p3': (0x1503, 0x0403, 0x4503),
    'mul.lit.p2p6': (0x1506, 0x2420, 0x6523),
    'add.p0p2.p4p6.st.p0.p4': (0x5f07, 0x0c02, 0x4d06, 0x8fe0, 0xcfe2),
    'st.p0.p4': (0x1e05, 0x8fe0, 0xcfe2),
    'st.p0.p0': (0x1e05, 0x8fe0, 0x8fe2),
    'st.p2.p6': (0x1e05, 0xafe0, 0xefe2),
    'st.p5.p5': (0x1e05, 0xdfe0, 0xdfe2),
    'fma.p5.p4.quarter': (0x0804, 0x5512),
    'wrap.p5': (0x0a02, 0xdee5),
}
NAMES = {v: k for k, v in ALIASES.items()}


def _operand_slots(shape):
    """(kind, byte offset, width) per operand, in control order; kind addr|lit2|lit3."""
    slots = []
    for word in shape[1:]:
        if interp.is_transfer(word):
            slots.append(('addr', 2 * ((word & 15) // 2), 2))
        elif word in interp.LIT3:
            slots.append(('lit3', word & 15, 3))
        elif word in interp.SHORT_MUL and word & 63 == 0x10 or word == 0x5d50:
            slots.append(('lit2', 0, 2))
        elif word in (0x2e92, 0x6f90):
            slots.append(('lit2', 2 * ((word & 15) // 2), 2))
    return slots


def _value(token, symbols):
    token = symbols.get(token, token)
    if token.startswith('#'):
        return ('lit', float(token[1:]))
    for prefix, tag in (('io:', 0x2000), ('d:', 0x0000), ('c:', 0xc000)):
        if token.startswith(prefix):
            cell = int(token[len(prefix):], 16)
            if not 0 <= cell <= (0xfff if tag == 0xc000 else 0x7ff if tag == 0 else 0xfff):
                raise ValueError(f'cell out of range: {token}')
            return ('addr', tag | cell)
    if token.startswith('$'):
        return ('addr', int(token[1:], 16))
    raise ValueError(f'bad operand {token!r}')


def assemble_line(op, operands, allow_assumed=False):
    shape = ALIASES.get(op) or tuple(int(w, 16) for w in op.split('.'))
    entry = interp.SHAPE_TABLE.get(shape)
    if entry is None:
        raise ValueError(f'unknown shape {op}')
    if entry['class'] != 'exact' and not (allow_assumed and entry['class'] == 'assumed'):
        raise ValueError(f'shape {op} is {entry["class"]}, not exact')
    variant = sorted(entry['variants'])[0]
    fixed = {i: w for i, w in variant if i != 'len'}
    pool_len = dict(variant)['len']
    slots = _operand_slots(shape)
    if len(operands) != len(slots):
        raise ValueError(f'{op} takes {len(slots)} operands, got {len(operands)}')
    raw = [None] * (2 * pool_len)
    for index, word in fixed.items():
        raw[2 * index:2 * index + 2] = list(word.to_bytes(2, 'big'))
    for (kind, offset, width), (vkind, value) in zip(slots, operands):
        if (kind == 'addr') != (vkind == 'addr'):
            raise ValueError(f'{op}: operand kind mismatch ({kind} slot, {vkind} value)')
        data = value.to_bytes(2, 'big') if kind == 'addr' else encode_literal(value, width)
        for k, byte in enumerate(data):
            if raw[offset + k] is not None and raw[offset + k] != byte:
                raise ValueError(f'{op}: operands overlap with different bytes at pool byte {offset + k}')
            raw[offset + k] = byte
    if None in raw:
        raise ValueError(f'{op}: pool byte {raw.index(None)} has no operand')
    pool = [raw[i] << 8 | raw[i + 1] for i in range(0, len(raw), 2)]
    words = list(shape) + pool
    if interp.fixed_words(words) not in entry['variants']:
        raise ValueError(f'{op}: assembled extension words differ from the table')
    return words


def assemble(text, allow_assumed=False):
    symbols, rows = {}, []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split(';')[0].strip()
        if not line:
            continue
        try:
            if line.startswith('.equ'):
                _, name, value = line.split()
                symbols[name] = value
                continue
            op, _, rest = line.partition(' ')
            operands = [_value(t.strip(), symbols) for t in rest.split(',') if t.strip()]
            rows.append(assemble_line(op, operands, allow_assumed))
        except ValueError as error:
            raise ValueError(f'line {number}: {error}') from None
    return pack(rows)


def _format_address(a):
    tag = a >> 12
    return f'io:{a & 0xfff:x}' if tag == 2 else f'd:{a:x}' if tag == 0 else f'c:{a & 0xfff:x}' if tag == 0xc else f'${a:04x}'


def disassemble(program):
    lines = []
    for offset, words in packets(program):
        shape = interp.control_shape(words) if words[0] >= 32 else (words[0],)
        if shape not in interp.SHAPE_TABLE:
            raise ValueError(f'unknown shape at {offset:#x}')
        count = command_count(words[0])
        raw = b''.join(w.to_bytes(2, 'big') for w in words[1 + count:])
        ops = []
        for kind, off, width in _operand_slots(shape):
            if kind == 'addr':
                ops.append(_format_address(int.from_bytes(raw[off:off + 2], 'big')))
            else:
                ops.append('#' + repr(literal(raw[off:off + width])))
        name = NAMES.get(shape, '.'.join(f'{w:04x}' for w in shape))
        lines.append(f'{name} {", ".join(ops)}'.rstrip())
    return '\n'.join(lines) + '\n'
