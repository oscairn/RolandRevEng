"""Item 3: entry/exit framing of every stock program segment (framing.py)."""
import os
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE = all((CORPUS / n).exists() for n in ('zen_arm64', 'b0c1a.bin', 'b1c1a.bin'))
if HAVE:
    import bmc_framing as framing
    from bmc_dsp import assemble

EXCEPTIONS = {  # (image, source): no 00f8 at all, or the MDSP boot programs' 79/80 returns
    ('zen_arm64', 0x784538), ('zen_arm64', 0x784600), ('b0c1a.bin', 0x61086bfc), ('b0c1a.bin', 0x610b3c84),
    ('b0c1a.bin', 0x610b3d5c), ('b0c1a.bin', 0x610b3e34), ('b0c1a.bin', 0x610b3f0c), ('b0c1a.bin', 0x610b48b4),
    ('b0c1a.bin', 0x610c2c84), ('b1c1a.bin', 0x610894c8), ('b1c1a.bin', 0x610aa308), ('b1c1a.bin', 0x610b3150),
    ('b1c1a.bin', 0x610b4550), ('b1c1a.bin', 0x610bf5c4)}


@unittest.skipUnless(HAVE, 'local corpus required')
class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = framing.catalogue()

    def test_every_segment_is_classified(self):
        import collections
        counts = collections.Counter(r['cls'] for r in self.table)
        self.assertEqual(len(self.table), 588)
        self.assertEqual(dict(counts), {'effect, mute-word entry': 382, 'effect, plain entry': 147,
                                        'parent (ff75 entry)': 14, 'stub': 33, 'no-return': 12})

    def test_one_packet_after_the_final_return_except_the_listed(self):
        bad = {(r['image'], r['source']) for r in framing.rule_exceptions(self.table)}
        self.assertEqual(bad, EXCEPTIONS)

    def test_stub_is_one_byte_string(self):
        stubs = [r for r in self.table if r['cls'] == 'stub']
        self.assertEqual(len(stubs), 33)
        self.assertTrue(all(r['length'] == 6 and r['first'] == '0b02 00f8' and r['last'] == '0001' for r in stubs))

    def test_parents_end_with_the_stub(self):
        for r in self.table:
            if r['cls'].startswith('parent'):
                mdsp = (r['image'], r['source']) in EXCEPTIONS
                self.assertEqual(r['ends_with_stub'], not mdsp, r['name'] or hex(r['source']))

    def test_mute_word_effects_have_one_entry_and_one_later_ff70(self):
        for r in self.table:
            if r['cls'] == 'effect, mute-word entry':
                self.assertRegex(r['mute_first'], r'^ff71@[0-2]$')
                self.assertEqual(r['mute_words_later'], 1)

    def test_proposed_wrapper_pieces_are_stock(self):
        entry = sum(r['first'] == '0a02 ff71' for r in self.table)
        exit_pair = sum((r['return_packet'], r['last']) == ('0b02 00f8', '0a02 ff70') for r in self.table)
        self.assertEqual((entry, exit_pair), (332, 71))
        import bmc_programs as programs
        wrapped = framing.wrap(programs.gain()[0])
        d = framing.describe(wrapped)
        self.assertEqual((d['cls'], d['after_final_return'], d['mute_first'], d['mute_words_later']),
                         ('effect, mute-word entry', 1, 'ff71@0', 1))

    def test_rule_detects_a_shifted_return(self):
        body = assemble([[0x1e05, 0x0fe0, 0x4fe2, 1, 2]])
        good = framing.wrap(body)
        self.assertEqual(framing.describe(good)['after_final_return'], 1)
        bad = good + assemble([[0x0001]])
        self.assertEqual(framing.describe(bad)['after_final_return'], 2)


if __name__ == '__main__':
    unittest.main()
