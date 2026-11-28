"""Item 1: the per-sample tick model against the plug-in's own tick, executed natively.

The native side runs the pinned zen_arm64 SendSyncDirectDSP45 -> CEfctPrm::VProcSync ->
CSimDSP4_Core::VProcSync / CSimDSP5_Core::VProcSync, their DramioProc, the memory
objects' slot-0 bodies and CBMCMxm::VProcSync. Only the two routing objects are fixture
callbacks (tick_fixtures.py), identical in both models. Every check is bit for bit,
every frame. Each alternative tick order is shown to give a different result, so the
comparison can fail.
"""
import math
import os
from pathlib import Path
import platform
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'tools'))
CORPUS = Path(os.environ.get('BMC_CORPUS_DIR', HERE / 'local'))
NATIVE = (platform.system() == 'Darwin' and platform.machine() == 'arm64'
          and (CORPUS / 'zen_arm64').exists() and hasattr(math, 'fma'))
FRAMES = 4096

if NATIVE:
    import bmc_tick as tick
    import bmc_tick_fixtures as tf


def dram_addresses(frames):
    return sorted({(a - t) & 0x3fffff for a in (0x100, 0x101, 0x102) for t in range(frames + 2)})


@unittest.skipUnless(NATIVE, 'macOS ARM64, Python 3.13 and the local corpus required')
class NativeTickMechanics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = tf.float32_inputs(FRAMES)
        native = tf.NativeFixture(FRAMES, cls.inputs)
        cls.native = []
        for frame, out, o in native.run():
            cls.native.append((out, tf.snapshot_native(o)))
        cls.native_dram = tf.dram_cells_native(o, dram_addresses(FRAMES))
        cls.traps = list(native.tick.trap_calls)

    def model(self, policy):
        chip = tf.model_chip(tf.passthrough_effect, policy)
        rows = []
        for frame in range(FRAMES):
            out = chip.frame(self.inputs[frame])
            rows.append((out, tf.snapshot_model(chip)))
        return rows, chip

    def test_no_unexpected_native_calls(self):
        self.assertEqual(self.traps, [])

    def test_model_equals_native_every_frame(self):
        rows, chip = self.model('native')
        for frame, (mine, theirs) in enumerate(zip(rows, self.native)):
            self.assertEqual([v.hex() for v in mine[0]], [v.hex() for v in theirs[0]], frame)
            self.assertEqual(mine[1], theirs[1], f'state differs at frame {frame}')
        self.assertEqual(tf.dram_cells_model(chip, dram_addresses(FRAMES)), self.native_dram)
        # The data path is exercised: nonzero output, and its latency is three frames.
        outs = [r[0] for r in rows]
        self.assertEqual(outs[:3], [(0.0, 0.0)] * 3)
        self.assertEqual(outs[3], self.inputs[0])
        self.assertEqual(outs[FRAMES - 1], self.inputs[FRAMES - 4])
        self.assertEqual(rows[-1][1]['origins'], (FRAMES & 0x7ff, FRAMES & 0x7ff, FRAMES, FRAMES & 0x7ff,
                                                  FRAMES & 0x7ff))

    def test_every_alternative_tick_order_differs(self):
        for policy in tick.Chip.POLICIES[1:]:
            rows, _ = self.model(policy)
            differs = next((f for f, (a, b) in enumerate(zip(rows, self.native)) if a != b), None)
            with self.subTest(policy=policy):
                self.assertIsNotNone(differs, f'{policy} is indistinguishable from the native tick')


@unittest.skipUnless(NATIVE, 'macOS ARM64, Python 3.13 and the local corpus required')
class NativeTickFdrv(unittest.TestCase):
    """FDRV inside the native tick (native VProcSync + native SIM_MFX_FDRV callback) against
    the Python tick running the FDRV packet bytes. 4,096 frames, two ring wraps."""

    DRIVE = '0656d2'

    @classmethod
    def setUpClass(cls):
        import ctypes
        import bmc_fdrv_fixture as fdrv_fixture
        from native_callback_fixture import executable_mapping
        cls.inputs = tf.float32_inputs(FRAMES)
        code, keep = fdrv_fixture.native(cls.DRIVE)
        cls.keep = keep
        with executable_mapping(code) as address:
            invoke = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(address)
            fixture = keep['fixture']
            native = tf.NativeFixture(FRAMES, cls.inputs, tf.fdrv_native_effect(invoke, fixture),
                                      tag0=(fixture.ring_context, fixture.ring))
            cls.native = [(out, tf.snapshot_native(o)) for _, out, o in native.run()]
            cls.traps = list(native.tick.trap_calls)
        cls.programs, cls.specs, cls.output_packet = fdrv_fixture.programs(cls.DRIVE)
        cls.values = keep['values']

    def run_model(self, effect, policy='native'):
        import bmc_fdrv_fixture as fdrv_fixture
        chip = tf.model_chip(effect, policy, fdrv_fixture.initial_ring(), dict(enumerate(self.values)))
        return [(chip.frame(self.inputs[f]), tf.snapshot_model(chip)) for f in range(FRAMES)]

    def compare(self, rows):
        for frame, (mine, theirs) in enumerate(zip(rows, self.native)):
            self.assertEqual([v.hex() for v in mine[0]], [v.hex() for v in theirs[0]], f'output, frame {frame}')
            for key in theirs[1]:
                self.assertEqual(mine[1][key], theirs[1][key], f'{key} differs at frame {frame}')

    def test_native_fdrv_is_live(self):
        self.assertEqual(self.traps, [])
        outs = [abs(o[0]) for o, _ in self.native]
        self.assertGreater(max(outs), 1e-3)          # audio flows to the host
        self.assertEqual(self.native[2][0], (0.0, 0.0))

    def test_profile_gated_fragments_match_native_tick(self):
        self.compare(self.run_model(tf.fdrv_legacy_effect(self.programs, self.specs)))

    def test_shape_gated_interpreter_matches_native_tick(self):
        program = b''.join(self.programs) + self.output_packet
        self.compare(self.run_model(tf.fdrv_interp_effect(program)))

    def test_alternative_orders_differ_with_fdrv(self):
        effect = tf.fdrv_legacy_effect(self.programs, self.specs)
        for policy in ('advance_before', 'no_advance', 'dram_after_step'):
            rows = self.run_model(effect, policy)
            with self.subTest(policy=policy):
                self.assertTrue(any(a != b for a, b in zip(rows, self.native)))



class NativeTickFdrvFantomDrive(NativeTickFdrv):
    DRIVE = '100000'   # the Fantom images' drive literal (and its post-scale pair)


if __name__ == '__main__':
    unittest.main()
