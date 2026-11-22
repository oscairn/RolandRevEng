"""Field-level decoder and interpreter for BMC DSP program words (our implementation).

Where the facts come from. The word fields, unit semantics, class templates and the chip's
number handling below are FINDINGS of an external study of the same chip family (the
SYSTEM-8/SYSTEM-1 work in github.com/enorrmann/roland-plugout-reveng, measured on those units).
That repository had no license when this was written (it carries the MIT License since
2026-11-21): none of its code or text is used here. The facts were
re-expressed in our own code and each is graded by what OUR evidence says about it
(docs/bmc-isa-decoder.md has the list, and how each fact was checked):

  EXACT       the decoded semantics reproduce our native-run pairs bit for bit (the words of
              interp's exact shapes, run against Roland's native code; tests/test_bmc_isa.py
              re-runs those native tests with this decoder in place of interp's table)
  CONSISTENT  a structural claim checked on our corpus bytes (jumps land on packet starts,
              flag words sit in transfer positions, the framing words), no native pair
  EXTERNAL    measured by the external study on its hardware only; unverified by us
  CONFLICT    our native pairs contradict the external claim
  UNKNOWN     no semantics (from anyone)

run() executes EXACT variants by default. CONSISTENT and EXTERNAL ones run only with
external=True, and every run that used one reports it (result['non_exact']; the CLI prints
it). CONFLICT and UNKNOWN never run.

Numerics: mode='sim' is the binary64 arithmetic of Roland's software simulation (the
plug-in's native ports, with their operation order: fma(X, Y, inner) + W); mode='chip' is
the external study's measured silicon arithmetic: values are RAW (sign, 2-bit exponent,
29-bit magnitude, |v| < 512), each result is computed exactly and truncated toward zero
once, magnitudes wrap mod 512 with the sign kept, nothing clips at 1.0. 'chip' is a
hypothesis for the FANTOM's chip (measured on a SYSTEM-8 only).
"""
import argparse
import json
import math
import sys
from fractions import Fraction

from bmc_dsp import command_count, literal, packets

EXACT, CONSISTENT, EXTERNAL, CONFLICT, UNKNOWN = 'EXACT', 'CONSISTENT', 'EXTERNAL', 'CONFLICT', 'UNKNOWN'
ORDER = (EXACT, CONSISTENT, EXTERNAL, CONFLICT, UNKNOWN)

# ---- class templates ------------------------------------------------------------------
# One letter per body word: A/B ALU unit, M/N the two MAC words, C condition/jump position,
# T transfer, R reference, I immediate (external study, its template table; only the classes
# that occur in our corpus are listed). The header's class field (bits 15..5) is a template
# number, not a bit field.
# These 130 templates equal the `layout` values of asm/isa.json in
# github.com/enorrmann/roland-plugout-reveng (MIT License, Copyright (c) 2026 Emilio Norrmann;
# the notice is in LICENSES/roland-plugout-reveng-MIT.txt).
EXTERNAL_LAYOUTS = dict(item.split(':') for item in (
    '0: 40:MN 48:A 50:B 58:C 60:T 80:MMNN 88:MAN 90:MBN 98:MN a0:MTN a8:AA b0:AB b8:AC c0:AT c8:BB '
    'd8:BTR e0:CC e8:CT f0:TTRR 100:MMBNN 108:MMNN 110:MMTNN 118:MABN 120:MAN 128:MATN 140:MBTN '
    '148:MCCN 158:MTTNRR 160:AAB 168:AAC 170:AAT 178:ABBCCC 180:ABC 188:ABT 190:ACC 198:ACT 1a0:ATT '
    '1b0:BBC 1b8:BBT 1d0:BTT 1d8:CCCCC 1e8:CTTRRC 1f0:TTTRR 208:MMACN 220:MMBTNNR 238:MMTTNNRR '
    '240:MAACN 250:MABCN 258:MABTNR 268:MACTN 270:MATTNRR 2a0:MBTTN 2b8:MCTTNRR 2c0:MTTTNRRR 2c8:AAAC '
    '2d0:AABB 2d8:AAB 2e0:AABTRC 2e8:AACC 2f0:AACT 2f8:AATT 310:ABBT 318:AB 320:ABCTR 328:ABTTRR '
    '340:ACTT 348:ATTTRR 378:BBTTR 388:BCCT 398:BTTTRR 3b8:CTTTRRCC 3c0:TTTTRRRR 458:MMBTTNNRR '
    '45a:MMBTTTNN 478:MMTTTNNRR 47a:MMTTTTNNRR 482:MAAACTN 490:MAACTN 4aa:MABBTTN 4b8:MABCTNR '
    '4ba:MAACTTNRRCCC 4c0:MABTTNRR 4c2:MABTTTNRRR 4c4:MABTTTTNRRRR 4da:MACTTTN 4e0:MATTTNRRR '
    '4e2:MATTTTNRRRR 510:MBBTTN 512:MBBTTTNRRR 514:MBBTTTTNRRR 530:MBTTTNRRRC 550:MCTTTNRRR '
    '558:MTTTTNRRRR 55a:MTTTTTNRRRRR 568:AAACC 570:AAACT 572:AAACTTRRRC 584:AAAACTTRRC '
    '586:AABBCTTTIIRR 588:AAAATRCC 590:AABC 598:AABCTR 59a:AABCTTRRCC 59c:AABCTTTRRRCC '
    '59e:AABCTTTTRRRI 5a0:AABTTRR 5a2:AABTTTRRR 5a4:AABTTTTRR 5a6:AAATTTTTRRR 5b8:AACTTRR '
    '5c0:AATTTRRR 5c2:AATTTTRRRR 5c4:AATTTTTRRRRR 5ee:ABBCTTTI 5f0:ABBTTRR 5f2:ABBTTTRR 608:ABCTTRR '
    '60a:ABCTTT 60c:ABCTTTTRRRRC 610:ABTTTRRR 612:ABTTTTRRRR 630:ACTTTRR 632:ACTTTTRRRR 638:ATTTTRRRR '
    '63a:ATTTTTRRRRR 6c8:BBTTTRR 6e8:ACTTT 720:TTTTTRRRRR 722:TTTTTTRRRRRR').split())
