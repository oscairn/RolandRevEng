"""Execute a window of Roland's native floating-point code on chosen inputs.

The window's floating-point data-processing instructions are copied byte for byte from
the pinned image. Only the memory plumbing is replaced: every FP load (ldr/ldp of a d or
s register) becomes a load from the caller's input array, in program order; every FP
store becomes a store to the output array, in program order; integer instructions
(address arithmetic, pointer loads) are dropped. The arithmetic that runs is therefore
Roland's, on the values the caller says those loads would have returned.

A window is refused if it contains a branch, a call, a conversion to or from an integer
register, or any instruction this rewriter does not classify.
"""
import ctypes
import struct

import bmc_survey as survey  # noqa: F401
import lib
from native_callback_fixture import executable_mapping

FP_ARITH = {'fmul', 'fmadd', 'fmsub', 'fnmadd', 'fnmsub', 'fadd', 'fsub', 'fneg', 'fabs', 'fnmul',
            'fdiv', 'fsqrt', 'fmin', 'fmax', 'fminnm', 'fmaxnm', 'fcmp', 'fcsel', 'fcvt'}
INTEGER = {'add', 'sub', 'and', 'orr', 'mov', 'movk', 'movz', 'lsl', 'lsr', 'ubfiz', 'sxtw', 'madd',
           'csel', 'csinc', 'cmp'}
RET = 0xd65f03c0


def _ldr_d(rt, slot):    # LDR Dt, [X0, #8*slot]
    return 0xfd400000 | (slot << 10) | (0 << 5) | rt


def _ldr_s(rt, slot):    # LDR St, [X0, #8*slot] (imm12 counts 4-byte units)
    return 0xbd400000 | ((2 * slot) << 10) | (0 << 5) | rt


def _str_d(rt, slot):    # STR Dt, [X1, #8*slot]
    return 0xfd000000 | (slot << 10) | (1 << 5) | rt


def rewrite(start, end):
    """Return (code, loads, stores): loads/stores list (pc, register, width) in order."""
    words, loads, stores = [], [], []
    for ins in lib.md().disasm(lib.Z[start:end], start):
        ops = [o.strip() for o in ins.op_str.split(',')]
        word = struct.unpack_from('<I', lib.Z, ins.address)[0]
        m = ins.mnemonic
        regs = [o for o in ops if o[:1] in 'ds' and o[1:].isdigit()]
        if m in ('ldr', 'ldur') and regs and ops[0] in regs:
            rt = int(ops[0][1:])
            words.append((_ldr_d if ops[0][0] == 'd' else _ldr_s)(rt, len(loads)))
            loads.append((ins.address, ops[0]))
        elif m == 'ldp' and len(regs) == 2:
            for r in regs:
                words.append((_ldr_d if r[0] == 'd' else _ldr_s)(int(r[1:]), len(loads)))
                loads.append((ins.address, r))
        elif m in ('str', 'stur') and regs and ops[0] in regs:
            if ops[0][0] != 'd':
                raise ValueError(f'single-precision store at {ins.address:#x}')
            words.append(_str_d(int(ops[0][1:]), len(stores)))
            stores.append((ins.address, ops[0]))
        elif m == 'stp' and len(regs) == 2:
            for r in regs:
                words.append(_str_d(int(r[1:]), len(stores)))
                stores.append((ins.address, r))
        elif m in FP_ARITH or (m == 'fmov' and all(o[:1] in 'd#' for o in ops)):
            words.append(word)
        elif m in INTEGER or (m in ('ldr', 'ldp', 'str') and not regs):
            continue
        else:
            raise ValueError(f'unclassified instruction {m} {ins.op_str} at {ins.address:#x}')
    if len(loads) > 500 or len(stores) > 500:
        raise ValueError('window too large')
    return b''.join(struct.pack('<I', w) for w in words + [RET]), loads, stores


class Kernel:
    def __init__(self, start, end):
        self.code, self.loads, self.stores = rewrite(start, end)

    def __call__(self, inputs_batch):
        """Run once per input vector. Single-precision loads take float32 values."""
        results = []
        with executable_mapping(self.code) as address:
            call = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p)(address)
            for inputs in inputs_batch:
                if len(inputs) != len(self.loads):
                    raise ValueError(f'expected {len(self.loads)} inputs')
                raw = bytearray(8 * len(inputs))
                for k, ((_, reg), value) in enumerate(zip(self.loads, inputs)):
                    if reg[0] == 'd':
                        struct.pack_into('<d', raw, 8 * k, value)
                    else:
                        struct.pack_into('<f', raw, 8 * k, value)
                src = ctypes.create_string_buffer(bytes(raw), max(8, len(raw)))
                dst = ctypes.create_string_buffer(max(8, 8 * len(self.stores)))
                call(ctypes.addressof(src), ctypes.addressof(dst))
                results.append(list(struct.unpack_from(f'<{len(self.stores)}d', dst.raw)))
        return results
