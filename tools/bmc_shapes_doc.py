"""Print the shape table (92 shapes, evidence class, native runs) as Markdown and CSV.

  python -I shapes_doc.py            # writes out/shapes.csv, prints the Markdown table
"""
import csv
import sys

import bmc_interp as interp


def rows():
    for shape, entry in sorted(interp.SHAPE_TABLE.items()):
        yield (' '.join(f'{w:04x}' for w in shape), entry['class'], '; '.join(entry['evidence']),
               ', '.join(sorted(entry['profiles'])), len(entry['variants']))


def main():
    table = list(rows())
    with open(interp.survey.HERE / 'out' / 'shapes.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(('shape', 'class', 'evidence', 'profiles', 'extension_variants'))
        w.writerows(table)
    print('| shape (header controls) | class | evidence | profiles |')
    print('|---|---|---|---|')
    for shape, cls, evidence, profiles, _ in table:
        print(f'| `{shape}` | {cls} | {evidence} | {profiles} |')


if __name__ == '__main__':
    sys.exit(main())