EXTERNAL_LAYOUTS = {int(k, 16): v for k, v in EXTERNAL_LAYOUTS.items()}
# Ours: FANTOM/ZENOLOGY classes absent from the external table whose layout the native pairs
# fix (every word of them ran natively; tests/test_bmc_isa.py shows the decoder reproduces them).
OWN_LAYOUTS = {0x210: 'MMBBNN', 0x442: 'MMBBTTNN', 0x446: 'MMBBTTTTNN', 0x58a: 'AABBTT', 0x5c6: 'AATTTTTT'}
# Ours: the nine classes where the external template's unit count disagrees with our header
# formula on the FANTOM/ZENOLOGY bytes (265 packets). count_conflicts() shows the bytes fit our
# count: the extra word is a C-position word (00f8, a jump, a condition, a flag word), or the
# template is longer than the packet. The A/B/M letters before it stay the external ones.
COUNT_FIX = {0x120: 'MACN', 0x2d8: 'AABC', 0x178: 'ABB', 0x108: 'MMCNN', 0x098: 'MCN', 0x318: 'ABCC',
             0x1d8: 'CCC', 0x5ee: 'ABBCTTTT', 0x590: 'AABCC'}
OWN_LAYOUTS.update(COUNT_FIX)
LAYOUTS = {**EXTERNAL_LAYOUTS, **OWN_LAYOUTS}


def core_count(layout):
    """Unit positions of a template: up to the last T, or (no T) up to the first N, I or R."""
    if 'T' in layout:
        return layout.rindex('T') + 1
    for i, ch in enumerate(layout):
        if ch in 'NIR':
            return i
    return len(layout)


# ---- word fields ----------------------------------------------------------------------

def alu_fields(w):
    return dict(D=w >> 12, op=(w >> 9) & 7, X=(w >> 6) & 7, mY=(w >> 4) & 3, Y=w & 15)


def is_fe_transfer(word):
    """Plain memory transfer: mode byte fe (and its aliases), even Y (slot Y >> 1)."""
    return (word >> 4) & 0xff in (0xfe, 0xff, 0x3e, 0x0e, 0x10, 0x12) and not word & 1


def alu_variant(letter, w):
    f = alu_fields(w)
    D, op, X, mY, Y = f['D'], f['op'], f['X'], f['mY'], f['Y']
    y = 'r' if mY == 0 else 'i'
    if letter == 'A':
        if D >= 8:
            return f'A.sum8.{y}'
        if op == 0:
            return {0: 'A.nop', 3: 'A.nop', 1: f'A.mov.{y}', 2: 'A.newton', 4: 'A.addh', 5: 'A.addh',
                    6: f'A.addD.{y}', 7: f'A.addD.{y}'}[X]
        return f'A.{("", "add3", "mul", "macD", "fmaD", "fmsD", "add", "rsub")[op]}.{y}'
    nib, xb = (w >> 8) & 15, (w >> 6) & 3
    if D < 8:
        if op < 6:
            return 'B.bitop'
        return f'B.{"absadd" if op == 6 else "rsubabs"}.{y}'
    if op < 6:
        return f'B.{("min", "minneg", "max", "maxneg", "absx", "absy")[op]}.{y}'
    if op == 6:
        return 'B.frexp' if mY == 0 else f'B.shift{mY}'
    if nib == 0xe:
        if xb == 0:
            return f'B.cmp.{y}'
        if xb == 1:
            return 'B.movy'
        if xb == 2:
            return 'B.divseed'
        v = Y >> 3
        return ('B.pm', 'B.neg', 'B.abs', 'B.clamp', 'B.wrap', 'B.tri', 'B.phase', 'B.neg2')[2 * mY + v] \
            if mY != 0 else ('B.pm' if not v else 'B.pm')
    # nibble f
    if xb == 0:
        return 'S.sfu'
    if xb == 1:
        if mY == 0:
            return 'F.mov'
        if mY == 1:
            return 'F.f5'
        if mY == 2:
            return {0: 'F.save', 1: 'F.restore'}.get(Y, 'F.hadd' if Y >= 12 else 'F.f6other')
        return 'F.marker'
    return 'B.fother'


