"""Pins the S2 readback expected answers to the boot verify routine's lists; no device IO."""
import hashlib
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from readback_targets import B0C1A_SHA256, core0_check, low_base_lists, targets

CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', ROOT / 'local'))
HAS_CORPUS = (CORPUS / 'b0c1a.bin').exists()

EXPECTED = {
    'DSP0': ('0x610849d0', '0x13e4',
             '052d69dc3a0bc5cb4e87022cd3674f6b073feeb245a39fefef2da42cc73193d2',
             '9ea0a83380af78bdc3ea0833c757f2e2acabd850623c6d858e0761ea35f1d4a6'),
    'DSP2': ('0x61085ee4', '0xce6',
             'b7f620f7905a4ab3485ea227574efe852c537ba0ce7f2d4894a33dd07c47a178',
             '9d2db060b424930d4babe2412e34686dd8afa5ed60df9887a633cbf3a0540dec'),
    'MDSP': ('0x61086bfc', '0xc956',
             '36b7cdcf971d65590ca9fdc0eee696b649b943cb53b9028fedd5ae46ffa4b5d1',
             'a77d33fc91253de0dc40e9af162d9ade9f0b9970a2cba8cea8b9eb3433049aef'),
}


@unittest.skipUnless(HAS_CORPUS, 'Pinned b0c1a.bin required')
class ReadbackTargets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from core1 import Core1
        cls.core = Core1(CORPUS / 'b0c1a.bin')
        assert hashlib.sha256(cls.core.data).hexdigest() == B0C1A_SHA256
        cls.result = {t['name']: t for t in targets(cls.core)}

    def test_boot_lists_give_pinned_answers(self):
        for name, (source, length, window, whole) in EXPECTED.items():
            t = self.result[name]
            self.assertEqual((t['source'], t['length'], t['base']), (source, length, '0x0'))
            self.assertEqual(t['window_0x3c']['sha256'], window)
            self.assertEqual(t['whole_word_aligned']['sha256'], whole)

    def test_windows_tell_the_three_dsps_apart(self):
        # A readback routed to the wrong aperture must not pass: the 0x3c windows differ.
        windows = {t['window_0x3c']['bytes'] for t in self.result.values()}
        self.assertEqual(len(windows), 3)

    def test_wrong_list_pointer_fails(self):
        class Shifted:
            data, offset, u32 = self.core.data, self.core.offset, None
        shifted = Shifted()
        shifted.u32 = lambda address: self.core.u32(address) + 0x10  # mutated pool word
        with self.assertRaises(ValueError):
            targets(shifted)

    def test_only_the_boot_lists_write_the_window_range(self):
        self.assertEqual(low_base_lists(self.core), ['0x61085dc4', '0x61085dd4', '0x61085de4'])

    def test_core0_search_finds_what_is_there(self):
        # The search must hit when the bytes are present: run it on CORE1 itself.
        hit = core0_check(self.core, CORPUS / 'b0c1a.bin')
        self.assertTrue(all(o >= 0 for o in hit['boot_program_prefix_offsets'].values()))
        self.assertGreaterEqual(hit['aperture_table_offset'], 0)


if __name__ == '__main__':
    unittest.main()
