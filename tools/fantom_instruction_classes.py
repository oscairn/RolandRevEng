"""Instruction classes of the FANTOM-0 DSP programs in the local corpus, compared with an external ISA table.

The class is the 11-bit field of a packet header (bits 15..5); the two compact one-word forms
(0001, 001f) are class 0. The script counts the packets of every class in the program segments of
the two FANTOM-0 CORE1 images (b0c1a.bin, b1c1a.bin; `bmc_survey.corpus()` lists the segments),
gives our decode status per class, and says whether the external table lists the class.

It writes class numbers and counts only: no program words. The corpus is not distributed; supply
your own firmware as the README describes (BMC_CORPUS_DIR or local/). The external table is the
`asm/isa.json` of https://github.com/enorrmann/roland-plugout-reveng (MIT License, Copyright (c)
2026 Emilio Norrmann); pass the path of your copy. Only the keys of its `classes` object are read.

Run: python tools/fantom_instruction_classes.py path/to/isa.json [--isa-ref COMMIT]
     [--md docs/fantom-instruction-classes.md] [--json docs/data/fantom-instruction-classes.json]
"""
import argparse
import collections
import datetime
import hashlib
import json
import sys
from pathlib import Path

FANTOM_IMAGES = ('b0c1a.bin', 'b1c1a.bin')
EXTERNAL_URL = 'https://github.com/enorrmann/roland-plugout-reveng'
STATUSES = ('EXACT', 'shape known', 'unknown')


def class_of(header):
    return 0 if header < 32 else header >> 5


def external_classes(isa):
    """Class numbers listed in the external table (keys like "0x040" of its `classes` object)."""
    return {int(key, 16) for key in isa['classes'] if key.startswith('0x')}


def status_of(cls, native, layouts):
    """EXACT: packets of the class ran against Roland's native code and the decoder reproduces
    them. shape known: the decoder has a template for the class, no native run. unknown: no template."""
    if cls in native:
        return 'EXACT'
    return 'shape known' if cls == 0 or cls in layouts else 'unknown'


def census(headers_and_grades, external, native, layouts):
    """Rows per class from (header, packet grade) pairs, most packets first."""
    count, exact = collections.Counter(), collections.Counter()
    for header, grade in headers_and_grades:
        cls = class_of(header)
        count[cls] += 1
        exact[cls] += grade == 'EXACT'
    total = sum(count.values())
    rows = [dict(cls=cls, packets=n, share=round(100 * n / total, 3), status=status_of(cls, native, layouts),
                 exact_packets=exact[cls], in_external=cls in external)
            for cls, n in sorted(count.items(), key=lambda item: (-item[1], item[0]))]
    assert sum(row['packets'] for row in rows) == total
    return rows


def summarize(rows, external):
    missing = [row for row in rows if not row['in_external']]
    total = sum(row['packets'] for row in rows)
    return dict(
        packets=total, classes_seen=len(rows), classes_in_external=len(rows) - len(missing),
        classes_missing_from_external=len(missing),
        packets_in_missing_classes=sum(row['packets'] for row in missing),
        share_in_missing_classes=round(100 * sum(row['packets'] for row in missing) / total, 2),
        external_classes=len(external),
        external_classes_not_seen=len(external - {row['cls'] for row in rows}),
        by_status={s: dict(classes=sum(r['status'] == s for r in rows),
                           packets=sum(r['packets'] for r in rows if r['status'] == s)) for s in STATUSES},
        missing_by_status={s: dict(classes=sum(r['status'] == s for r in missing),
                                   packets=sum(r['packets'] for r in missing if r['status'] == s)) for s in STATUSES},
        packets_graded_exact=sum(row['exact_packets'] for row in rows))


