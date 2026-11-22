import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from condition_return_study import evaluate
from condition_profile_study import CONTEXTS, MODE_RECORD, catalogue, report
from parent_control_study import NATIVE_SHA256

CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))


class StructureTests(unittest.TestCase):
    def test_four_anchored_contexts_and_identities(self):
        # Four condition-callback producers: DSP4 one, DSP5 three, all on the
        # same abs>=2^-32 boundary except the DSP4 and-conjunction.
        self.assertEqual(len(CONTEXTS), 4)
        self.assertTrue(all(c[1] in (0x670, 0x8d0, 0x80, 0x860) for c in CONTEXTS))
        self.assertEqual(MODE_RECORD, 0x620)
        # Predicate shapes are the two proved finite kernels.
        for c in CONTEXTS:
            ctor, field, begin, end = c[0], c[1], c[2], c[3]
            # Full-instruction native windows: both_nonzero and outside_epsilon kernels.
            self.assertTrue(0 < end - begin <= 0x20)
        self.assertTrue(all(c[6] in (0x1052, 0xae54, 0x7050, 0xfe50) for c in CONTEXTS))

    def test_predicate_evaluation_boundary(self):
        p = dict(kind='outside_epsilon', epsilon=2 ** -32)
        self.assertFalse(evaluate(p, [0.0]))
        self.assertTrue(evaluate(p, [2 ** -32]))
        self.assertTrue(evaluate(p, [-2 ** -32]))
        self.assertFalse(evaluate(p, [2 ** -33]))
        self.assertTrue(evaluate(dict(kind='both_nonzero'), [1, 1]))
        self.assertFalse(evaluate(dict(kind='both_nonzero'), [1, 0.0]))


@unittest.skipUnless(importlib.util.find_spec('capstone') and (CORPUS / 'zen_arm64').exists(),
                     'Capstone and recorded native image required')
class CorpusTests(unittest.TestCase):
    def test_no_20th_profile_admitted(self):
        native = (CORPUS / 'zen_arm64').read_bytes()
        import hashlib as _h
        self.assertEqual(_h.sha256(native).hexdigest(), NATIVE_SHA256)
        result = report(native)
        self.assertFalse(result['new_profiles_admitted'])
        self.assertEqual(result['profiles_added'], 0)
        # All four anchors reproduce the exact field identities.
        self.assertEqual([c['dsp_reference']['field_byte'] for c in result['contexts']],
                         [0x7e4, 0x3ed4, 0x43c4, 0x447c])
        self.assertEqual([c['record_field'] for c in result['contexts']],
                         [0x670, 0x8d0, 0x80, 0x860])
        # Every producer header family is unresolved.
        for c in result['contexts']:
            self.assertEqual(c['producer_family']['resolved'], 'unresolved')
            self.assertIsNone(c['producer_family']['families'])
        # Each anchored DSP field stores the width-2 literal 0.0 == its default.
        for c in result['contexts']:
            self.assertTrue(c['anchored_field']['equals_default'])
            self.assertEqual(c['anchored_field']['width2_literal'], 0.0)
            self.assertEqual(c['anchored_field']['stored_bytes'], '0000')
        # The DSP4 second (mode) gate keeps program position 0 / default 1.0.
        self.assertEqual(result['dsp4_additional_mode_gate'],
                         dict(record_field=MODE_RECORD, program_position=0, default=1.0))

    def test_each_context_predicate_is_the_proved_finite_kernel(self):
        native = (CORPUS / 'zen_arm64').read_bytes()
        result = report(native)
        for c in result['contexts'][1:]:
            self.assertEqual(c['predicate']['kind'], 'outside_epsilon')
            self.assertEqual(c['predicate']['epsilon'], 2 ** -32)
        self.assertEqual(result['contexts'][0]['predicate']['kind'], 'both_nonzero')
        # The predicates evaluate on the anchored magnitude boundary.
        for c in result['contexts'][1:]:
            self.assertTrue(evaluate(c['predicate'], [2 ** -32]))
            self.assertFalse(evaluate(c['predicate'], [0.0]))


if __name__ == '__main__':
    unittest.main()
