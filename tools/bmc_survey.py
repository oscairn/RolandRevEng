"""BMC emulator status survey: corpus coverage of the exact profiles, and the
evidence on whether Roland's software interprets BMC programs. Read-only: it
reads local/ files, executes nothing from them and writes only out/survey.json.

Run: .venv/bin/python -I notes/bmc-emu/survey.py   (see README.md)
"""
import collections
import json
import os
from pathlib import Path
import re
import struct
import sys

SRC = Path(__file__).resolve().parents[1]
HERE = SRC / 'evidence' / 'bmc-emu'  # generated output (out/) stays in the ignored evidence/
(HERE / 'out').mkdir(parents=True, exist_ok=True)
os.environ.setdefault('BMC_CORPUS_DIR', str(SRC / 'local'))
sys.path.insert(0, str(SRC / 'tools'))

import lib  # noqa: E402
from analyze import core_lists  # noqa: E402
from bmc_dsp import command_count, packets, swap_words  # noqa: E402
from bmc_subset import disassemble_fragment  # noqa: E402
from core1 import Core1  # noqa: E402

PROFILE_LENGTHS = {10, 38, 52, 60, 80, 82, 84, 86, 110, 122, 126, 164, 184, 188, 194, 202, 216, 226}
NAMED = {  # (image, source address) -> name; addresses from the program lists
    ('b0c1a.bin', 0x610849d0): 'bmc0 DSP0 boot', ('b0c1a.bin', 0x61085ee4): 'bmc0 DSP2 boot',
    ('b0c1a.bin', 0x61086bfc): 'bmc0 MDSP boot', ('b0c1a.bin', 0x610a5614): 'bmc0 DSP4 table-2 (13,750 B)',
    ('b0c1a.bin', 0x610ad6f0): 'bmc0 DSP5 table-2 (13,678 B)',
    ('b1c1a.bin', 0x61083ea0): 'bmc1 DSP0 boot', ('b1c1a.bin', 0x61085cc8): 'bmc1 DSP1 boot',
    ('b1c1a.bin', 0x6108792c): 'bmc1 DSP2 boot', ('b1c1a.bin', 0x6108870c): 'bmc1 DSP3 boot',
    ('b1c1a.bin', 0x610894c8): 'bmc1 MDSP boot', ('b1c1a.bin', 0x610aa424): 'bmc1 DSP5 (22,528 B)',
}


def emulator_words():
    """Control words that tools/bmc_emulator.py names in a `word in (...)`/`word == ...` test."""
    text = (SRC / 'tools' / 'bmc_emulator.py').read_text()
    words = set()
    for group in re.findall(r'\bword\s+(?:in\s*\(([^)]*)\)|==\s*(0x[0-9a-fA-F]{4}))', text):
        words.update(int(h, 16) for h in re.findall(r'0x([0-9a-fA-F]{4})\b', ''.join(group)))
    return words  # pool/extension values in `and pool == [...]` are not included


def corpus():
    """Every nonempty render segment the repo's analyze.py counts (61,334 packets)."""
    programs = []
    inventory = json.loads((lib.BASE / 'zenology_inventory.json').read_text())
    for offset, kind, packed, segments in inventory['lists']:
        if kind:
            continue
        for base, length, capacity, source in segments:
            if length:
                stream = swap_words(lib.Z[source:source + ((length + 3) & ~3)])[:length]
                programs.append(dict(image='zen_arm64', dsp=packed & 255, base=base, length=length,
                                     address=source, stream=stream))
    for name in ('b0c1a.bin', 'b1c1a.bin'):
        core = Core1(lib.BASE / name)
        for row in core_lists(core):
            for base, length, capacity, offset in row['segments']:
                if length:
                    stream = swap_words(core.data[offset:offset + ((length + 3) & ~3)])[:length]
                    programs.append(dict(image=name, dsp=row['dsp'], base=base, length=length,
                                         address=core.address(offset), stream=stream))
    return programs


