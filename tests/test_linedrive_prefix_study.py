"""Regression tests for the LINEDRIVE 00e..13e prefix study and 20th profile.

Admits `line_input_mix_store` = exact LINEDRIVE 004..038 input-mix/store slice,
comparing the emulator's mix with the `native_stereo_mix` oracle and, on macOS
ARM64 with the pinned image, with the native instructions 2df888..2df8a4 executed
on this CPU. The order cases use inexact decimal inputs on which every alternative
arithmetic order gives a different result, so the native comparison can fail.
Non-corpus tests pin the byte sequence and the assemble/disassemble round trip;
corpus tests reproduce the full study report.
"""
import hashlib
import importlib.util
import math
import os
from pathlib import Path
import platform
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from bmc_dsp import literal
from bmc_emulator import execute_fragment
from bmc_subset import assemble_line_input_mix_store, disassemble_fragment
from line_shaping_study import native_stereo_mix

CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))
STOCK_MIX = bytes.fromhex(
    '1e050fe01fe22016201708064822194000000000000010082424346700040004300000300000'
    '3e07afe0bfe25fe400010002c002')
STOCK_SHA = 'f91519d07d510fc74c830e2ea3facd0926adcc62b522ac71b6d0d10ef02cd171'


class MixFragmentAssemblyTests(unittest.TestCase):
    """Corpus-independent: exact byte sequence, round trip, rejection boundary."""

    def test_stock_profile_is_the_exact_pinned_bytes(self):
        spec = {'kind': 'line_input_mix_store', 'input_addresses': [0x2016, 0x2017]}
        self.assertEqual(assemble_line_input_mix_store(spec), STOCK_MIX)
        self.assertEqual(hashlib.sha256(STOCK_MIX).hexdigest(), STOCK_SHA)
        self.assertEqual(len(STOCK_MIX), 0x38 - 0x04)
        decoded = disassemble_fragment(STOCK_MIX)
        self.assertEqual(decoded, {'kind': 'line_input_mix_store',
                                   'input_addresses': [0x2016, 0x2017],
                                   'mono': 0.0, 'stereo': 1.0})

    def test_perturbed_literals_round_trip_and_decode(self):
        spec = {'kind': 'line_input_mix_store', 'input_addresses': [0x2016, 0x2017],
                'mono': 0.5, 'stereo': 0.25}
        program = assemble_line_input_mix_store(spec)
        decoded = disassemble_fragment(program)
        self.assertEqual(decoded['mono'], 0.5)
        self.assertEqual(decoded['stereo'], 0.25)
        # field24/field27 are both the S literal in the pinned encoding.
        self.assertEqual(literal(program[0x20:0x23]), 0.25)
        self.assertEqual(literal(program[0x23:0x26]), 0.25)
        self.assertEqual(literal(program[0x10:0x13]), 0.5)
        self.assertEqual(literal(program[0x13:0x16]), 0.5)

    def test_rejects_altered_store_cell(self):
        # Change the bfe2 store target cell 0x0002 -> 0x0001; that is not the pinned profile.
        altered = bytearray(STOCK_MIX)
        marker = bytes.fromhex('bfe25fe400010002c002')
        index = bytes(STOCK_MIX).index(marker)
        altered[index + 7] = 1  # `0002` becomes `0001` (other cells/c2 tag unchanged)
        with self.assertRaises(ValueError):
            disassemble_fragment(bytes(altered))


