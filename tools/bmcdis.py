"""Static BMC render-program disassembler and knowledge-coverage report.

Every packet is split, every control word and pool word gets a role, and every
role that the research has not established is printed as unknown. Nothing here
assigns new semantics: it joins what the repo's tools already establish
(bmc_dsp packet grammar, header_study operand layouts, indexed transfers,
bmc_subset exact profiles, bmc_emulator control words) and shows where each
program stands. Read-only; no device, no plug-in code is executed.

  python -I bmcdis.py list <image> <hex address>      # one program from the corpus
  python -I bmcdis.py file <path> [--stored]          # a raw program file
  python -I bmcdis.py coverage [--json out.json]      # tiers over all 588 segments
"""
import argparse
import collections
import json
import sys

import bmc_survey as survey  # sets BMC_CORPUS_DIR and sys.path for the repo tools
from bmc_dsp import command_count, literal, packets, swap_words
import header_study

TIERS = ('profile', 'shape', 'layout', 'structure')
TIER_TEXT = {
    'profile': 'inside an exact profile window: the emulator executes it',
    'shape': 'same header+controls as a packet of an exact profile; semantics assumed, context unchecked',
    'layout': 'operand fields located (header_study.layout); operation unknown',
    'structure': 'packet boundaries and control/pool split only',
}


def _family(header):
    try:
        return header_study.families(header)
    except header_study.UnsupportedLayout:
        return None


def _layout(words):
    try:
        return header_study.layout(words)
    except ValueError:  # UnsupportedLayout is a ValueError too
        return None


def control_role(word, family, known):
    """Role of one control word given its header family slot (None = unresolved)."""
    fe0 = word & 0xff0 == 0xfe0 and not word & 1
    if family == 4:
        if fe0:
            return dict(kind='transfer', port=word >> 12, pool_byte=word & 15)
        return dict(kind='transfer-slot', note='not FE0..FEE form; unknown')
    if family in (0, 1):
        code = word & 63
        width = header_study.LITERAL_WIDTH[code >> 4]
        ref = f'r{code & 15}' if not width else f'lit{width}@pool+{code & 15}'
        role = dict(kind='alu-long' if family == 0 else 'alu-short', ref=ref,
                    op_field=f'{word >> 6:03x}', op='unknown')
        if word in header_study.SPECIAL_SHORT | header_study.UNPROVEN_SHORT:
            role['ref'] = 'unknown (special operand syntax)'
        if word in known:
            role['op'] = 'emulator word (meaning bound to its profile context)'
        return role
    if family is not None:
        return dict(kind=f'misc-family-{family}', op='unknown')
    if fe0:  # 6fe4-style words: transfer or 24-bit literal reference, header decides
        return dict(kind='fe0-form', note='transfer or literal reference; header family unresolved')
    return dict(kind='unknown', op='unknown',
                note='emulator word, context-bound' if word in known else None)