def mac_variant(w1, w2):
    f = alu_fields(w1)
    op1, mY, Y = f['op'], f['mY'], f['Y']
    op2 = (w2 >> 9) & 7
    if op1 < 2:
        return 'M.nowrite'
    half = '.half' if f['D'] >= 8 else ''
    if op2 == 0 and op1 in (6, 7):
        if mY:
            return f'M.sum.i{half}'
        return f'M.sum.yb{Y >> 3}{half}'
    c = 'r' if op2 >> 1 == 0 else 'i'
    return f'M.op{op1}.y{"r" if mY == 0 else "i"}.c{c}{half}'


def transfer_variant(w):
    mode = (w >> 4) & 0xff
    if is_fe_transfer(w):
        return 'T.store' if w >> 12 >= 8 else 'T.load'
    if mode == 0x9b:
        return 'T.flags'
    if mode == 0x28:
        return 'T.indexed'
    if mode in (0xda, 0xde, 0xdb, 0xdf) or 0xd0 <= mode <= 0xd7:
        return 'T.bank5'
    if mode == 0xa9:
        return 'T.tap'
    return 'T.other'


def c_variant(w):
    if w & 0xfff0 == 0x0090:
        return 'C.jump'
    if w & 0xfff0 in (0x0080, 0x00a0):
        return 'C.call'         # parent-to-slot call words (our hypothesis), not decoded
    if w & 0xc000 == 0x4000:
        return 'C.hset'
    if w & 0xc000:
        return 'C.other'
    if w == 0x00f8:
        return 'C.end'          # the slot-end word: no decode from anyone
    return 'C.cond'


# ---- evidence -------------------------------------------------------------------------
# Variants whose words ran against Roland's native code (interp's exact shapes); the test
# recomputes this set from interp.native_runs() and fails if it differs.
NATIVE_VARIANTS = frozenset({
    'A.add.i', 'A.add.r', 'A.fmaD.r', 'A.fmsD.r', 'A.mul.i', 'A.mul.r',
    'B.clamp', 'B.rsubabs.i', 'B.wrap', 'F.restore', 'F.save',
    'M.op2.yi.cr', 'M.op2.yr.cr', 'M.op4.yi.ci', 'M.op4.yr.cr', 'M.op7.yr.cr',
    'M.sum.i', 'M.sum.yb1', 'T.load', 'T.store'})

NOTES = {
    'M.sum.yb1': 'sum mode (op2 = 000, op1 6/7) with a register Y whose bit 3 is set: our native pairs keep '
                 'the product X*Y (every Roland word has Y bit 3 set); the external probe used Y bit 3 clear',
    'M.sum.yb0': 'sum mode with Y bit 3 clear: X + W + Z, no product (external probe, not in our corpus)',
    'C.jump': '1,347 of 1,347 corpus jumps land on a packet start (xcheck_corpus), 64 backward',
    'T.flags': '2,599 of 2,605 x9bx words sit in transfer positions of the external templates',
    'F.marker': 'ff70/ff71/ef75/ef74: framing words of every stock slot (FRAMING.md); no effect on silicon per the external study',
    'X.nop': '0001: the stock stub and padding word (FRAMING.md); a one-word no-op per the external study',
    'F.save': 'our native pairs: af60/ef60 save r2/r6; the external probe saw "no change" for one word alone',
    'F.restore': 'our native pairs: af61/ef61 restore r2/r6 (saved by F.save)',
    'C.end': '00f8, the slot end; nobody has decoded it (copied verbatim)',
}
STRUCTURAL = {'C.jump', 'T.flags', 'F.marker', 'X.nop'}
NO_SEMANTICS = {'C.call', 'B.bitop', 'B.fother', 'F.f5', 'F.f6other', 'T.other', 'C.other', 'C.end', 'X.001f', 'A.addh',
                'C.hset', 'T.indexed', 'T.bank5', 'T.tap', 'F.hadd', 'B.divseed', 'S.sfu'}
# Not modelled here although the external study gives a meaning: hidden registers (their values
# and integer scaling are not pinned down), the bank-5/indexed/tap transfers (memories our tick
# model does not have), the unit-B bit operations (fixed-point width not stated), the special
# functions (seed ROMs). They count as UNKNOWN for execution; evidence_of() reports why.


def evidence_of(variant, resolved=True):
    """Evidence class of one variant. resolved=False gives the state before this session's
    conflict work (the sum-mode split did not exist: one variant, contradicted)."""
    if not resolved and variant.startswith('M.sum.yb'):
        return CONFLICT
    if variant in NATIVE_VARIANTS:
        return EXACT
    if variant in STRUCTURAL:
        return CONSISTENT
    if variant in NO_SEMANTICS or variant.startswith('?'):
        return UNKNOWN
    return EXTERNAL


# ---- decoding -------------------------------------------------------------------------

