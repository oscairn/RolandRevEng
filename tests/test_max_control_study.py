import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from max_control_study import consumer_context,report,reference


class ReferenceTests(unittest.TestCase):
    def test_context_rejects_other_headers_controls_and_store_ranges(self):
        rows=[[0x0a03,0x9450,0],[0x0904,0x1c60,0x3000,0],
            [0x0a02,0xbed9],[0x1408,0x04e4,0xbfe2,0x27,3,0,0,0]]
        self.assertEqual(consumer_context(rows),dict(bias=1.,target=3))
        self.assertRaises(ValueError,consumer_context,rows[:3])
        self.assertRaises(ValueError,consumer_context,None)
        for i,j,value in ((0,0,0x0903),(0,1,0xd550),(1,2,0x2800),(2,1,0xbedb),
                          (1,2,False),(1,2,0.),(3,1,0x04e5),(3,4,0x800),(3,4,True),(3,7,1)):
            changed=[r.copy()for r in rows];changed[i][j]=value
            self.assertRaises(ValueError,consumer_context,changed)

    def test_floor_signed_zero_bias_and_both_clip_boundaries(self):
        for value in (-2.,-0.,0.,.5,2.):
            self.assertEqual(reference(value,0.)['clipped'],max(0.,min(value,1.)))
        self.assertEqual(reference(-0.,0.)['floor'].hex(),'0x0.0p+0')
        self.assertEqual(max(-0.,0.).hex(),'-0x0.0p+0')
        self.assertEqual(reference(.5,-2.)['clipped'],-1.)
        self.assertEqual(reference(.5,.25),dict(floor=.5,biased=.75,clipped=.75))
        for value in (True,None,'1',math.inf,math.nan,10**1000):
            self.assertRaises(ValueError,reference,value,0.)
            self.assertRaises(ValueError,reference,0.,value)
        self.assertRaises(ValueError,reference,1e308,1e308)


CORPUS=Path(os.environ.get('BMC_CORPUS_DIR',ROOT/'local'))
HAS_NATIVE=importlib.util.find_spec('capstone')and all((CORPUS/f).exists()for f in ('zen_arm64','pairs.json','exports_dem.txt'))


@unittest.skipUnless(HAS_NATIVE,'Pinned native corpus and Capstone required')
class CorpusTests(unittest.TestCase):
    def test_constructor_biases_and_store_records_are_bound(self):
        r=report()
        self.assertEqual([row['bias']for row in r['contexts']],[1.,0.])
        self.assertEqual([row['store']['relative']for row in r['contexts']],[0xa6,0xca])
        self.assertTrue(all(not row['source_port_binding_verified']for row in r['contexts']))
        self.assertEqual(r['profile_count_added'],0)

    def test_wrong_image_arithmetic_and_constant_clobber_reject(self):
        import lib
        from limit_control_study import native_context
        with patch.object(lib,'Z',lib.Z[:-1]+bytes((lib.Z[-1]^1,))):
            self.assertRaises(ValueError,report)
        p,n,m,f,t=native_context('SIM_MFX_VMCP')
        altered=dict(n);altered[0x39db10]=n[0x39db18]
        with patch('limit_control_study.native_context',return_value=(p,altered,m,f,t)):
            self.assertRaises(ValueError,report)
        altered=dict(n);decoder=lib.md();decoder.detail=True
        altered[0x39db00]=next(decoder.disasm(bytes.fromhex('0640601e'),0x39db00))
        with patch('limit_control_study.native_context',return_value=(p,altered,m,f,t)):
            self.assertRaises(ValueError,report)

    @unittest.skipUnless((CORPUS/'b0c1a.bin').exists(),'Pinned Fantom CORE1 required')
    def test_fantom_matching_consumers_do_not_admit_other_uses(self):
        from collections import Counter
        from core1 import Core1
        from max_control_study import fantom_report
        r=fantom_report(Core1(CORPUS/'b0c1a.bin'))
        self.assertEqual(Counter(row['bias']for row in r['matches']),{0.:4,1.:4})
        self.assertEqual({row['descriptor']for row in r['matches']},{0x611303dc,0x6113d2b8})
        self.assertEqual((r['unmatched_control_packets'],r['control_occurrences']),(36,44))
        self.assertFalse(r['isolated_opcode_admission'])

    @unittest.skipUnless(platform.system()=='Darwin'and platform.machine()=='arm64','macOS ARM64 required')
    def test_native_cutpoints_and_whole_ring_write_sets(self):
        run=subprocess.run([sys.executable,str(ROOT/'tools/max_control_study.py'),'--execute-native'],
            capture_output=True,text=True,timeout=60)
        self.assertEqual(run.returncode,0,run.stderr)
        r=json.loads(run.stdout)
        self.assertEqual((r['native_inputs'],r['native_cutpoints']),(281,5058))
        self.assertTrue(r['native_execution_verified'])
        self.assertFalse(r['coissued_long_operation_executed'])
        self.assertFalse(r['bmc_execution_verified'])


if __name__=='__main__':unittest.main()
