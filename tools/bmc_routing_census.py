"""Lexical census of the per-sample memory traffic of the plug-in's DSP4/DSP5
routing callbacks (the native ports of the routing base programs).

Read-only. A linear register-provenance pass over the straight-line code: it
follows `core -> memory object -> array/origin` loads and `mov #imm; sub origin;
and #mask` index forms into indexed double loads/stores. It does not follow
branches (all paths are scanned in address order) and it resets caller-saved
registers at calls, so it can miss accesses but does not invent a ring for an
access it reports. Output: per memory, the logical cell indices read and
written, the Mxm calls, and the indirect calls (effect slots).

  python -I routing_census.py            # prints JSON
"""
import collections
import json
import re
import sys

import bmc_survey as survey  # noqa: F401  (sets BMC_CORPUS_DIR and sys.path)
import lib

CORE_MEMORY = {0x10: 'tag0', 0x18: 'tag2', 0x20: 'dram', 0x28: 'drm'}
MXM = {0x2a860: 'WrMixSide', 0x2a878: 'RdOutSide', 0x2a808: 'RdMixSide', 0x2a890: 'WrOutSide',
       0x2a848: 'RdFbkSide'}


def _reg(name):
    m = re.fullmatch(r'[xw](\d+)', name)
    return int(m.group(1)) if m else None


def census(entry):
    start, end = lib.func(entry)
    regs = {0: ('self',)}
    out = dict(reads=collections.defaultdict(set), writes=collections.defaultdict(set),
               mxm=[], indirect_calls=[], direct_calls=collections.Counter())
    exports = lib.load_exports()
    names = {v: k for k, v in exports.items()}
    for ins in lib.md().disasm(lib.Z[start:end], start):
        m, ops = ins.mnemonic, [o.strip() for o in ins.op_str.split(',')]
        dst = _reg(ops[0]) if ops and ops[0][:1] in 'xw' else None
        mem = re.search(r'\[(x\d+|sp)(?:, #(0x[0-9a-f]+|\d+))?\]', ins.op_str)
        idx = re.search(r'\[(x\d+), ([xw]\d+)(?:, (?:uxtw|lsl) #3)?\]', ins.op_str)
        if m in ('bl', 'blr', 'br', 'b') and m != 'b':
            if m == 'bl':
                target = int(ops[0][1:], 16)
                out['direct_calls'][names.get(target, hex(target))] += 1
                if target in MXM:
                    channel = regs.get(1)
                    out['mxm'].append(dict(pc=hex(ins.address), call=MXM[target],
                                           index=channel[1] if channel and channel[0] == 'const' else None))
            else:
                src = regs.get(_reg(ops[0]))
                out['indirect_calls'].append(dict(pc=hex(ins.address), target=str(src)))
            for r in range(19):
                regs.pop(r, None)
            continue
        if m == 'ldr' and mem and not idx and dst is not None and ops[0][0] in 'xw':
            base = regs.get(_reg(mem.group(1))) if mem.group(1) != 'sp' else None
            off = int(mem.group(2), 0) if mem.group(2) else 0
            value = None
            if base == ('self',) and off == 8:
                value = ('wrap8',)
            elif base == ('wrap8',) and off == 0x18:
                value = ('core',)
            elif base == ('core',) and off in CORE_MEMORY:
                value = ('mem', CORE_MEMORY[off])
            elif base and base[0] == 'mem' and off == 0x18:
                value = ('array', base[1])
            elif base and base[0] == 'mem' and off == 0x20:
                value = ('origin', base[1]) if base[1] != 'drm' else ('array2', 'drm')
            elif base == ('self',):
                value = ('field', off)
            elif base and base[0] == 'field' and off == 0:
                value = ('vtable', base[1])
            elif base and base[0] == 'vtable':
                value = ('method', base[1], off)
            regs[dst] = value
            continue
        if m in ('ldr', 'str') and idx and ops[0][0] == 'd':
            base, index = regs.get(_reg(idx.group(1))), regs.get(_reg(idx.group(2)))
            if base and base[0] == 'array' and index and index[0] == 'idx' and index[2] == base[1]:
                (out['reads'] if m == 'ldr' else out['writes'])[base[1]].add(index[1])
            continue
        if m == 'add' and dst is not None and len(ops) >= 3 and ops[0][0] == 'x':
            a, b = regs.get(_reg(ops[1])), regs.get(_reg(ops[2]))
            regs[dst] = (('ptr', a[1], b[1]) if a and a[0] == 'array' and b and b[0] == 'idx'
                         and b[2] == a[1] and ins.op_str.endswith('#3') else None)
            continue
        if m in ('ldr', 'str') and mem and ops[0][0] == 'd' and not idx:
            base = regs.get(_reg(mem.group(1))) if mem.group(1) != 'sp' else None
            off = int(mem.group(2), 0) if mem.group(2) else 0
            if base and base[0] == 'ptr' and off == 0:
                (out['reads'] if m == 'ldr' else out['writes'])[base[1]].add(base[2])
                continue
            if base and base[0] == 'array' and base[1] == 'drm' and off % 8 == 0:
                (out['reads'] if m == 'ldr' else out['writes'])['drm'].add(off // 8)
            continue
        if m == 'mov' and dst is not None and ops[1].startswith('#'):
            regs[dst] = ('const', int(ops[1][1:], 0))
            continue
        if m == 'mov' and dst is not None and _reg(ops[1]) is not None and ops[1][0] == ops[0][0]:
            regs[dst] = regs.get(_reg(ops[1]))
            continue
        if m == 'ldp' and mem and ops[0][0] == 'x' and ops[1][0] == 'x':
            base = regs.get(_reg(mem.group(1))) if mem.group(1) != 'sp' else None
            off = int(mem.group(2), 0) if mem.group(2) else 0
            for k, name in enumerate(ops[:2]):
                regs[_reg(name)] = ('field', off + 8 * k) if base == ('self',) else None
            continue
        if m == 'sub' and dst is not None and len(ops) == 3:
            a, b = regs.get(_reg(ops[1])), regs.get(_reg(ops[2]))
            regs[dst] = (('rel', a[1], b[1]) if a and a[0] == 'const' and b and b[0] == 'origin' else None)
            continue
        if m == 'and' and dst is not None and len(ops) == 3:
            a = regs.get(_reg(ops[1]))
            regs[dst] = (('idx', a[1], a[2]) if a and a[0] == 'rel' and ops[2] in ('#0x7ff', '#0x3fffff') else None)
            continue
        if dst is not None and m not in ('str', 'stp', 'stur', 'cmp', 'fcmp', 'tst', 'cbz', 'cbnz', 'tbz', 'tbnz'):
            regs.pop(dst, None)
            if m == 'ldp' and len(ops) > 1 and _reg(ops[1]) is not None:
                regs.pop(_reg(ops[1]), None)
    return dict(function=hex(start), end=hex(end),
                reads={k: sorted(map(hex, v)) for k, v in out['reads'].items()},
                writes={k: sorted(map(hex, v)) for k, v in out['writes'].items()},
                mxm=out['mxm'], indirect_calls=len(out['indirect_calls']),
                direct_calls=dict(out['direct_calls']))


def main():
    exports = lib.load_exports()
    result = {}
    for name in ('CSimDSP4Routing::VSubProc(double const**, double**)',
                 'CSimDSP5Routing::VSubProc(double const**, double**)'):
        result[name] = census(exports[name])
    print(json.dumps(result, indent=1))
    return result


if __name__ == '__main__':
    sys.exit(main() and 0)
