"""Shape-gated BMC packet interpreter (work item 2).

Accepts any order of the 92 packet shapes that occur in the 20 exact profiles, and
refuses every other packet. A shape is the header plus its control words. A packet of a
known shape is accepted only when its pool words that are neither addresses (indexed by a
transfer) nor literals (indexed by an arithmetic word) equal those of a checked
occurrence: those are extension operands, and only the checked values are known.

Each shape has an evidence class (SHAPE_TABLE, filled by `classify()`):
  exact    - its packets ran against Roland's native code bit for bit in this repo's
             session tests (tests/test_interp.py names the run per shape);
  assumed  - the meaning comes from the profile it sits in, not from a native run here;
             executed only with allow_assumed=True;
  context  - known shape whose operation spans packets (the LINEDRIVE mix assignment);
             never executed alone.
Anything else raises UnknownShape.

Semantics are those of src/tools/bmc_emulator.py with two corrections, both checked
against native execution: the allpass words (0e0b with 22c1/12c2) compute
`a + fma(-x, k, b*k)` and the dry/wet words (080b/13c0, 490b/53c0) compute
`fma(L, dry, W*wet)`, the instruction order of the native callbacks (2dfb2c..,
2dfd0c.., 2f813c..). The repo emulator's separately rounded forms agree only on the
dyadic test vectors its tests use.

Execution model (unchanged): controls of one packet read the incoming ports; loads
read memory now and land in the next packet; stores and port updates commit at the end
of the packet. `memory` provides load(address) and store(address, value); tick.Dsp does.
"""
import math
import struct

import bmc_survey as survey  # noqa: F401  (repo tools on sys.path)
from bmc_dsp import command_count, literal, packets


class UnknownShape(ValueError):
    pass


def f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def _finite(value, where):
    if not isinstance(value, float) or not math.isfinite(value):
        raise ValueError(f'non-finite result at {where}')
    return value


def is_transfer(word):
    return word & 0xff0 == 0xfe0 and not word & 1


# ---- literal references: which pool bytes an arithmetic word reads ------------------
LIT3 = {0x0ca4, 0x4da7, 0x0ca8, 0x4dab, 0x0c24, 0x4d27, 0x2420, 0x6523, 0x1426, 0x5529,
        0x14a8, 0x55ab, 0x1464, 0x5567, 0x1424, 0x5527, 0x04a4, 0x45a7, 0x0468, 0x456b,
        0x2466, 0x6569, 0x1428, 0x552b, 0x0424, 0x4527}
KEYED3 = {0x0426: 'drive', 0x4529: 'drive', 0x24a0: 'post', 0x65a3: 'post'}  # native-policy tables
SHORT_MUL = {0x0403, 0x4503, 0x2443, 0x6547, 0x2410, 0x6510, 0x1400, 0x5504, 0x1440, 0x5544,
             0x2403, 0x6503, 0x2483, 0x6583, 0x1443, 0x5543, 0x5510}