def disassemble(stream, known=None, shapes=None):
    """One record per packet. `known`: emulator words; `shapes`: profile packet shapes."""
    known = survey.emulator_words() if known is None else known
    shapes = (set(s for v in survey.profile_shapes().values() for s in v)
              if shapes is None else shapes)
    decoded = packets(stream)
    windows = {}
    for i, j, kind in survey.profile_windows(stream, decoded):
        for index in range(i, j + 1):
            windows.setdefault(index, kind)
    rows = []
    for index, (offset, words) in enumerate(decoded):
        header = words[0]
        count = command_count(header) if header >= 32 else 0
        families = _family(header)
        lay = _layout(words)
        controls = []
        for slot, word in enumerate(words[1:1 + count]):
            fam = families[slot] if families and slot < len(families) else None
            controls.append(dict(word=word, **{k: v for k, v in control_role(word, fam, known).items() if v is not None}))
        pool = [dict(word=w, role='unknown') for w in words[1 + count:]]
        if lay:
            base = 2 * (count + 1)
            raw = b''.join(w.to_bytes(2, 'big') for w in words)
            for field in lay['fields']:
                start = (field['offset'] - base) // 2
                if field['role'] == 'literal':
                    value = literal(raw[field['offset']:field['offset'] + field['width']])
                    text = f'lit{field["width"]}={value:.9g}'
                elif field['role'] == 'address':
                    a = words[field['offset'] // 2]
                    text = f'addr tag{a >> 12:x}:{a & 0xfff:03x}'
                else:
                    text = 'extension'
                for k in range(start, (field['offset'] + field['width'] - base + 1) // 2):
                    pool[k]['role'] = text if pool[k]['role'] == 'unknown' else pool[k]['role'] + '+' + text
            if lay['padding'] and pool[-1]['role'] == 'unknown':
                pool[-1]['role'] = 'pad'
        elif header >= 32:  # no layout: only indexed transfers locate an operand
            for c in controls:
                if c['kind'] in ('transfer', 'fe0-form') and (c['word'] & 15) // 2 < len(pool):
                    p = pool[(c['word'] & 15) // 2]
                    p['role'] = 'addr? (fe0-form)' if c['kind'] == 'fe0-form' else f'addr tag{p["word"] >> 12:x}'
        if index in windows:
            tier = 'profile'
        elif survey.control_shape(words) in shapes:
            tier = 'shape'
        elif lay is not None or header < 32:
            tier = 'layout'
        else:
            tier = 'structure'
        rows.append(dict(offset=offset, header=header, words=len(words), controls=controls, pool=pool,
                         families=list(families) if families is not None else None,
                         nop=header in (1, 31), tier=tier, profile=windows.get(index)))
    return rows


def render(rows):
    lines = []
    for r in rows:
        fam = 'fam?' if r['families'] is None else 'fam' + ''.join(map(str, r['families']))
        head = f'{r["offset"]:04x}: {r["header"]:04x} [{r["words"]}w {fam}]'
        if r['nop']:
            head += ' NOP' if r['header'] == 1 else ' 001f (compact, duration unmeasured)'
        parts = []
        for c in r['controls']:
            desc = c['kind']
            for key in ('port', 'pool_byte', 'ref', 'op_field', 'op', 'note'):
                if key in c:
                    desc += f' {key}={c[key]}'
            parts.append(f'{c["word"]:04x}<{desc}>')
        pool = ' '.join(f'{p["word"]:04x}<{p["role"]}>' for p in r['pool'])
        tier = r['tier'] + (f':{r["profile"]}' if r['profile'] else '')
        lines.append(f'{head} | {" | ".join(parts)} || {pool} ;; {tier}')
    return '\n'.join(lines)


def reassemble(text):
    """Rebuild logical bytes from a listing: a self-check that nothing was dropped."""
    out = bytearray()
    for line in text.splitlines():
        body = line.split(';;')[0]
        head, _, rest = body.partition('|')
        words = [int(head.split()[1], 16)]
        for token in rest.replace('||', '|').split('|'):
            for item in token.split():
                if '<' in item and item.split('<')[0] and len(item.split('<')[0]) == 4:
                    try:
                        words.append(int(item.split('<')[0], 16))
                    except ValueError:
                        pass
        out += b''.join(w.to_bytes(2, 'big') for w in words)
    return bytes(out)


def coverage(programs=None):
    programs = survey.corpus() if programs is None else programs
    known = survey.emulator_words()
    shapes = set(s for v in survey.profile_shapes().values() for s in v)
    tiers, ctl, opfields = collections.Counter(), collections.Counter(), collections.Counter()
    op_known = set()
    named = {}
    for p in programs:
        rows = disassemble(p['stream'], known, shapes)
        t = collections.Counter(r['tier'] for r in rows)
        tiers.update(t)
        for r in rows:
            for c in r['controls']:
                ctl[c['kind']] += 1
                if 'op_field' in c:
                    opfields[c['op_field']] += 1
                    if c['word'] in known:
                        op_known.add(c['op_field'])
        key = (p['image'], p['address'])
        if key in survey.NAMED and survey.NAMED[key] not in named:
            named[survey.NAMED[key]] = dict(packets=len(rows), **t)
    total = sum(tiers.values())
    alu = sum(opfields.values())
    return dict(
        packets=total, tiers=dict(tiers),
        tiers_percent={k: round(100 * tiers[k] / total, 2) for k in TIERS},
        control_word_roles=dict(ctl.most_common()),
        alu_op_fields_distinct=len(opfields), alu_op_field_occurrences=alu,
        alu_op_fields_with_any_emulator_word=len(op_known),
        alu_occurrences_whose_op_field_has_an_emulator_word=sum(opfields[f] for f in op_known),
        top_alu_op_fields=[(f, n, f in op_known) for f, n in opfields.most_common(25)],
        named_programs=named, tier_meaning=TIER_TEXT)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    one = sub.add_parser('list')
    one.add_argument('image', choices=('zen_arm64', 'b0c1a.bin', 'b1c1a.bin'))
    one.add_argument('address', type=lambda s: int(s, 16))
    raw = sub.add_parser('file')
    raw.add_argument('path')
    raw.add_argument('--stored', action='store_true', help='file holds swapped LE32 storage words')
    cov = sub.add_parser('coverage')
    cov.add_argument('--json')
    args = parser.parse_args(argv)
    if args.command == 'list':
        match = [p for p in survey.corpus() if (p['image'], p['address']) == (args.image, args.address)]
        if not match:
            parser.exit(2, 'no such program in the corpus\n')
        print(render(disassemble(match[0]['stream'])))
    elif args.command == 'file':
        data = open(args.path, 'rb').read()
        print(render(disassemble(swap_words(data) if args.stored else data)))
    else:
        result = coverage()
        if args.json:
            with open(args.json, 'w') as f:
                json.dump(result, f, indent=1)
        print(json.dumps(result, indent=1))


if __name__ == '__main__':
    sys.exit(main())
