"""Exercise the registered velocity interpolator on a synthetic grid only."""

from importlib.util import find_spec
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'interpvel.py'
PICKS = '''ILINE=10 XLINE=20
TIME=0 VEL=6000
TIME=1 VEL=6400

ILINE=10 XLINE=22
TIME=0 VEL=6600
TIME=1 VEL=7200

ILINE=12 XLINE=20
TIME=0 VEL=6200
TIME=1 VEL=7000
'''
NX, NY, NT = 5, 4, 3
EMPTY_INSIDE, EMPTY_OUTSIDE = (1, 1), (3, 4)  # (iline index, xline index)
HAS_DEPS = all(find_spec(name) for name in ('numpy', 'scipy', 'rsf')) and find_spec('rsf.api')


@unittest.skipUnless(HAS_DEPS, 'interpvel requires NumPy, SciPy and Madagascar rsf.api')
class InterpvelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='mada-test-interpvel-')
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name).resolve()
        self.payload = self.directory / 'velocity.dat'

    def velocity(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), f'nxline={NX}', 'fxline=20', f'ninline={NY}',
             'finline=10', f'n1={NT}', 'dt=0.5', 'maxt=1.5', f'binfile={self.payload}', *args],
            input=PICKS, text=True, capture_output=True, cwd=self.directory,
            env={**os.environ, 'DATAPATH': f'{self.directory}/'}, timeout=30,
        )

    def write_mask(self, name):
        fold_mask = [1.0] * (NY * NX)
        for il, xl in (EMPTY_INSIDE, EMPTY_OUTSIDE):
            fold_mask[il * NX + xl] = 0.0
        path = self.directory / name
        path.write_bytes(struct.pack(f'={NY * NX}f', *fold_mask))
        return path

    def read_volume(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        header = dict(line.split('=', 1) for line in result.stdout.splitlines())
        self.assertEqual(tuple(int(header[f'n{i}']) for i in (1, 2, 3)), (NT, NX, NY))
        self.assertEqual(tuple(float(header[f'o{i}']) for i in (1, 2, 3)), (0, 20, 10))
        self.assertEqual(tuple(float(header[f'd{i}']) for i in (1, 2, 3)), (0.5, 1, 1))
        self.assertEqual(header['unit'], '"ft/s"')
        self.assertEqual(header['in'], f'"{self.payload}"')
        return struct.unpack(f'={NY * NX * NT}f', self.payload.read_bytes())

    @staticmethod
    def trace(samples, il, xl):
        start = (il * NX + xl) * NT
        return samples[start:start + NT]

    def test_without_mask_covers_entire_grid_despite_legacy_sidecar(self):
        self.write_mask('surveymask.dat')
        samples = self.read_volume(self.velocity())
        for il, xl in (EMPTY_INSIDE, EMPTY_OUTSIDE):
            with self.subTest(iline=il, xline=xl):
                self.assertTrue(all(math.isfinite(v) and v > 0 for v in self.trace(samples, il, xl)))
        self.assertTrue(all(math.isfinite(v) and v > 0 for v in samples))
        self.assertEqual(self.trace(samples, 0, 0), (6000.0, 6200.0, 6400.0))
        self.assertEqual(self.trace(samples, 0, 2), (6600.0, 6900.0, 7200.0))
        self.assertEqual(self.trace(samples, 2, 0), (6200.0, 6600.0, 7000.0))

    def test_still_applies_an_explicit_legacy_mask(self):
        mask = self.write_mask('explicit.dat')
        samples = self.read_volume(self.velocity(f'mask={mask}'))
        for il, xl in (EMPTY_INSIDE, EMPTY_OUTSIDE):
            self.assertEqual(self.trace(samples, il, xl), (0.0,) * NT)
        self.assertEqual(self.trace(samples, 0, 0), (6000.0, 6200.0, 6400.0))

    def test_explicit_missing_mask_does_not_produce_output(self):
        result = self.velocity('mask=missing.dat')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('missing.dat', result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertFalse(self.payload.exists())


if __name__ == '__main__':
    unittest.main()
