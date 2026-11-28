import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

import fantom_instruction_classes as tool  # noqa: E402


class Census(unittest.TestCase):
    def test_counts_statuses_and_missing_classes(self):
        # Made-up headers: class 0x040 three times, 0x7fe once, the compact form 0001 twice.
        pairs = [(0x0802, 'EXACT'), (0x0803, 'EXACT'), (0x0802, 'UNKNOWN'), (0xffc2, 'UNKNOWN'), (1, 'EXACT'), (1, 'EXACT')]
        external = tool.external_classes({'classes': {'$doc': 'x', '0x000': {}, '0x040': {}, '0x048': {}}})
        self.assertEqual(external, {0, 0x40, 0x48})
        rows = tool.census(pairs, external, native={0x40}, layouts={0x40: 'MN'})
        self.assertEqual([(r['cls'], r['packets'], r['status'], r['exact_packets'], r['in_external']) for r in rows],
                         [(0x40, 3, 'EXACT', 2, True), (0, 2, 'shape known', 2, True), (0x7fe, 1, 'unknown', 0, False)])
        summary = tool.summarize(rows, external)
        self.assertEqual((summary['packets'], summary['classes_seen'], summary['classes_missing_from_external'],
                          summary['packets_in_missing_classes'], summary['external_classes_not_seen']), (6, 3, 1, 1, 1))
        text = tool.markdown(dict(date='2000-01-01', classes=rows, summary=summary,
                                  source=dict(firmware='v0', images={}, segments_not_tiled=0, isa_ref='', isa_sha256='0' * 64)))
        self.assertIn('| `7fe` | 1 | 16.667% | unknown | 0 |', text)


if __name__ == '__main__':
    unittest.main()