class Op:
    __slots__ = ('pos', 'letter', 'word', 'n', 'variant')

    def __init__(self, pos, letter, word, n=None):
        self.pos, self.letter, self.word, self.n = pos, letter, word, n
        if letter in 'AB':
            self.variant = alu_variant(letter, word)
        elif letter == 'M':
            self.variant = mac_variant(word, n) if n is not None else '?M.noN'
        elif letter == 'T':
            self.variant = transfer_variant(word)
        elif letter == 'C':
            self.variant = c_variant(word)
        else:
            self.variant = f'?{letter}'


def decode(words):
    """Decode one packet (header first). Returns dict(cls, layout, ops, slots, layout_class) or
    raises ValueError for a class without a template."""
    header = words[0]
    if header < 32:
        return dict(cls=0, layout='', ops=[Op(0, 'X', header)], slots=[], core=0)
    cls = header >> 5
    layout = LAYOUTS.get(cls)
    if layout is None:
        return dict(cls=cls, layout=None, ops=[], slots=words[1:], core=None)
    body = words[1:]
    core = core_count(layout)
    if core > len(body):
        return dict(cls=cls, layout=layout, ops=[], slots=body, core=core, short=True)
    slots = body[core:]
    ops, m = [], 0
    for i in range(core):
        letter = layout[i] if i < len(layout) else '?'
        n = None
        if letter == 'M':
            n = slots[m] if m < len(slots) else None
            m += 1
        ops.append(Op(i, letter, body[i], n))
    return dict(cls=cls, layout=layout, ops=ops, slots=slots, core=core)


def x_variant(header):
    return 'X.nop' if header == 1 else 'X.001f'


# ---- numerics -------------------------------------------------------------------------

def raw_trunc(value):
    """The external study's RAW rule: exact value -> magnitude mod 512 (sign kept) -> the
    smallest exponent s with magnitude < 2^(4s-3), mantissa truncated toward zero."""
    v = Fraction(value)
    neg, a = v < 0, abs(v)
    if a >= 512:
        a = a % 512
    for s in range(4):
        if a < Fraction(2) ** (4 * s - 3):
            scale = 2 ** (32 - 4 * s)
            q = Fraction(math.floor(a * scale), scale)
            return -q if neg else q
    raise AssertionError('unreachable')


class Sim:
    """Binary64 with the native operation order."""
    name = 'sim'

    @staticmethod
    def num(v):
        return float(v)

    @staticmethod
    def out(v):
        if not math.isfinite(v):
            raise ValueError('non-finite result')
        return v

    fma = staticmethod(math.fma)

    @staticmethod
    def wrap(v):
        from oscillator_phase_study import normalize_phase_sum
        return normalize_phase_sum(v)

    @staticmethod
    def shift_up(x, bits):
        # the native port: truncate to a 2^-32 grid, shift the integer (64-bit wrap), scale back
        fixed = math.trunc(math.ldexp(x, 32)) << bits
        fixed &= (1 << 64) - 1
        if fixed >> 63:
            fixed -= 1 << 64
        return float(fixed) * 2.0 ** -32


class Chip:
    """Exact rationals, one truncation per result (external study's silicon measurements)."""
    name = 'chip'

    @staticmethod
    def num(v):
        return raw_trunc(Fraction(v))

    out = staticmethod(raw_trunc)

    @staticmethod
    def fma(a, b, c):
        return a * b + c

    @staticmethod
    def wrap(v):
        return v - 2 * math.floor((v + 1) / 2)

    @staticmethod
    def shift_up(x, bits):
        return x * 2 ** bits


MODES = {'sim': Sim, 'chip': Chip}


# ---- execution ------------------------------------------------------------------------

class Refused(ValueError):
    pass


def _imm(stream, byte, width, mode):
    data = stream[byte:byte + width]
    if len(data) != width:
        raise Refused(f'immediate at byte {byte} runs past the program')
    return mode.num(literal(data))