def profile_windows(stream, decoded):
    """Packet-aligned windows that bmc_subset.disassemble_fragment admits exactly."""
    hits, n = [], len(decoded)
    ends = [o + 2 * len(w) for o, w in decoded]
    for i in range(n):
        for j in range(i, n):
            size = ends[j] - decoded[i][0]
            if size > 226:
                break
            if size in PROFILE_LENGTHS:
                try:
                    spec = disassemble_fragment(stream[decoded[i][0]:ends[j]])
                except (ValueError, IndexError, KeyError, TypeError):
                    continue
                hits.append((i, j, spec['kind']))
    return hits


def control_shape(words):
    """Header plus control words; pool words (addresses, literals) are ignored."""
    return tuple(words[:1 + (command_count(words[0]) if words[0] >= 32 else 0)])


def profile_shapes():
    """Packet control-shape sequences of every profile, from the repo's example specs."""
    from bmc_subset import assemble_fragment
    specs = [json.loads(p.read_text()) for p in sorted((SRC / 'examples').glob('*.json'))]
    specs = [s for s in specs if isinstance(s, dict)]
    specs += [dict(kind='stereo_input', input_addresses=[0x2016, 0x2017]),
              dict(kind='line_input_mix_store', input_addresses=[0x2016, 0x2017]),
              dict(kind='dry_wet_tail_with_scratch', wet_addresses=[1, 2], coefficient_slots=[1, 2, 3, 4],
                   scratch_addresses=[5, 6])]
    return {s['kind'] + str(i): [control_shape(w) for _, w in packets(assemble_fragment(s))]
            for i, s in enumerate(specs)}


def shape_runs(decoded, shapes, minimum):
    """Packets inside a run of >= minimum consecutive packets whose control shapes
    equal a contiguous run of some profile. Operands are not checked: an upper bound."""
    seq = [control_shape(w) for _, w in decoded]
    covered = set()
    for i in range(len(seq)):
        for prof in shapes.values():
            for k in range(len(prof)):
                n = 0
                while i + n < len(seq) and k + n < len(prof) and seq[i + n] == prof[k + n]:
                    n += 1
                if n >= minimum:
                    covered.update(range(i, i + n))
    return covered


def classify(programs, known):
    totals = collections.Counter()
    words, headers, kinds = collections.Counter(), collections.Counter(), collections.Counter()
    status = {}
    named = {}
    shapes = profile_shapes()
    for p in programs:
        decoded = packets(p['stream'])
        covered = set()
        for i, j, kind in profile_windows(p['stream'], decoded):
            covered.update(range(i, j + 1))
            kinds[kind] += 1
        c = collections.Counter(packets=len(decoded))
        for minimum in (3, 5):
            c[f'packets_in_profile_shape_run_ge{minimum}'] += len(shape_runs(decoded, shapes, minimum) | covered)
        for index, (_, w) in enumerate(decoded):
            count = command_count(w[0]) if w[0] >= 32 else 0
            controls, pool = w[1:1 + count], w[1 + count:]
            headers[w[0]] += 1
            c['pool_words'] += len(pool)
            c['control_words'] += len(controls)
            if index in covered:
                c['packets_in_profile'] += 1
                c['controls_in_profile'] += len(controls)
                continue
            if w[0] < 32:
                c['compact_packets'] += 1  # 0001 / 001f: NOP forms
            for word in controls:
                words[word] += 1
                if word & 0xff0 == 0xfe0 and not word & 1:
                    c['controls_transfer_form'] += 1
                elif word in known:
                    c['controls_emulator_word_outside_profile'] += 1
                else:
                    c['controls_unknown'] += 1
        totals.update(c)
        totals[f'packets_{p["image"]}'] += len(decoded)
        key = (p['image'], p['address'])
        if key in NAMED and NAMED[key] not in named:
            named[NAMED[key]] = dict(dsp=p['dsp'], base=hex(p['base']), length=p['length'], **c)
    for word in words:
        status[word] = ('transfer form' if word & 0xff0 == 0xfe0 and not word & 1
                        else 'emulator word (context-bound)' if word in known else 'unknown')
    return totals, words, headers, kinds, status, named