def markdown(report):
    s, src = report['summary'], report['source']
    out = [
        '# Instruction classes in the FANTOM-0 DSP programs',
        '',
        f"Generated {report['date']} by `tools/fantom_instruction_classes.py`; the same numbers are in",
        '[data/fantom-instruction-classes.json](data/fantom-instruction-classes.json). Class numbers and',
        'counts only: no program words. Roland firmware is not included in this repository.',
        '',
        '## Corpus, method and comparison',
        '',
        f"- **Corpus.** Every nonempty program segment in the program lists of the two CORE1 images of the",
        f"  FANTOM-0 {src['firmware']} update: " + ', '.join(
            f"`{name}` ({im['packets']:,} packets in {im['segments']:,} segments, SHA-256 `{im['sha256']}`)"
            for name, im in src['images'].items()) + '.',
        f"  {s['packets']:,} packets in all. The segments are the boot programs and the tone and effect",
        '  programs alike; the script does not separate them. Each image is the `bmc*_MI078_C1A_up.bin`',
        '  member of the update with its first 32 container bytes removed (README, "Optional local corpus").',
        '- **Method.** A packet starts with a 16-bit header: class in bits 15..5, length in words in bits',
        '  4..0. The one-word forms `0001` and `001f` are counted as class 0. `bmc_dsp.packets()` tiles',
        '  every segment; a segment that does not tile is left out' + (
            f" ({src['segments_not_tiled']} here)." if src['segments_not_tiled'] else ' (none here).'),
        '- **Our decode status** (`tools/bmc_isa.py`, [bmc-isa-decoder](bmc-isa-decoder.md)).',
        '  *EXACT*: packets of the class ran against Roland\'s native code (the plug-in\'s software port of',
        '  the chip, not silicon) and the decoder reproduces them bit for bit. *shape known*: the decoder',
        '  has a unit template for the class, with no native run behind it. *unknown*: no template.',
        '  The status is per class. "EXACT packets" counts the packets in which every word also decodes',
        '  to a variant our native pairs reproduce, so it can be smaller than the class count.',
        f"- **External table.** `asm/isa.json` of <{EXTERNAL_URL}>" + (f" at commit `{src['isa_ref']}`" if src['isa_ref'] else '') + ',',
        f"  SHA-256 `{src['isa_sha256']}`, {s['external_classes']} classes. That repository is the work of",
        '  Emilio Norrmann on the SYSTEM-8 and SYSTEM-1, under the MIT License. Only the list of class',
        '  numbers in its `classes` object is used here. "Missing" means only that the class number is',
        '  not a key of that object.',
        '',
        '## Totals',
        '',
        '| | classes | packets |',
        '|---|---:|---:|',
        f"| seen in the FANTOM-0 images | {s['classes_seen']} | {s['packets']:,} |",
        f"| listed in the external table | {s['classes_in_external']} | {s['packets'] - s['packets_in_missing_classes']:,} |",
        f"| **missing from the external table** | **{s['classes_missing_from_external']}** | **{s['packets_in_missing_classes']:,}** ({s['share_in_missing_classes']}%) |",
    ] + [f"| status {name} | {s['by_status'][name]['classes']} | {s['by_status'][name]['packets']:,} |" for name in STATUSES] + [
        f"| packets graded EXACT word by word | | {s['packets_graded_exact']:,} |",
        '',
        f"{s['external_classes_not_seen']} classes of the external table do not occur in these images.",
    ]
    if report.get('whole_corpus'):
        w = report['whole_corpus']
        out += [f"With the ZENOLOGY plug-in's programs added (the whole corpus of the decoder note): {w['packets']:,} packets,",
                f"{w['classes_seen']} classes, {w['classes_in_external']} of them in the external table and {w['classes_missing_from_external']} missing."]
    out += ['', '## Classes missing from the external table, by packet count', '',
            '| class | packets | share | our status | EXACT packets |', '|---|---:|---:|---|---:|']
    out += [f"| `{r['cls']:03x}` | {r['packets']:,} | {r['share']:.3f}% | {r['status']} | {r['exact_packets']:,} |"
            for r in report['classes'] if not r['in_external']]
    out += ['', '## All classes seen, by packet count', '',
            '| class | packets | share | our status | EXACT packets | in the external table |', '|---|---:|---:|---|---:|---|']
    out += [f"| `{r['cls']:03x}` | {r['packets']:,} | {r['share']:.3f}% | {r['status']} | {r['exact_packets']:,} | {'yes' if r['in_external'] else 'no'} |"
            for r in report['classes']]
    return '\n'.join(out) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('isa', type=Path, help='path of the external asm/isa.json')
    ap.add_argument('--isa-ref', default='', help='commit of the external repository the file came from')
    ap.add_argument('--firmware', default='v1.08', help='firmware version of the corpus images')
    ap.add_argument('--date', default=datetime.date.today().isoformat())
    ap.add_argument('--md', type=Path)
    ap.add_argument('--json', type=Path)
    args = ap.parse_args(argv)
    isa_bytes = args.isa.read_bytes()
    external = external_classes(json.loads(isa_bytes))

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import bmc_isa
    import bmc_survey
    import lib
    from bmc_dsp import packets

    graded, images, not_tiled = collections.defaultdict(list), {}, 0
    for program in bmc_survey.corpus():
        try:
            rows = packets(program['stream'])
        except ValueError:
            not_tiled += program['image'] in FANTOM_IMAGES
            continue
        graded[program['image']] += [(w[0], bmc_isa.packet_evidence(w)[0]) for _, w in rows]
        im = images.setdefault(program['image'], dict(packets=0, segments=0))
        im['packets'] += len(rows)
        im['segments'] += 1
    for name in FANTOM_IMAGES:
        images[name]['sha256'] = hashlib.sha256((lib.BASE / name).read_bytes()).hexdigest()
    fantom = [pair for name in FANTOM_IMAGES for pair in graded[name]]
    rows = census(fantom, external, bmc_isa.NATIVE_CLASSES, bmc_isa.LAYOUTS)
    whole = census([pair for pairs in graded.values() for pair in pairs], external, bmc_isa.NATIVE_CLASSES, bmc_isa.LAYOUTS)
    report = dict(
        date=args.date,
        source=dict(firmware=args.firmware, images={name: images[name] for name in FANTOM_IMAGES},
                    segments_not_tiled=not_tiled, isa_url=EXTERNAL_URL, isa_license='MIT', isa_ref=args.isa_ref,
                    isa_sha256=hashlib.sha256(isa_bytes).hexdigest()),
        summary=summarize(rows, external),
        whole_corpus={k: v for k, v in summarize(whole, external).items()
                      if k in ('packets', 'classes_seen', 'classes_in_external', 'classes_missing_from_external')},
        classes=rows)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=1) + '\n')
    if args.md:
        args.md.write_text(markdown(report))
    print(json.dumps(dict(report['summary'], whole_corpus=report['whole_corpus']), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