def run(program, memory, *, mode='sim', external=False, ports=None, literals=None, trace=None,
        max_steps=100000, result=None):
    """Execute logical program bytes once (start to end, jumps followed). Returns the ports.
    `literals`: {absolute byte offset: value} overrides of 3-byte immediates (the repo's
    native-literal policy). `result`, a dict, receives 'non_exact' (variants run that are not
    EXACT) and 'steps'."""
    N = MODES[mode]
    rows = packets(program)
    index = {off: i for i, (off, _) in enumerate(rows)}
    literals = literals or {}
    ports = [None if p is None else N.num(p) for p in ports] if ports is not None else [None] * 8
    saved, flags, pending, non_exact = {}, {g: (0, 0, 0) for g in range(1, 6)}, [], set()
    i, steps = 0, 0
    while i < len(rows):
        steps += 1
        if steps > max_steps:
            raise Refused(f'more than {max_steps} instructions (a loop that does not end?)')
        while pending and pending[0][0] <= steps:
            _, g, fl = pending.pop(0)
            flags[g] = fl
        offset, words = rows[i]
        end = offset + 2 * len(words)
        dec = decode(words)
        if dec['cls'] == 0:
            v = x_variant(words[0])
            _admit(v, external, non_exact, offset)
            i += 1
            continue
        if dec['layout'] is None:
            raise Refused(f'class {dec["cls"]:#x} at {offset:#x} has no known template')
        if dec.get('short'):
            raise Refused(f'packet at {offset:#x} is shorter than its template')
        if dec['core'] != command_count(words[0]):
            raise Refused(f'class {dec["cls"]:#x} at {offset:#x}: template and header disagree on the unit count')
        ops = dec['ops']
        for op in ops:
            _admit(op.variant, external, non_exact, offset)
        slot_base = offset + 2 * (1 + dec['core'])
        stream = program[slot_base:]

        def imm(byte, width, key=False):
            if key:
                return stream[byte:byte + width].hex()
            if width == 3 and slot_base + byte in literals:
                return N.num(literals[slot_base + byte])
            return _imm(stream, byte, width, N)

        old = ports

        def reg(k):
            if old[k] is None:
                raise ValueError(f'uninitialized port {k} at packet {offset:#x}')
            return old[k]

        # unit numbering for conditions: ops (A, B, M, jumps) then transfers, by position
        units = [op for op in ops if op.letter in 'ABM' or op.variant == 'C.jump'] + \
                [op for op in ops if op.letter == 'T']
        skipped = set()
        for op in ops:
            if op.variant == 'C.cond':
                w = op.word
                cc, neg, hi, lo = (w >> 9) & 31, (w >> 8) & 1, (w >> 4) & 15, w & 15
                cond = _cond(flags, cc) ^ neg
                field, other = (hi, lo) if cond else (lo, hi)
                if field and not other & 8:
                    if field > len(units):
                        raise Refused(f'condition {w:04x} at {offset:#x} names unit {field} of {len(units)}')
                    skipped.add(id(units[field - 1]))
        writes, stores, loads, results, jump = {}, [], {}, {}, None
        for op in ops:
            if id(op) in skipped or op.letter == 'C' and op.variant != 'C.jump':
                continue
            v, w = op.variant, op.word
            if op.letter == 'T':
                if v in ('T.load', 'T.store'):
                    k = (w & 15) >> 1
                    if k >= len(dec['slots']):
                        raise Refused(f'transfer slot {k} outside the packet at {offset:#x}')
                    address = dec['slots'][k]
                    if v == 'T.load':
                        loads[w >> 12] = N.num(memory.load(address))
                    else:
                        stores.append((address, reg((w >> 12) - 8)))
                elif v == 'T.flags':
                    g, u = (w >> 12) - 8, w & 15
                    if 1 <= g <= 5 and 1 <= u <= len(units) and id(units[u - 1]) in results:
                        pending.append((steps + 2, g, results[id(units[u - 1])]))
                    elif 1 <= g <= 5:
                        raise Refused(f'flag word {w:04x} at {offset:#x} names no executed unit')
                continue
            if v == 'C.jump':
                k = (w & 15) >> 1
                if k >= len(dec['slots']):
                    raise Refused(f'jump offset slot {k} outside the packet at {offset:#x}')
                o = dec['slots'][k]
                if jump is not None:
                    raise Refused(f'two jumps taken at {offset:#x}')
                jump = end + 2 * (o - 0x10000 if o & 0x8000 else o)
                continue
            if v in ('F.save', 'F.restore'):
                d = (w >> 12) - 8
                if v == 'F.save':
                    if d in saved:
                        raise ValueError('nested auxiliary save')
                    saved[d] = reg(d)
                else:
                    if d not in saved:
                        raise ValueError('auxiliary restore without save')
                    writes[d] = saved.pop(d)
                continue
            if v in ('F.marker', 'A.nop'):
                continue
            for d, value, fl in _execute(op, reg, imm, N, mode, words[0], old):
                if d in writes:
                    raise Refused(f'two units write r{d} at {offset:#x}')
                if d is not None:
                    writes[d] = value
                results[id(op)] = fl
        nxt = list(old)
        for d, value in writes.items():
            nxt[d] = value
        for d, value in loads.items():
            if d in writes:
                raise Refused(f'an op and a load both write r{d} at {offset:#x} (the chip adds them)')
            nxt[d] = value
        for address, value in stores:
            memory.store(address, value)
        if trace is not None:
            trace.append(dict(offset=offset, header=words[0], before=old, after=nxt.copy(),
                              writes=dict(stores)))
        ports = nxt
        if jump is not None:
            if jump == len(program):
                break
            if jump not in index:
                raise Refused(f'jump from {offset:#x} lands at {jump:#x}, not on a packet start')
            i = index[jump]
        else:
            i += 1
    if saved:
        raise ValueError('unbalanced auxiliary save at program end')
    if result is not None:
        result['non_exact'] = sorted(non_exact)
        result['steps'] = steps
    return ports


def _admit(variant, external, non_exact, offset):
    ev = evidence_of(variant)
    if ev == EXACT:
        return
    if ev in (CONFLICT, UNKNOWN) or ev in (CONSISTENT, EXTERNAL) and not external:
        raise Refused(f'{variant} at {offset:#x} is {ev}' + ('' if ev in (CONFLICT, UNKNOWN) else
                                                           '; pass external=True to run it'))
    non_exact.add(f'{variant} ({ev})')


