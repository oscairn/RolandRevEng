"""Assembler front end (asm.py): sources in progs/, round trips against bmcdis.py."""
import math
import os
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
HAVE = (CORPUS / 'zen_arm64').exists() and hasattr(math, 'fma')
if HAVE:
    import bmc_asm as asm
    import bmcdis
    import bmc_interp as interp
    import bmc_programs as programs
    from bmc_dsp import packets


@unittest.skipUnless(HAVE, 'local corpus and Python 3.13 required')
class Assembler(unittest.TestCase):
    def sources(self):
        return {
            'gain': programs.gain(0)[0],
            'mix2': programs.mix2(0.6180339887, -0.2718281828)[0],
            'onepole': programs.one_pole(0.95)[0],
            'delay': programs.delay(100)[0],
            'saw': programs.saw(1)[0],
            'sine': programs.sine(1)[0],
        }

    def test_sources_assemble_to_the_tested_programs(self):
        for name, expected in self.sources().items():
            text = (HERE / 'examples' / 'programs' / f'{name}.bmc').read_text()
            self.assertEqual(asm.assemble(text), expected, name)

    def test_round_trip_through_bmcdis(self):
        for name, program in self.sources().items():
            listing = bmcdis.render(bmcdis.disassemble(program))
            self.assertEqual(bmcdis.reassemble(listing), program, name)
            rows = bmcdis.disassemble(program)
            # Every address operand asm wrote is a transfer operand in bmcdis's reading.
            for row, (_, words) in zip(rows, packets(program)):
                for control in row['controls']:
                    if control['kind'] == 'transfer':
                        self.assertTrue(row['pool'][control['pool_byte'] // 2]['role'].startswith('addr'), name)

    def test_disassemble_then_assemble_is_identity(self):
        checked = 0
        for name, program in list(self.sources().items()) + interp.profile_programs():
            if any(interp.SHAPE_TABLE[interp.control_shape(w)]['class'] != 'exact' for _, w in packets(program)):
                continue
            if any(set(interp.control_shape(w)) & set(interp.KEYED3) for _, w in packets(program)):
                continue  # shortcut: keyed drive/post shapes always assemble to one table variant
            self.assertEqual(asm.assemble(asm.disassemble(program)), program, name)
            checked += 1
        self.assertGreater(checked, 20)

    def test_refusals(self):
        bad = ['ld.p0.p4 io:16',                       # operand count
               'ld.p0.p4 io:16, #0.5',                 # literal in an address slot
               '1503.0407.4503',                       # unknown shape
               '1804.0403.ffe0 d:1',                   # assumed shape without the flag
               'ld.p0.p4 d:800, d:1',                  # tag-0 cell out of range
               'mul.lit.p2p6 #1e9, #0.5']              # literal out of range
        for line in bad:
            with self.subTest(line=line), self.assertRaises(ValueError):
                asm.assemble(line)
        self.assertEqual(len(asm.assemble('1804.0403.ffe0 d:1', allow_assumed=True)), 8)


if __name__ == '__main__':
    unittest.main()