class MixFragmentNumericsTests(unittest.TestCase):
    """The exact 20th profile executes the native mix; fma + pinned corpus required."""

    @unittest.skipUnless(hasattr(math, 'fma'), 'Python 3.13+ math.fma required')
    def test_stock_defaults_pass_through_and_c2_loads_to_port5(self):
        if not STOCK_MIX:
            self.skipTest('Stock mix fragment unavailable')
        result = execute_fragment(STOCK_MIX, {}, {2: 0.5},
                                  {0x2016: 0.2, 0x2017: -0.1}, native_literals=(0.0, 1.0))
        expected = native_stereo_mix(0.2, -0.1, mono=0.0, stereo=1.0)
        self.assertEqual(result['data'][1], expected[0])   # ring cell 1 = L'
        self.assertEqual(result['data'][2], expected[1])   # ring cell 2 = R'
        self.assertEqual(result['ports'][5], 0.5)          # 5fe4 loads live C2 (float32)

    @unittest.skipUnless(hasattr(math, 'fma'), 'Python 3.13+ math.fma required')
    def test_dyadic_case_cannot_tell_orders_apart(self):
        # (2,-3,1/2,1/4) is exact in binary64: every order gives (0, -5/4), so it is
        # not an order check. Kept to document why ORDER_CASES exist.
        from linedrive_prefix_study import ALTERNATIVE_ORDERS
        case = (2.0, -3.0, 0.5, 0.25)
        self.assertEqual(native_stereo_mix(2.0, -3.0, mono=0.5, stereo=0.25), (0.0, -1.25))
        for order in ALTERNATIVE_ORDERS.values():
            self.assertEqual(order(*case), (0.0, -1.25))

    @unittest.skipUnless(hasattr(math, 'fma'), 'Python 3.13+ math.fma required')
    def test_order_cases_separate_every_alternative_order(self):
        from linedrive_prefix_study import ORDER_CASES, alternative_orders_differ
        differ = alternative_orders_differ()
        self.assertEqual(len(differ), 6)
        for name, hits in differ.items():
            self.assertIn(list(ORDER_CASES[0]), hits, name)

    @unittest.skipUnless(hasattr(math, 'fma'), 'Python 3.13+ math.fma required')
    def test_emulator_mix_matches_oracle_on_order_cases(self):
        from linedrive_prefix_study import ORDER_CASES
        for left, right, mono, stereo in ORDER_CASES:
            program = assemble_line_input_mix_store(
                {'kind': 'line_input_mix_store', 'input_addresses': [0x2016, 0x2017],
                 'mono': mono, 'stereo': stereo})
            result = execute_fragment(program, {}, {2: 0.5}, {0x2016: left, 0x2017: right},
                                      native_literals=(mono, stereo))
            self.assertEqual((result['data'][1], result['data'][2]),
                             native_stereo_mix(left, right, mono=mono, stereo=stereo))

    def test_requires_explicit_mix_literals(self):
        with self.assertRaises(ValueError):
            execute_fragment(STOCK_MIX, {}, {2: 0.5},
                             {0x2016: 1.0, 0x2017: 1.0})

    @unittest.skipUnless(hasattr(math, 'fma'), 'Python 3.13+ math.fma required')
    def test_fragment_mix_renderer_matches_native_oracle_path(self):
        from render_line_reference import render_reference
        stock, _ = render_reference(192)
        fragment, info = render_reference(192, fragment_mix=True)
        # Default M=0, S=1 is passthrough, so the admitted fragment must reproduce
        # the native-oracle rendering bit-for-bit through allpass + dry/wet.
        self.assertEqual(stock, fragment)
        self.assertIs(info['fragment_mix'], True)
        self.assertIn('line_input_mix_store', info['model'])


@unittest.skipUnless(importlib.util.find_spec('capstone') and
                     (CORPUS / 'zen_arm64').exists(),
                     'Pinned native image and Capstone required')
class PrefixStudyCorpusTests(unittest.TestCase):
    def test_report_admits_mix_and_enumerates_the_gap(self):
        from linedrive_prefix_study import study
        report = study()
        self.assertEqual(report['cls'], 'SIM_MFX_LINEDRIVE')
        admission = report['admittance']
        self.assertEqual(admission['profile'], 'line_input_mix_store')
        self.assertEqual(admission['region'], '004..038')
        self.assertIs(admission['roundtrip_pinned'], True)
        self.assertEqual(len(admission['exact_fixtures']), 4)
        self.assertEqual(report['profile_number'], 20)
        roles = {word['role'] for word in report['per_word']}
        self.assertIn('admitted_control', roles)
        self.assertIn('data_reference', roles)
        self.assertIn('unresolved_control', roles)
        self.assertEqual(report['first_blocking_word'], '0x5562')
        self.assertIn('0x2485', {w['word'] for w in report['unresolved_control_words']})

    def test_native_mix_window_anchor_holds(self):
        import capstone
        import lib
        from linedrive_prefix_study import native_mix_window
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
        md.detail = True
        self.assertIs(native_mix_window(md, lib.Z), True)

    @unittest.skipUnless(platform.system() == 'Darwin' and platform.machine() == 'arm64'
                         and hasattr(math, 'fma'), 'macOS ARM64 and Python 3.13+ math.fma required')
    def test_executed_native_mix_matches_emulator_and_rejects_alternatives(self):
        import lib
        from linedrive_prefix_study import ALTERNATIVE_ORDERS, ORDER_CASES, execute_native_mix, study
        native = execute_native_mix(lib.Z, ORDER_CASES)
        for case, pair in zip(ORDER_CASES, native, strict=True):
            self.assertEqual(pair, native_stereo_mix(case[0], case[1], mono=case[2], stereo=case[3]))
        for name, order in ALTERNATIVE_ORDERS.items():
            self.assertNotEqual(order(*ORDER_CASES[0]), native[0], name)
        report = study(execute_native=True)['admittance']
        self.assertIs(report['native_executed'], True)
        for fixture in report['exact_fixtures']:
            self.assertEqual((fixture['native_cell1'], fixture['native_cell2']),
                             (fixture['cell1'], fixture['cell2']))


if __name__ == '__main__':
    unittest.main()
