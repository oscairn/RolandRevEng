"""Inventory LINE input-mix literal variation in local DSP packet streams."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from bmc_dsp import command_count, literal, packets
from emulator_target_study import segment_stream
from header_study import layout

LINE_MIX = (0x0806, 0x4822, 0x1940)


def packet_literals(stream, offset, words):
    return [dict(field=offset + field['offset'], width=field['width'],
                 value=literal(stream[offset + field['offset']:
                                      offset + field['offset'] + field['width']]))
            for field in layout(words)['fields'] if field['role'] == 'literal']


def scan(data, segments):
    """Return exact long-form matches, retaining different following packets."""
    counts, matches = Counter(), []
    for descriptor, segment in segments:
        stream = segment_stream(data, segment)
        try:
            rows = packets(stream)
        except ValueError:
            counts['unframed_segments'] += 1
            continue
        counts['framed_segments'] += 1
        counts['framed_packets'] += len(rows)
        for index, (offset, words) in enumerate(rows):
            if tuple(words[:3]) != LINE_MIX:
                continue
            following = None
            if index + 1 < len(rows):
                next_offset, next_words = rows[index + 1]
                following = dict(offset=next_offset, header=next_words[0],
                                 controls=next_words[1:1 + command_count(next_words[0])])
                try:
                    following['literals'] = packet_literals(stream, next_offset, next_words)
                except ValueError as error:
                    following['layout_error'] = str(error)
            matches.append(dict(descriptor=descriptor, base=segment[0], source=segment[3],
                                length=segment[1],
                                offset=offset, literals=packet_literals(stream, offset, words),
                                following=following))
    return dict(counts=dict(counts), matches=matches, ties=tie_inventory(matches))


def tie_inventory(matches):
    """Summarize whether the matched input-mix literal pair (and its successor
    pair) are structurally tied or independently encoded across all matches.

    The matched packet's two width-3 literals sit at fixed packet-relative
    offsets +6/+9 in every instance (the mono-mix fields `14`/`17` in the LINE
    layout); the successor holds the stereo-mix fields. Equality in every stock
    default is not proof of a single tied parameter: any instance where the pair
    differs would show the two fields are independently encoded DSP literals.
    """
    combos, unequal = {}, []
    for m in matches:
        mix = _width3pair(m.get('literals'))
        succ = _width3pair(m.get('following', {}).get('literals'))
        key = (tuple(sorted(mix or [('NA', 0.0)])), tuple(sorted(succ or [('NA', 0.0)])))
        combos[key] = combos.get(key, 0) + 1
        if mix is not None and mix[0][1] != mix[1][1]:
            unequal.append(dict(descriptor=m['descriptor'], base=m['base'],
                                offset=m['offset'], mix=mix, following=succ))
    return dict(matches=len(matches), unequal=unequal,
                combos=[[list(m), list(s), count] for (m, s), count in sorted(combos.items())])


def _width3pair(literals):
    """First two width-3 literal fields (packet-relative +6/+9, +9/+12)."""
    fields = [(field['field'], field['value']) for field in (literals or [])
              if field['width'] == 3][:2]
    return fields if len(fields) == 2 else None


def core_report(core, scan_segments=scan):
    from analyze import core_lists

    segments = [(core.address(row['payload_offset']), segment)
                for row in core_lists(core) for segment in row['segments']]
    return scan_segments(core.data, segments)


def study(firmware, qspi, *, scan_segments=scan):
    import lib
    from core1 import Core1
    from jupiter_c1_study import original_span
    from qspi_c1 import read_c1

    inventory = json.loads((lib.BASE / 'zenology_inventory.json').read_text())
    native_digest = hashlib.sha256(lib.Z).hexdigest()
    if inventory['sha256'] != native_digest:
        raise ValueError('ZENOLOGY inventory hash differs from prepared image')
    segments = [(row[0], segment) for row in inventory['lists'] if row[1] == 0
                for segment in row[3]]
    result = dict(zenology=dict(sha256=native_digest, **scan_segments(lib.Z, segments)))
    for path in firmware:
        core = Core1(path)
        result[path.name] = dict(payload_sha256=hashlib.sha256(core.data).hexdigest(),
                                 **core_report(core, scan_segments))
    for path in qspi:
        manifest, view = read_c1(path)
        with TemporaryDirectory(prefix='line-mix-') as directory:
            analysis = Path(directory) / 'analysis.bin'
            analysis.write_bytes(view)
            core = Core1(analysis)
        if core.eram_offset != manifest['regions'][1]['analysis_offset']:
            raise ValueError('CORE1 bootstrap disagrees with split-member mapping')
        report = core_report(core, scan_segments)
        for match in report['matches']:
            # Logical offsets within swapped words are distinct from original-file offsets.
            match['original_source'] = original_span(
                manifest, core.address(match['source']), (match['length'] + 3) & ~3)
        result[path.name] = dict(container_sha256=manifest['container_sha256'], **report)
    return result


def main(scan_segments=scan, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--core1', type=Path, action='append', default=[])
    parser.add_argument('--qspi', type=Path, action='append', default=[])
    args = parser.parse_args()
    names = [path.name for path in args.core1 + args.qspi]
    if len(names) != len(set(names)) or 'zenology' in names:
        parser.error('Supply distinct artifact basenames')
    print(json.dumps(study(args.core1, args.qspi, scan_segments=scan_segments), indent=2))


if __name__ == '__main__':
    main()