def literal_words(word):
    """Pool word indices an arithmetic word reads as a literal (free operands)."""
    if word in LIT3:
        i = word & 15
        return set(range(i // 2, (i + 2) // 2 + 1))
    if word in SHORT_MUL and word & 63 == 0x10 or word == 0x5d50:
        return {0}
    if word in (0x2e92, 0x6f90):
        return {(word & 15) // 2}
    return set()


def free_pool_words(words):
    count = command_count(words[0])
    controls = words[1:1 + count]
    free = set()
    for word in controls:
        if is_transfer(word):
            free.add((word & 15) // 2)
        else:
            free |= literal_words(word)
    return {i for i in free if i < len(words) - 1 - count}


def control_shape(words):
    return tuple(words[:1 + command_count(words[0])])


def fixed_words(words):
    count = command_count(words[0])
    pool = words[1 + count:]
    free = free_pool_words(words)
    return tuple((i, w) for i, w in enumerate(pool) if i not in free) + (('len', len(pool)),)


# ---- the shape table ----------------------------------------------------------------

def profile_programs():
    """(kind, program bytes) for every repo example spec plus the three default specs."""
    import json
    from bmc_subset import assemble_fragment
    specs = [json.loads(p.read_text()) for p in sorted((survey.SRC / 'examples').glob('*.json'))]
    specs = [s for s in specs if isinstance(s, dict)]
    specs += [dict(kind='stereo_input', input_addresses=[0x2016, 0x2017]),
              dict(kind='line_input_mix_store', input_addresses=[0x2016, 0x2017]),
              dict(kind='dry_wet_tail_with_scratch', wet_addresses=[1, 2], coefficient_slots=[1, 2, 3, 4],
                   scratch_addresses=[5, 6])]
    return [(s['kind'], assemble_fragment(s)) for s in specs]


def build_table():
    table = {}
    for kind, program in profile_programs():
        for _, words in packets(program):
            entry = table.setdefault(control_shape(words), dict(variants=set(), profiles=set()))
            entry['variants'].add(fixed_words(words))
            entry['profiles'].add(kind)
    return table


SHAPE_TABLE = build_table()
CONTEXT_ONLY = {(0x0806, 0x4822), (0x1008, 0x2424, 0x3467)}


def native_runs():
    """Programs whose packets tests/test_interp.py runs against native code, by run name."""
    import bmc_fdrv_fixture as fdrv_fixture
    from bmc_subset import assemble_fragment
    fdrv = [p for drive in fdrv_fixture.DRIVES for p in fdrv_fixture.programs(drive)[0]]
    output = fdrv_fixture.programs()[2]
    tail = assemble_fragment(dict(kind='dry_wet_tail', wet_addresses=[0x29, 0x2a], coefficient_slots=[0, 1, 2, 3]))
    allpass = assemble_fragment(dict(kind='allpass4', sources=[1, 3, 5, 7, 9, 11, 13], targets=[2, 4, 6, 8, 10, 12]))
    osc = assemble_fragment(dict(kind='osc_bias_wrap', sources=[1, 2, 0x7ff], targets=[3, 4, 5]))
    return {'fdrv-native-tick': fdrv + [output], 'line-tail-kernel': [tail], 'fetdrive-tail-kernel': [tail],
            'line-allpass-a-kernel': [allpass], 'line-allpass-b-kernel': [allpass], 'osc-native-check': [osc]}


def classify():
    """Assign evidence classes from the native runs (see module docstring)."""
    runs = native_runs()
    seen = {}
    for name, programs in runs.items():
        for program in programs:
            for _, words in packets(program):
                seen.setdefault(control_shape(words), set()).add(name)
    # Transfer rule: a pure-transfer shape whose header ran natively with only transfers,
    # and whose every load/store port ran natively, is exact by that rule.
    native_transfer_headers, native_ports = set(), set()
    for shape in seen:
        controls = shape[1:]
        for w in controls:
            if is_transfer(w):
                native_ports.add(w >> 12)
        if all(is_transfer(w) for w in controls):
            native_transfer_headers.add(shape[0])
    for shape, entry in SHAPE_TABLE.items():
        controls = shape[1:]
        if shape in CONTEXT_ONLY:
            entry['class'], entry['evidence'] = 'context', ['line_input_mix_store: cross-packet assignment']
        elif shape in seen:
            entry['class'], entry['evidence'] = 'exact', sorted(seen[shape])
        elif (all(is_transfer(w) for w in controls) and shape[0] in native_transfer_headers
              and all(w >> 12 in native_ports for w in controls)):
            entry['class'], entry['evidence'] = 'exact', ['transfer rule (header and ports ran natively)']
        else:
            entry['class'], entry['evidence'] = 'assumed', sorted(entry['profiles'])
    return SHAPE_TABLE


def evidence_counts():
    import collections
    return dict(collections.Counter(e['class'] for e in SHAPE_TABLE.values()))


# ---- arithmetic -----------------------------------------------------------------------

def arithmetic(word, header, pool, old, lit):
    """Return (destination port, value) for one non-transfer control word."""
    from fdrv_post_cubic_study import POST_SCALES
    from fdrv_resample_study import DRIVE_SCALES
    from line_shaping_study import quantize_native_reference
    from oscillator_phase_study import normalize_phase_sum
    fma = math.fma
    if word in (0x0ca4, 0x4da7, 0x0ca8, 0x4dab, 0x0c24, 0x4d27):
        d = 0 if word < 0x4000 else 4
        f = lit(word & 15)
        if word in (0x0ca4, 0x4da7):
            return d, fma(old(d + 2), f, old(d + 2)) + old(d)
        if word in (0x0ca8, 0x4dab):
            return d, fma(old(d + 2), f, -old(d)) + old(d + 1)
        return d, fma(old(d), f, old(d)) + old(d + 2)
    if word in (0x2420, 0x6523, 0x1426, 0x5529):
        d, s = (word >> 12) & 7, (word >> 6) & 7
        f = lit(word & 15)
        return d, old(s) * f if word in (0x2420, 0x6523) else fma(old(s), f, old(d))
    if word in (0x0c02, 0x4d06):
        d = 0 if word == 0x0c02 else 4
        return d, old(d) + old(d + 2)
    if word in (0x08c1, 0x48c5):
        d = 0 if word == 0x08c1 else 4
        return d, fma(old(d), old(3), old(d + 1))
    if word in (0x14a8, 0x55ab, 0x1464, 0x5567, 0x1424, 0x5527):
        d, s = (word >> 12) & 7, (word >> 6) & 7
        f = lit(word & 15)
        if header == 0x420a:
            return d, fma(old(s), f, old(d + 1))
        return d, old(s) * f if word in (0x14a8, 0x55ab, 0x1464, 0x5567) else fma(old(s), f, old(d))
    if word in (0x04a4, 0x45a7, 0x0468, 0x456b, 0x2466, 0x6569):
        d, s = (word >> 12) & 7, (word >> 6) & 7
        f = lit(word & 15, raw=True)
        return d, old(s) * f if header == 0x5f0a else fma(old(s), f, old(0 if d < 4 else 4))
    if word in (0x24a0, 0x65a3):
        d = 2 if word == 0x24a0 else 6
        return d, old(d) * POST_SCALES[lit(word & 15, key=True)]
    if word in (0x1428, 0x552b, 0x0424, 0x4527):
        d, s = (word >> 12) & 7, (word >> 6) & 7
        f = lit(word & 15)
        return d, old(s) * f if header == 0xb84e else fma(old(s), f, old(1 if d < 4 else 5))
    if word in (0x0426, 0x4529):
        d = 0 if word == 0x0426 else 4
        return d, old(d) * DRIVE_SCALES[lit(word & 15, key=True)]
    if word in SHORT_MUL:
        d, s, operand = (word >> 12) & 7, (word >> 6) & 7, word & 63
        if operand < 8:
            return d, old(s) * old(operand)
        if operand == 0x10:
            return d, old(s) * literal(pool[0].to_bytes(2, 'big'))
        raise UnknownShape(f'short-multiply operand {operand:#x}')
    if word == 0x5512 and pool == [0x0005, 0x2400]:
        return 5, fma(old(4), .25, old(5))
    if word == 0x5d50:
        return 5, old(5) + literal(pool[0].to_bytes(2, 'big'))
    if word == 0xdee5:
        return 5, normalize_phase_sum(old(5))
    if word in (0x2e92, 0x6f90):
        d = 2 if word == 0x2e92 else 6
        v = old(d)
        return d, literal(pool[(word & 15) // 2].to_bytes(2, 'big')) - (v if v >= 0 else -v)
    if word in (0x1c8b, 0x5d8f):
        d = 1 if word == 0x1c8b else 5
        s, y = old(d + 1), old(word & 7)   # Y = r3 (1c8b) / r7 (5d8f): the word's Y field
        if pool[:2] == [0x2001, 0x6005]:
            return d, fma(s, y, s) + old(d)
        if pool[:2] == [0x9000, 0xd004]:
            return d, fma(s, y, -old(d)) + old(d - 1)
    if word in (0x240b, 0x650b) and pool[:2] == [2, 6]:
        d, main = (2, 0) if word == 0x240b else (6, 4)
        return d, fma(old(main), old(3), old(d))
    if word in (0x08c2, 0x48c6, 0x49c6):
        d = 0 if word == 0x08c2 else 4
        return d, fma(old(d), old((word >> 6) & 7), old(d + 2))   # X = r3, but r7 in 49c6
    if word in (0x1c4b, 0x5d4f) and pool == [0x1002, 0x5006]:
        d = 1 if word == 0x1c4b else 5
        return d, fma(old(d), old(word & 7), old(d)) + old(d + 1)   # Y = r3 / r7 (5d4f)
    if word in (0x1c42, 0x5d46):
        d = 1 if word == 0x1c42 else 5
        return d, old(d) + old(d + 1)
    if word in (0x1bc1, 0x5bc5):
        d = 1 if word == 0x1bc1 else 5
        return d, fma(-old(d), old(7), old(d))
    if word in (0x09c1, 0x49c5):
        d = 0 if word == 0x09c1 else 4
        return d, fma(old(d), old(7), old(d + 1))
    if word in (0x044b, 0x454f) and pool[:2] == [0, 4]:
        d = 0 if word == 0x044b else 4
        return d, fma(old(d + 1), old(word & 7), old(d))   # Y = r3 / r7 (454f)
    if word == 0xfdd4:
        return 7, quantize_native_reference(old(7), shift_bits=4)['quantized']
    if word == 0x0812 and pool[:3] == [0x1500, 0x2800, 0x2800]:
        return 0, fma(old(0), 0.5, old(1) * 0.5)
    if word in (0x2812, 0x6912):
        d, current = (2, 0) if word == 0x2812 else (6, 4)
        return d, fma(old(current), .5, old(d) * .5)
    if word in (0x8ed8, 0xaeda, 0xcedc, 0xeede):
        d = (word >> 12) & 7
        v = old(d)
        return d, -1.0 if v < -1 else min(v, 1.0)
    if word in (0x080b, 0x490b, 0x0e0b) and pool:
        form = word, pool[0]
        if form == (0x080b, 0x13c0):      # native: fmul W*wet; fmadd L*dry + that
            return 0, fma(old(0), old(3), old(1) * old(7))
        if form == (0x490b, 0x53c0):
            return 4, fma(old(4), old(3), old(5) * old(7))
        if form == (0x0e0b, 0x22c1):      # native: fmul b*k; fmsub that - x*k; fadd a + that
            return 0, old(1) + fma(-old(0), old(3), old(2) * old(3))
        if form == (0x0e0b, 0x12c2):
            return 0, old(2) + fma(-old(0), old(3), old(1) * old(3))
    raise UnknownShape(f'control word {word:04x} has no semantics under header {header:04x} with pool {pool}')


FIELDS = False  # True: run() executes through bmc_isa (EXACT variants only)


def run(program, memory, *, allow_assumed=False, literals=None, ports=None, trace=None):
    """Execute logical program bytes once. `literals`: {absolute byte offset: value} overrides
    (the repo's native-literal policy). Returns the final ports."""
    if not isinstance(program, bytes):
        raise ValueError('program must be logical bytes')
    if FIELDS:   # the field-level decoder in place of the shape table (tests/test_bmc_isa.py)
        import bmc_isa
        return bmc_isa.run(program, memory, ports=ports, literals=literals, trace=trace)
    if not SHAPE_TABLE or 'class' not in next(iter(SHAPE_TABLE.values())):
        classify()
    literals = literals or {}
    ports = list(ports) if ports is not None else [None] * 8
    saved = {}
    for offset, words in packets(program):
        header = words[0]
        if header < 32:
            raise UnknownShape(f'compact packet {header:04x} at {offset:#x}')
        shape = control_shape(words)
        entry = SHAPE_TABLE.get(shape)
        if entry is None:
            raise UnknownShape(f'unknown packet shape {" ".join(f"{w:04x}" for w in shape)} at {offset:#x}')
        if fixed_words(words) not in entry['variants']:
            raise UnknownShape(f'shape {" ".join(f"{w:04x}" for w in shape)} at {offset:#x}: extension '
                               'operands differ from every checked occurrence')
        if entry['class'] == 'context':
            raise UnknownShape(f'shape {shape[0]:04x} at {offset:#x} is a cross-packet assignment; not executable alone')
        if entry['class'] == 'assumed' and not allow_assumed:
            raise UnknownShape(f'shape {" ".join(f"{w:04x}" for w in shape)} at {offset:#x} is only assumed '
                               f'(from {", ".join(entry["evidence"])}); pass allow_assumed=True')
        count = command_count(header)
        controls, pool = words[1:1 + count], words[1 + count:]
        raw = b''.join(w.to_bytes(2, 'big') for w in pool)
        base = offset + 2 * (1 + count)

        def lit(index, key=False, *, raw=False):
            if key:
                return bytes(raw_bytes[index:index + 3]).hex()
            if not raw and base + index in literals:
                return literals[base + index]
            return literal(raw_bytes[index:index + 3])
        raw_bytes = raw
        old, nxt, writes = ports.copy(), ports.copy(), []

        def get(index):
            if old[index] is None:
                raise ValueError(f'uninitialized port {index} at packet {offset:#x}')
            return old[index]
        for word in controls:
            if is_transfer(word):
                port, address = word >> 12, pool[(word & 15) // 2]
                if port < 8:
                    nxt[port] = float(memory.load(address))
                else:
                    writes.append((address, get(port - 8)))
                continue
            if word in (0xaf60, 0xef60):
                d = 2 if word == 0xaf60 else 6
                if d in saved:
                    raise ValueError('nested auxiliary save')
                saved[d] = get(d)
                continue
            if word in (0xaf61, 0xef61):
                d = 2 if word == 0xaf61 else 6
                if d not in saved:
                    raise ValueError('auxiliary restore without save')
                nxt[d] = saved.pop(d)
                continue
            d, value = arithmetic(word, header, pool, get, lit)
            nxt[d] = _finite(float(value), f'packet {offset:#x}')
        for address, value in writes:
            memory.store(address, value)
        if trace is not None:
            trace.append(dict(offset=offset, header=header, before=old, after=nxt.copy(), writes=dict(writes)))
        ports = nxt
    if saved:
        raise ValueError('unbalanced auxiliary save at program end')
    return ports


class DictMemory:
    """data/io/coefficient dictionaries in the shape of bmc_emulator.execute_fragment's API."""

    def __init__(self, data, coefficients, io):
        self.data, self.coefficients, self.io = dict(data), dict(coefficients), dict(io or {})

    def load(self, address):
        tag = address >> 12
        if tag == 0 and address in self.data:
            return self.data[address]
        if tag == 2 and address in self.io:
            return self.io[address]
        if tag == 0xc and (address & 0xfff) in self.coefficients:
            return f32(self.coefficients[address & 0xfff])
        raise ValueError(f'missing value at {address:#06x}')

    def store(self, address, value):
        if address >> 12 == 0:
            self.data[address] = value
        elif address >> 12 == 2:
            self.io[address] = value
        else:
            raise ValueError(f'unsupported store address {address:#06x}')


def execute_fragment(program, data, coefficients, io=None, *, native_literals=None, allow_assumed=True):
    """Drop-in for bmc_emulator.execute_fragment (same result layout), shape-gated."""
    literals = {}
    if native_literals is not None:
        from bmc_subset import disassemble_fragment
        fields = {'resample_drive_pair': (32, 56, 72), 'cascaded_history_pair': (32, 56, 72, 92, 116, 140),
                  'fdrv_output_pair': ((38, 114), 66, 78, 98, 148)}
        kind = disassemble_fragment(program)['kind']
        for locations, value in zip(fields[kind], native_literals, strict=True):
            for field in locations if isinstance(locations, tuple) else (locations,):
                literals[field] = literals[field + 3] = float(value)
    memory = DictMemory(data, coefficients, io)
    trace = []
    ports = run(program, memory, allow_assumed=allow_assumed, literals=literals, trace=trace)
    return dict(ports=ports, data=memory.data, trace=trace)


classify()
