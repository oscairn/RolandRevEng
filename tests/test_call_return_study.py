import importlib.util
import hashlib
import json
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import call_return_study as study_mod
from call_return_study import NATIVE_SHA256, CORE1_SHA256, JDMLT_B

CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))


class EncodingChecks(unittest.TestCase):
    """Pure consequence checks of the halfword-scaled convention."""

    def test_operand_doubles_to_terminal_byte(self):
        # The 0080 operand is the halfword-scaled (byte >> 1) terminal 00f8
        # address; doubling restores the byte address already pinned by the
        # jdmlt study (candidate_target 0x8784).
        operand = 0x43c2
        self.assertEqual(2 * operand, 0x8784)
        self.assertEqual(0x8784 - 0x8000, 0x784)

    def test_pinned_digests(self):
        # Fixed in the study, unchanged from the shared artifacts.
        self.assertEqual(NATIVE_SHA256,
                         'b8ba7f41e26bef91e2cc38e99452e7795cd132e9f2a59695a68a77f18b8a2c30')
        self.assertEqual(CORE1_SHA256,
                         '6d95449ae2a2df48fb60f8b69da6bf8c7198611255b63d59081ba5bdf5263154')


@unittest.skipUnless(importlib.util.find_spec('capstone') and
                     all((CORPUS / name).exists()
                         for name in ('zen_arm64', 'pairs.json', 'exports_dem.txt', 'b0c1a.bin')),
                     'Prepared native pairing metadata required')
class CorpusTests(unittest.TestCase):
    def test_0080_anchor_and_terminal(self):
        report = study_mod.study()
        anchor = report['call_anchor']
        self.assertEqual(anchor['packet'], 0x11c)
        self.assertEqual(anchor['families'], [1, 1, 3])
        self.assertEqual(anchor['family3_control'], 0x0080)
        self.assertEqual(anchor['operand'], 0x43c2)
        self.assertEqual(anchor['doubled_target_byte'], 0x8784)
        self.assertEqual([s['cls'] for s in anchor['unique_primary_sites']], [JDMLT_B])
        # The doubled byte lands on the terminal standalone 00f8.
        self.assertEqual(report['terminal_packet']['relative'], 0x784)
        self.assertEqual(report['terminal_packet']['words'], [0x0b02, 0x00f8])
        self.assertEqual(report['terminal_packet']['successor'], [0x0001])
        # The counted streams and packets behind "75 primary render streams".
        self.assertEqual((anchor['primary_streams'], anchor['primary_packets']), (75, 5101))
        undoubled = anchor['undoubled_readings_rejected']
        self.assertFalse(undoubled['direct_relative_in_segment'])
        self.assertFalse(undoubled['direct_absolute_in_segment'])

    def test_00f8_no_explicit_operand(self):
        p = report0_placeholder()
        self.assertTrue(p['standalone_no_operand'])
        # Both the standalone and the co-issued LINEDRIVE/FETDRIVE suffix forms
        # are present, and 00f8 never carries its own pool operand in them.
        self.assertGreater(p['standalone_00f8_packets'], 0)
        self.assertGreater(p['coissued_suffix_00f8_packets'], 0)
        # 49 successors carry ff70: 45 as the plain 0a02 ff70 packet, 4 co-issued.
        self.assertEqual(p['following_ff70_by_successor_header'],
                         {'0a02': 45, '1b04': 2, '3a06': 2})

    def test_setexemode_callers_read_from_core1(self):
        # Derived from the CORE1 image, not from text in the tool.
        exe = report0_setexemode()
        self.assertEqual(exe['core1_payload_sha256'], CORE1_SHA256)
        self.assertEqual((exe['routine'], exe['setter']), (0x610016b0, 0x01130b6c))
        self.assertEqual([(c['dsp'], c['mode'], c['argument'], c['event']) for c in exe['calls']],
                         [(0, 2, 0, 3), (1, 0, 0, 3), (2, 2, 0, 3), (3, 0, 0, 3), (6, 2, 0, 3)])

    def test_report_deterministic_and_resolution_boundary(self):
        first = study_mod.study()
        second = study_mod.study()
        self.assertEqual(json.dumps(first, sort_keys=True),
                         json.dumps(second, sort_keys=True))
        # The honest boundary: encoding/address/scheduler-control are proven;
        # the saved-continuation register/stack/delay are not.
        self.assertIn('numbered BMC register holding the saved continuation',
                      first['resolution']['unresolved'])
        self.assertIn('0080 operand 0x43c2 doubles to 0x8784 = terminal standalone 00f8',
                      first['resolution']['proven'])


# Small seam so the four corpus tests share one study() call instead of each
# paying the scan cost; cached module-level, recomputed when the module reloads.
_REPORT = None


def report0():
    global _REPORT
    if _REPORT is None:
        _REPORT = study_mod.study()
    return _REPORT


def report0_placeholder():
    return report0()['return_placeholder']


def report0_setexemode():
    return report0()['setexemode']


if __name__ == '__main__':
    unittest.main()
