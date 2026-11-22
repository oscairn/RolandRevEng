import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from ded4_maximum_producer_study import NEIGHBORHOOD, report

CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))
HAS_NATIVE = importlib.util.find_spec('capstone') and all(
    (CORPUS / f).exists() for f in ('zen_arm64', 'pairs.json', 'exports_dem.txt'))


class NeighborhoodShapeTests(unittest.TestCase):
    """Corpus-free pin of the study's structural claim: exactly two -.25 add
    candidates per class at the recorded addresses, three unresolved-family
    headers around each short packet, distinct earlier/short literal packets."""

    def test_candidate_headers_and_expected_adds(self):
        expect = {
            'SIM_MFX_GASSPH': [0x14a630, 0x14a680],
            'SIM_MFX_GASSDLY': [0x2fa1b4, 0x2fa200],
            'SIM_MFX_GAMPSIM': [0x324f88, 0x324fe8],
        }
        seen = set()
        for cls, short_packet, earlier, field, headers in NEIGHBORHOOD:
            self.assertIn(cls, expect)
            self.assertNotIn(cls, seen)
            seen.add(cls)
            self.assertEqual(field, short_packet + 10)
            self.assertLess(earlier, short_packet)
            self.assertEqual(len(headers), 3)
        self.assertEqual({'SIM_MFX_GASSPH', 'SIM_MFX_GASSDLY', 'SIM_MFX_GAMPSIM'} - seen, set())


@unittest.skipUnless(HAS_NATIVE, 'Pinned native corpus and Capstone required')
class CorpusTests(unittest.TestCase):
    def test_two_channel_provenance_and_two_candidate_adds(self):
        import lib
        from unittest.mock import patch
        r = report()
        self.assertEqual([row['short_add_candidates'] for row in r['contexts']],
                         [[0x14a630, 0x14a680], [0x2fa1b4, 0x2fa200], [0x324f88, 0x324fe8]])
        for row in r['contexts']:
            self.assertEqual(row['whole_callback_negative_definitions'], 1)
            self.assertEqual(row['whole_callback_negative_adds'], 2)
            self.assertTrue(row['distinct_sources'])
            self.assertTrue(row['single_shared_constant'])
            self.assertTrue(row['producer_neighborhood']['ded4_in_previous'])
            self.assertTrue(row['producer_neighborhood']['max_in_following'])
            self.assertEqual(row['packet_headers'], ['unresolved', 'unresolved', 'unresolved'])
            self.assertFalse(row['unique_short_add_binding_verified'])
            self.assertFalse(row['isolated_opcode_admission'])
        self.assertTrue(r['short_add_ambiguous'])
        self.assertEqual(r['exact_profile_count'], 19)
        self.assertEqual(r['profile_count_added'], 0)
        # GASSPH/GASSDLY carry 9450 in the ded4 producer packet; GAMPSIM uses 0d90.
        by_cls = {row['cls']: row['producer_neighborhood']['max9450_in_previous'] for row in r['contexts']}
        self.assertEqual(by_cls, {'SIM_MFX_GASSPH': True, 'SIM_MFX_GASSDLY': True, 'SIM_MFX_GAMPSIM': False})
        with patch.object(lib, 'Z', lib.Z[:-1] + bytes((lib.Z[-1] ^ 1,))):
            self.assertRaises(ValueError, report)

    def test_executable_tool_runs_clean(self):
        # No native execution: report() statically decodes/checks the corpus.
        run = subprocess.run([sys.executable, str(ROOT / 'tools/ded4_maximum_producer_study.py')],
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        r = json.loads(run.stdout)
        self.assertTrue(r['short_add_ambiguous'])


if __name__ == '__main__':
    unittest.main()