def text_refs_into(ranges):
    """ADRP+ADD / ADRP+LDR/STR targets in __text that land inside any range."""
    starts = sorted(ranges)
    import bisect

    def inside(t):
        k = bisect.bisect_right(starts, t) - 1
        return k >= 0 and t < starts[k] + ranges[starts[k]]
    z, lo, hi = lib.Z, 0x5000, 0x5000 + 0x6d2d68
    hits = []
    for pc in range(lo, hi, 4):
        ins = struct.unpack_from('<I', z, pc)[0]
        if ins & 0x9f000000 != 0x90000000:
            continue
        rd = ins & 31
        imm = (((ins >> 5) & 0x7ffff) << 2) | ((ins >> 29) & 3)
        imm = (imm - (1 << 21) if imm & (1 << 20) else imm) << 12
        page = (pc & ~0xfff) + imm
        for q in range(pc + 4, min(pc + 36, hi), 4):
            nxt = struct.unpack_from('<I', z, q)[0]
            rn = (nxt >> 5) & 31
            if nxt & 0xff800000 == 0x91000000 and rn == rd:
                target = page + (((nxt >> 10) & 0xfff) << (12 * ((nxt >> 22) & 1)))
            elif nxt & 0x3b000000 == 0x39000000 and rn == rd:
                scale = 4 if nxt >> 26 & 1 and nxt >> 23 & 1 else nxt >> 30  # SIMD q is 16 bytes
                target = page + (((nxt >> 10) & 0xfff) << scale)
            else:
                continue
            if inside(target):
                hits.append((pc, target))
            break
    return hits


def interpreter_evidence(programs):
    z = lib.Z
    ex = lib.load_exports()
    names = {}
    for k, v in ex.items():
        names.setdefault(v, k)
    vt = ex['vtable for CSimDspMgr'] + 0x10
    slots = {}
    for slot in (0x30, 0x50, 0x58, 0x148):
        target = struct.unpack_from('<Q', z, vt + slot)[0]
        slots[hex(slot)] = dict(target=hex(target), first_insn=z[target:target + 4].hex(),
                                is_ret=z[target:target + 4] == bytes.fromhex('c0035fd6'))
    label = ex['CSimDspMgr::ChangeDspLabelAdrs(LabelSym const*, unsigned int)']
    # ChangeDspLabelAdrs(LabelSym, uint): two assertion branches, else RET.
    label_body = [i.mnemonic for i in lib.md().disasm(z[label:label + 0x34], label)]
    vsub = sorted(n for n in ex if re.fullmatch(r'SIM_\w+::VSubProc\(double const\*\*, double\*\*\)', n))
    core_methods = sorted(n for n in ex if n.startswith(('CSimDSP4_Core::', 'CSimDSP5_Core::', 'CSimDspMgr::')))
    suspicious = [n for n in core_methods if re.search(r'Prog|Decode|Interp|Fetch|Exec|Step|Instr|Opcode', n)]
    zen = [p for p in programs if p['image'] == 'zen_arm64']
    ranges = {p['address']: p['length'] for p in zen}
    refs = text_refs_into(ranges)
    # Who takes the program-list records: the virtual slot of the next call after each reference.
    inventory = json.loads((lib.BASE / 'zenology_inventory.json').read_text())
    list_refs = text_refs_into({item[0]: 16 for item in inventory['lists']})
    list_slots = collections.Counter()
    for pc, _ in list_refs:
        slot = None
        for ins in lib.md().disasm(z[pc - 16:pc + 40], pc - 16):
            m = re.fullmatch(r'x\d+, \[x8, #(0x[0-9a-f]+)\]', ins.op_str)
            if ins.mnemonic == 'ldr' and m:
                slot = m.group(1)
            if ins.address > pc and ins.mnemonic in ('blr', 'bl', 'br', 'b'):
                list_slots[f'{ins.mnemonic} via mgr slot {slot}' if ins.mnemonic in ('blr', 'br') else ins.mnemonic] += 1
                break
    # Firmware programs that the plug-in carries byte for byte (stored form).
    fw = {}
    for p in programs:
        if p['image'] != 'zen_arm64' and p['length'] >= 64:
            stored = swap_words(p['stream'] + bytes(-len(p['stream']) % 4))[:p['length']]
            fw.setdefault(stored, []).append(p)
    present = {s: ps for s, ps in fw.items() if z.find(s) >= 0}

    def shape(stream):  # headers and control words only; pool words carry relocated operands
        rows = []
        for _, w in packets(stream):
            rows.append(tuple(w[:1 + (command_count(w[0]) if w[0] >= 32 else 0)]))
        return tuple(rows)
    zen_shapes = {shape(p['stream']) for p in zen}
    fw_shapes = {}
    for p in programs:
        if p['image'] != 'zen_arm64':
            fw_shapes.setdefault(shape(p['stream']), []).append(p)
    shared_shapes = [s for s in fw_shapes if s in zen_shapes]
    named_present = {NAMED[(p['image'], p['address'])]: any(p in ps for ps in present.values())
                     for ps in fw.values() for p in ps if (p['image'], p['address']) in NAMED}
    return dict(
        csimdspmgr_vtable_slots=slots,
        change_label_adrs_mnemonics=label_body,
        sim_vsubproc_count=len(vsub),
        core_methods_named_like_interpreter=suspicious,
        zen_program_streams=len(zen), zen_program_bytes=sum(ranges.values()),
        program_list_refs=len(list_refs), program_list_consumers=dict(list_slots),
        text_refs_into_program_bytes=[(hex(a), hex(t), names.get(lib.func(a)[0], '?')) for a, t in refs],
        firmware_distinct_streams_ge64=len(fw), firmware_streams_present_in_plugin=len(present),
        named_firmware_programs_present_in_plugin=named_present,
        firmware_distinct_control_shapes=len(fw_shapes),
        firmware_control_shapes_also_in_plugin=len(shared_shapes),
        firmware_segments_with_plugin_shape=sum(len(fw_shapes[s]) for s in shared_shapes),
        firmware_packets_with_plugin_shape=sum(len(s) * len(fw_shapes[s]) for s in shared_shapes),
        named_programs_with_plugin_shape={NAMED[(p['image'], p['address'])]: True
                                          for s in shared_shapes for p in fw_shapes[s]
                                          if (p['image'], p['address']) in NAMED},
    )


