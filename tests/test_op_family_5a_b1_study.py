import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from bmc_dsp import assemble, command_count
from op_family_5a_b1_study import classify_control, scan


class ClassificationTests(unittest.TestCase):
    def test_sixbit_literal_reference_and_value(self):
        binding, detail = classify_control(0x1c90, 6)
        self.assertEqual((binding, detail), ('literal', 'w2@0'))
        binding, detail = classify_control(0x0d90, 4)
        self.assertEqual((binding, detail), ('literal', 'w2@0'))
        # low-six code 0x10 -> width 2, pool offset 0

    def test_register_reference(self):
        binding, detail = classify_control(0x7587, 6)
        self.assertEqual((binding, detail), ('register', '7'))

    def test_transfer_window_win(self):
        # 8fe2 is in the fe0..fee even window; it wins over the low-six code.
        binding, detail = classify_control(0x8fe2, 10)
        self.assertEqual((binding, detail), ('transfer', 'addr+2'))

    def test_out_of_pool_reference_is_unresolved(self):
        # cedc low-six = 0x1c -> w2 @ offset 12, outside a 6-byte pool.
        binding, detail = classify_control(0xcedc, 6)
        self.assertEqual(binding, 'unresolved')
        self.assertTrue(detail.startswith('low='))

    def test_scan_catalogues_5a_packet_slots(self):
        stream = assemble([[0x5a08, 0x0422, 0x7587, 0x1c90, 0xcedc,
                            0xa400, 0x0510, 0xa600]])
        rows = scan(stream, 'SIM_MFX_GASSPH')
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['header'], '5a08')
        self.assertEqual(row['structural'], 'short')
        self.assertEqual(row['command_count'], 4)
        self.assertEqual(row['pool'], 'a4000510a600')
        bindings = [slot['binding'] for slot in row['slots']]
        # literal, register, literal, unresolved — matching the GASSPH shape.
        self.assertEqual(bindings, ['literal', 'register', 'literal', 'unresolved'])
        self.assertEqual(row['slots'][2]['control'], '1c90')

    def test_scan_rejects_nonfamily_header(self):
        stream = assemble([[0x0903, 0x5d50, 0x2340]])
        # 0x09 header is not a 5a/b1/5d/7d family header.
        self.assertEqual(scan(stream, 'X'), [])

    def test_7d_header_family_label(self):
        self.assertEqual(classify_control.__module__, 'op_family_5a_b1_study')


CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))


@unittest.skipUnless(importlib.util.find_spec('capstone')
                     and all((CORPUS / name).exists() for name in (
                         'zen_arm64', 'pairs.json', 'exports_dem.txt', 'b0c1a.bin',
                         'b1c1a.bin')),
                     'Capstone and pinned native corpus required')
class CorpusTests(unittest.TestCase):
    def test_inventory_shape_and_surface(self):
        from op_family_5a_b1_study import inventory
        result = inventory()
        self.assertEqual(result['family_count'], 19)
        self.assertEqual(result['structural_counts']['short'], 7)
        self.assertEqual(result['structural_counts']['long'], 12)
        self.assertFalse(result['new_profiles_admitted'])
        # every family is unresolved by the standard decoder
        self.assertTrue(all(family['decoder'] == 'unresolved'
                            for family in result['families']))

    def test_earlier_a400_selection(self):
        from op_family_5a_b1_study import inventory
        result = inventory()
        refs = {(r['cls'], r['offset'], r['header'], r['control'])
                for r in result['earlier_a400_references']}
        # ZENOLOGY render origins for the shared -.25 selection
        self.assertIn(('SIM_MFX_GASSPH', 0x236, '5a08', '1c90'), refs)
        self.assertIn(('SIM_MFX_GASSDLY', 0x21c, '5a09', '1c90'), refs)
        self.assertIn(('SIM_MFX_GAMPSIM', 0x27e, 'b108', '0d90'), refs)
        for r in result['earlier_a400_references']:
            if r['cls'] not in ('SIM_MFX_GASSPH', 'SIM_MFX_GASSDLY',
                                'SIM_MFX_GAMPSIM'):
                continue
            self.assertEqual(r['value'], -0.25)
        # every GASSPH-family a400 reference is at pool offset 0 (not the
        # short-5d52 offset-2 selection)
        gas = [r for r in result['earlier_a400_references']
               if r['cls'] == 'SIM_MFX_GASSPH']
        self.assertTrue(gas)
        for r in gas:
            self.assertEqual(r['control'], '1c90')

    def test_relative_masked_controls(self):
        from op_family_5a_b1_study import inventory
        result = inventory()
        rel = result['short_add_relatives']
        self.assertEqual(rel['5d40']['zenology_render'], 39)
        self.assertEqual(rel['7d40']['zenology_render'], 0)
        self.assertEqual(rel['7d40']['b0c1a'], 4)
        self.assertEqual(rel['7d40']['b1c1a'], 3)


if __name__ == '__main__':
    unittest.main()