def _cond(flags, cc):
    if cc < 4:
        return (False, True, True, True)[cc]
    if cc >= 24:
        return True
    g, k = divmod(cc, 4)
    z, n, v = flags[g]
    return (not z, not n, not v, n or z)[k]


def _flags(value, exact=None):
    a = exact if exact is not None else value
    return (int(value == 0), int(value < 0), int(abs(a) >= 512))


def _execute(op, reg, imm, N, mode, header, old):
    """Yield (destination, value, flags) for one A/B/M unit."""
    w = op.word
    f = alu_fields(w)
    D, opc, X, mY, Y = f['D'], f['op'], f['X'], f['mY'], f['Y']
    v = op.variant

    def yop():
        if mY and mode == 'sim' and w in NATIVE_POLICY:
            # Roland's native port multiplies by a precise constant keyed by these literal bytes
            table = NATIVE_POLICY[w]()
            k = imm(Y, 3, key=True)
            if k in table:
                return table[k]
        if mY:
            return imm(Y, (0, 2, 3, 4)[mY])
        r = reg(Y & 7)
        return -r if Y & 8 else r

    if op.letter == 'A':
        if v.startswith('A.sum8'):
            res = N.out((reg(X) + yop()) + reg(opc))
            yield D - 8, res, _flags(res)
            return
        y = yop() if not (opc == 0 and X == 2) else None
        if opc == 0:
            if X == 1:
                res = N.out(y)
            elif X in (6, 7):
                res = N.out(reg(D) + y)
            elif X == 2:     # Newton step, all with old values
                d1, yy = (D + 1) & 7, Y & 7
                a, b, c = reg(D), reg(d1), reg(yy)
                yield D, N.out(a * b), _flags(a * b)
                t = N.out(2 - b * c)
                yield d1, t, _flags(t)
                yield yy, N.out(b * c), _flags(b * c)
                return
            else:
                raise Refused(f'unit A op 0 sub-code {X} not modelled')
        else:
            x, d = reg(X), reg(D) if opc in (1, 3, 4, 5) else None
            res = {1: lambda: (d + x) + y, 2: lambda: x * y, 3: lambda: N.fma(x, y, d),
                   4: lambda: N.fma(x, d, y), 5: lambda: N.fma(-x, d, y), 6: lambda: x + y,
                   7: lambda: y - x}[opc]()
            res = N.out(res)
        yield D, res, _flags(res)
        return
    if op.letter == 'B':
        if v.startswith('B.absadd') or v.startswith('B.rsubabs'):
            x = abs(reg(X))
            res = N.out(x + yop() if opc == 6 else yop() - x)
            yield D, res, _flags(res)
            return
        d = D - 8
        if v.split('.')[1] in ('min', 'minneg', 'max', 'maxneg'):
            x, y = reg(X), yop()
            if opc in (1, 3):
                x = -x
            res = N.out(min(x, y) if opc < 2 else max(x, y))
            yield d, res, (int(x == y), int(res < 0), 0)
            return
        if v.startswith('B.absx'):
            res = N.out(abs(reg(X)))
        elif v.startswith('B.absy'):
            res = N.out(abs(yop()))
        elif v.startswith('B.shift'):
            x = reg(X)
            if mY == 1:
                if mode == 'sim':
                    res = N.out(Sim.shift_up(x, Y))
                else:
                    res = N.out(x * 2 ** Y)
            else:
                res = N.out(x * Fraction(1, 2 ** (Y + (16 if mY == 3 else 0)))) if mode == 'chip' else \
                    N.out(x * 2.0 ** -(Y + (16 if mY == 3 else 0)))
        elif v == 'B.frexp':
            x = reg(X)
            if x == 0:
                m, e = 0, -31
            else:
                m, e = math.frexp(x) if mode == 'sim' else _frexp(x)
            yield d, N.out(m), _flags(m)
            yield Y & 7, N.out(e), _flags(e)
            return
        elif v.startswith('B.cmp'):
            res = reg(d) + yop()
            yield None, None, _flags(res)
            return
        elif v == 'B.movy':
            res = N.out(yop())
        else:
            ry = reg(Y & 7)
            if v == 'B.pm':
                res = N.out(reg(d) + (-ry if Y & 8 else ry))
            elif v == 'B.abs':
                res = N.out(abs(ry))
            elif v == 'B.clamp':
                res = N.out(-1.0 if ry < -1 else min(ry, 1.0)) if mode == 'sim' else N.out(max(-1, min(ry, 1)))
            elif v == 'B.wrap':
                res = N.out(N.wrap(ry))
            elif v == 'B.tri':
                res = N.out(1 - 2 * abs(N.wrap(-ry - Fraction(3, 2) if mode == 'chip' else -ry - 1.5)))
            elif v == 'B.phase':
                res = N.out((ry % 2) / 2)
            elif v in ('B.neg', 'B.neg2'):
                res = N.out(-ry)
            elif v == 'F.mov':
                res = N.out(ry)
            else:
                raise Refused(f'{v} not modelled')
        yield d, res, _flags(res)
        return
    if op.letter == 'M':
        n = op.n
        op1 = opc
        Z, op2, C, mW, W = n >> 12, (n >> 9) & 7, (n >> 6) & 7, (n >> 4) & 3, n & 15
        x = reg(X)
        if mY:
            y = imm(Y, (0, 2, 3, 4)[mY])
        else:
            y = reg(Y & 7)            # bit 3 of a register Y is not a negation
        z = (-reg(Z & 7) if Z & 8 else reg(Z & 7)) if op1 & 4 or (op2 == 0 and op1 in (6, 7)) else None
        wv = (imm(W, (0, 2, 3, 4)[mW]) if mW else (-reg(W & 7) if W & 8 else reg(W & 7))) if op1 & 2 else None
        sign = -1 if op1 & 1 else 1
        sum_mode = op2 == 0 and op1 in (6, 7)
        if sum_mode:
            inner = z
            if not mY and not Y & 8:      # external probe: no product with Y bit 3 clear
                acc = sign * x + inner
                res = acc + wv
                yield _mac_dest(D, res, N)
                return
        elif op1 & 4:
            cm = op2 >> 1
            c = reg(C) if cm == 0 else imm(C + (8 if op2 & 1 else 0), (0, 2, 3, 4)[cm])
            inner = c * z
            if mode == 'sim':
                inner = float(inner)
        else:
            inner = None
        if inner is None:
            res = N.fma(sign * x, y, wv) if wv is not None else sign * x * y
        else:
            res = N.fma(sign * x, y, inner)
            if wv is not None:
                res = res + wv
        yield _mac_dest(D, res, N)
        return
    raise Refused(f'unit {op.letter} not modelled')