def main():
    programs = corpus()
    known = emulator_words()
    totals, words, headers, kinds, status, named = classify(programs, known)
    distinct = len({p['stream'] for p in programs})
    ordered = words.most_common()
    occurrences = sum(words.values())
    cumulative, running = {}, 0
    for rank, (_, count) in enumerate(ordered, 1):
        running += count
        for share in (0.5, 0.9, 0.99):
            if share not in cumulative and running >= share * occurrences:
                cumulative[share] = rank
    by_status = collections.Counter()
    by_status_distinct = collections.Counter()
    for word, count in ordered:
        by_status[status[word]] += count
        by_status_distinct[status[word]] += 1
    evidence = interpreter_evidence(programs)
    result = dict(
        segments=len(programs), distinct_streams=distinct, emulator_word_count=len(known),
        totals=dict(totals), profile_window_kinds=dict(kinds), named_programs=named,
        distinct_control_words_outside_profiles=len(words), distinct_headers=len(headers),
        control_occurrences_outside_profiles=occurrences,
        words_by_status_occurrences=dict(by_status), words_by_status_distinct=dict(by_status_distinct),
        distinct_words_covering={str(k): v for k, v in cumulative.items()},
        top_control_words=[(f'{w:04x}', c, status[w]) for w, c in ordered[:40]],
        top_headers=[(f'{h:04x}', c) for h, c in headers.most_common(20)],
        interpreter_evidence=evidence)
    out = HERE / 'out'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'survey.json').write_text(json.dumps(result, indent=1) + '\n')
    brief = {k: v for k, v in result.items() if k not in ('top_control_words', 'top_headers', 'named_programs')}
    print(json.dumps(brief, indent=1))
    for name, row in named.items():
        print(name, row)
    print('top control words:', result['top_control_words'][:25])


if __name__ == '__main__':
    main()
