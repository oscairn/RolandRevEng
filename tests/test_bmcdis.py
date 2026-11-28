"""Tests for bmcdis.py and the survey's interpreter evidence.

Synthetic cases need no vendor file. Corpus cases skip without local/.
Each case uses an input on which the plausible wrong reading gives a different answer.
"""
import json
import os
from pathlib import Path
import struct
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE_CORPUS = (CORPUS / 'zen_arm64').exists() and (CORPUS / 'b0c1a.bin').exists()
if HAVE_CORPUS:
    import bmcdis
    import bmc_survey as survey


def stream(*rows):
    return b''.join(struct.pack(f'>{len(r)}H', *r) for r in rows)


@unittest.skipUnless(HAVE_CORPUS, 'bmcdis imports the repo tools, which load local/zen_arm64')
class Synthetic(unittest.TestCase):
    def dis(self, *rows):
        return bmcdis.disassemble(stream(*rows), known=set(), shapes=set())

    def test_bit15_header_has_six_controls(self):
        # b84b: 5 + ((h >> 6) & 3) = 6 controls; the bit_length rule would give 5.
        row = [0xb84b, 0x1443, 0x5543, 0x0fe0, 0x3fe2, 0x4fe4, 0x0fe6, 0x0001, 0x0002, 0x0003, 0x0004]
        (r,) = self.dis(row)
        self.assertEqual(len(r['controls']), 6)
        self.assertEqual(len(r['pool']), 4)

    def test_odd_fe_word_is_not_a_transfer(self):
        (r,) = self.dis([0x1e05, 0x0fe0, 0x1fe3, 0x2016, 0x2017])
        self.assertEqual(r['controls'][0]['kind'], 'transfer')
        self.assertEqual((r['controls'][0]['port'], r['controls'][0]['pool_byte']), (0, 0))
        self.assertEqual(r['controls'][1]['kind'], 'transfer-slot')
        self.assertEqual(r['pool'][0]['role'], 'addr tag2')

    def test_literal_width_comes_from_the_reference(self):
        # 0410 in a short slot: code 0x10 = 2-byte literal at pool+0, 30 00 = 1.0.
        (r,) = self.dis([0x0903, 0x0410, 0x3000])
        self.assertEqual(r['controls'][0]['kind'], 'alu-short')
        self.assertEqual(r['controls'][0]['ref'], 'lit2@pool+0')
        self.assertEqual(r['pool'][0]['role'], 'lit2=1')
        self.assertEqual(r['tier'], 'layout')

    def test_long_op_extension_and_shared_literal_word(self):
        # Stock FETDRIVE packet: 4c62 refers to a 3-byte literal at pool+2; the
        # extension 2940 refers to pool+5 (2940 & 63 = 0 -> r0; (2940>>6)&63 = 0x25).
        (r,) = self.dis([0x0806, 0x4c62, 0x2940, 0xaffe, 0x8a2f, 0xfd15])
        roles = [p['role'] for p in r['pool']]
        self.assertEqual(roles[0], 'extension')
        self.assertTrue(roles[2].startswith('lit3=-0.99964') and '+lit3=0.99928' in roles[2], roles)

    def test_fe4_word_under_unresolved_header_is_ambiguous(self):
        # GASSDLY 6209: header family unresolved, so 6fe4 may be a transfer or a
        # 24-bit literal reference (review claim 24); it must not be called a transfer.
        (r,) = self.dis([0x6209, 0x6fe4, 0x9450, 0xded4, 0x8fe2, 0x0000, 0x0013, 0x369f, 0xbe00])
        self.assertIsNone(r['families'])
        self.assertEqual(r['controls'][0]['kind'], 'fe0-form')
        self.assertEqual(r['controls'][1]['kind'], 'unknown')
        self.assertEqual(r['tier'], 'structure')

    def test_listing_round_trips(self):
        data = stream([0x0a02, 0xff75], [0x001f], [0x0001], [0x1e05, 0x0fe0, 0x1fe2, 0x2016, 0x2017],
                      [0x0806, 0x4c62, 0x2940, 0xaffe, 0x8a2f, 0xfd15])
        text = bmcdis.render(bmcdis.disassemble(data, known=set(), shapes=set()))
        self.assertEqual(bmcdis.reassemble(text), data)
        self.assertNotEqual(bmcdis.reassemble(text.replace('2016<', '2015<')), data)


@unittest.skipUnless(HAVE_CORPUS, 'needs local/ corpus')
class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.programs = survey.corpus()

    def fetdrive(self):
        pairs = json.loads((CORPUS / 'pairs.json').read_text())
        source = pairs['SIM_MFX_FETDRIVE'][2][0][3][0][3]
        return next(p for p in self.programs if p['image'] == 'zen_arm64' and p['address'] == source)

    def test_totals(self):
        result = bmcdis.coverage(self.programs)
        self.assertEqual(result['packets'], 61334)
        self.assertEqual(result['tiers']['profile'], 258)
        self.assertEqual(sum(result['tiers'].values()), 61334)

    def test_mutated_profile_word_leaves_the_profile_tier(self):
        program = self.fetdrive()
        rows = bmcdis.disassemble(program['stream'])
        row = next(r for r in rows if r['offset'] == 0x196)
        self.assertEqual(row['profile'], 'dry_wet_tail')
        data = bytearray(program['stream'])
        self.assertEqual(data[0x198:0x19a], b'\x04\x03')
        data[0x198:0x19a] = b'\x04\x07'   # 0403 -> 0407: another coefficient register
        rows = bmcdis.disassemble(bytes(data))
        row = next(r for r in rows if r['offset'] == 0x196)
        self.assertNotEqual(row['tier'], 'profile')

    def test_stock_listing_round_trips(self):
        program = self.fetdrive()
        text = bmcdis.render(bmcdis.disassemble(program['stream']))
        self.assertEqual(bmcdis.reassemble(text), program['stream'])

    def test_plugin_discards_program_lists(self):
        e = survey.interpreter_evidence(self.programs)
        self.assertTrue(e['csimdspmgr_vtable_slots']['0x50']['is_ret'])
        self.assertTrue(e['csimdspmgr_vtable_slots']['0x58']['is_ret'])
        # Positive control: the same reference scanner finds every program-list record use.
        self.assertEqual(e['program_list_refs'], 186)
        # Every consumer is one of the manager's slots, and every such slot is a bare RET.
        slots = {k.rsplit(' ', 1)[1] for k in e['program_list_consumers']}
        self.assertEqual(slots, {'0x30', '0x50', '0x58'})
        self.assertTrue(all(e['csimdspmgr_vtable_slots'][s]['is_ret'] for s in slots))
        self.assertEqual(e['text_refs_into_program_bytes'], [])
        self.assertEqual(e['sim_vsubproc_count'], 97)


if __name__ == '__main__':
    unittest.main()