def _drive():
    from fdrv_resample_study import DRIVE_SCALES
    return DRIVE_SCALES


def _post():
    from fdrv_post_cubic_study import POST_SCALES
    return POST_SCALES


# sim mode only: words whose native port uses a table constant instead of the stored literal
NATIVE_POLICY = {0x0426: _drive, 0x4529: _drive, 0x24a0: _post, 0x65a3: _post}


def _mac_dest(D, res, N):
    if D >= 8:
        res = res / 2
    out = N.out(res)
    return (D & 7, out, _flags(out, res))


def _frexp(x):
    a, e = abs(x), 0
    while a >= 1:
        a, e = a / 2, e + 1
    while a < Fraction(1, 2):
        a, e = a * 2, e - 1
    return (a if x > 0 else -a), e


# ---- corpus coverage ------------------------------------------------------------------

def packet_evidence(words, resolved=True):
    """(packet class, [(variant, class)]): the worst class of its words and of its template."""
    dec = decode(words)
    if dec['cls'] == 0:
        v = x_variant(words[0])
        return evidence_of(v, resolved), [(v, evidence_of(v, resolved))]
    if dec['layout'] is None:
        return UNKNOWN, [('?class', UNKNOWN)]
    if dec.get('short') or dec['core'] != command_count(words[0]) or not resolved and dec['cls'] in COUNT_FIX:
        return CONFLICT, [('?count', CONFLICT)]
    pairs = [(op.variant, evidence_of(op.variant, resolved)) for op in dec['ops']]
    layout_ev = EXACT if dec['cls'] in NATIVE_CLASSES else CONSISTENT if dec['cls'] in OWN_LAYOUTS else EXTERNAL
    worst = max([layout_ev] + [e for _, e in pairs], key=ORDER.index)
    return worst, pairs


# Classes whose packets ran natively (their templates are fixed by our pairs); recomputed by the test.
NATIVE_CLASSES = frozenset({0x40, 0x48, 0x50, 0x60, 0x80, 0xa0, 0xa8, 0xc0, 0xd8, 0xf0, 0x110, 0x158, 0x160,
                            0x170, 0x1a0, 0x1d0, 0x1f0, 0x210, 0x238, 0x2a0, 0x2e0, 0x2f8, 0x3c0, 0x442,
                            0x446, 0x478, 0x47a, 0x58a, 0x5c0, 0x5c2, 0x5c4, 0x5c6})


def coverage(programs_list, resolved=True):
    """Corpus packets and distinct control words by evidence class."""
    import collections
    pk, words = collections.Counter(), {}
    total = 0
    for stream in programs_list:
        try:
            rows = packets(stream)
        except ValueError:
            continue
        for _, w in rows:
            total += 1
            ev, pairs = packet_evidence(w, resolved)
            pk[ev] += 1
            if w[0] >= 32:
                for word, (var, e) in zip(w[1:1 + command_count(w[0])], pairs if len(pairs) > 1 or pairs[0][0][0] != '?' else []):
                    words[word] = max(words.get(word, EXACT), e, key=ORDER.index)
                if pairs and pairs[0][0][0] == '?':
                    for word in w[1:1 + command_count(w[0])]:
                        words[word] = max(words.get(word, EXACT), pairs[0][1], key=ORDER.index)
    wc = collections.Counter(words.values())
    return dict(packets=total, by_class={k: pk[k] for k in ORDER},
                share={k: round(100 * pk[k] / total, 2) for k in ORDER},
                distinct_control_words={k: wc[k] for k in ORDER})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('coverage', help='corpus coverage by evidence class (needs the local corpus)')
    r = sub.add_parser('run', help='run an assembled program once on zeroed ports and memory')
    r.add_argument('source')
    r.add_argument('--external', action='store_true', help='also run CONSISTENT and EXTERNAL variants')
    r.add_argument('--mode', choices=MODES, default='sim')
    args = ap.parse_args(argv)
    if args.cmd == 'coverage':
        import bmc_survey as survey
        streams = [p['stream'] for p in survey.corpus()]
        print(json.dumps(dict(before=coverage(streams, resolved=False), after=coverage(streams)), indent=1))
        return 0
    import bmc_asm
    from pathlib import Path
    program = bmc_asm.assemble(Path(args.source).read_text())

    class Zero:
        cells = {}

        def load(self, a):
            return self.cells.get(a, 0.0)

        def store(self, a, v):
            self.cells[a] = v
    info = {}
    out = run(program, Zero(), mode=args.mode, external=args.external, ports=[0.0] * 8, result=info)
    print(json.dumps(dict(ports=[float(p) for p in out], mode=args.mode, steps=info['steps'],
                          non_exact_semantics_used=info['non_exact']), indent=1))
    if info['non_exact']:
        print('NOTE: this run used semantics that are not EXACT on our native pairs: ' +
              ', '.join(info['non_exact']), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())


# ---- the template/count conflicts (work item 2b) ----------------------------------------

def _c_like(word):
    """A word that only fits a unit position as a C-position word or a flag transfer."""
    return c_variant(word) in ('C.end', 'C.jump', 'C.hset') or word & 0xc000 == 0 and (word >> 9) & 31 >= 4 \
        or (word >> 4) & 0xff == 0x9b


def count_conflicts(streams):
    """Every packet whose external template gives another unit count than our header formula,
    judged against the bytes: 'template longer than the packet' (the template cannot apply),
    'extra word is C-like' (the word our count adds is 00f8, a jump, a hidden-register load, a
    condition with cc >= 4, or an x9bx flag word: it belongs in a unit position, not in the
    slot array the template puts it in), jump landings under our count, and 'unexplained'."""
    import collections
    out = collections.defaultdict(lambda: collections.Counter())
    for stream in streams:
        try:
            rows = packets(stream)
        except ValueError:
            continue
        starts = {off for off, _ in rows} | {len(stream)}
        for off, w in rows:
            if w[0] < 32 or (w[0] >> 5) not in EXTERNAL_LAYOUTS:
                continue
            lay = EXTERNAL_LAYOUTS[w[0] >> 5]
            his, ours = core_count(lay), command_count(w[0])
            if his == ours:
                continue
            row = out[(w[0] >> 5, lay, ours, his)]
            row['packets'] += 1
            if his > len(w) - 1:
                row['template longer than the packet'] += 1
            elif ours > his and all(_c_like(x) for x in w[1 + his:1 + ours]):
                row['extra word is C-like'] += 1
            elif ours < his and set(range(his - ours)) <= {(x & 15) >> 1 for x in w[1:1 + ours] if x & 0xffc0 == 0x0080}:
                row['the template\'s extra units are slot words that our 008x-00ax words address'] += 1
            elif _roundness(w, ours, lay) < _roundness(w, his, lay):
                row['immediates are short (round) numbers only under our count'] += 1
            else:
                row['unexplained'] += 1
            pool = w[1 + ours:]
            for x in w[1:1 + ours]:
                if c_variant(x) == 'C.jump':
                    k = (x & 15) >> 1
                    o = pool[k] - 0x10000 if k < len(pool) and pool[k] & 0x8000 else pool[k] if k < len(pool) else None
                    row['jump lands on a packet start (our count)' if o is not None and off + 2 * (len(w) + o) in starts
                        else 'jump misses (our count)'] += 1
    return {f'{c:#x} {lay} ours={o} template={h}': dict(v) for (c, lay, o, h), v in
            sorted(out.items(), key=lambda kv: -kv[1]['packets'])}


def _roundness(words, core, layout):
    """Significant mantissa bits of the template's A/B-position immediates if the unit count
    were `core` (fewer = rounder constants); 99 when a read falls outside the packet."""
    stream = b''.join(x.to_bytes(2, 'big') for x in words[1 + core:])
    bits = 0
    for x, letter in zip(words[1:1 + core], layout):
        mY, Y = (x >> 4) & 3, x & 15
        if mY and letter in 'AB':
            data = stream[Y:Y + (0, 2, 3, 4)[mY]]
            if len(data) != (0, 2, 3, 4)[mY]:
                return 99
            m = int.from_bytes(data, 'big') & ((1 << (8 * len(data) - 3)) - 1)
            bits += m.bit_length() - ((m & -m).bit_length() - 1) if m else 0
    return bits
