"""Read-only layout checks; no Madagascar or real task fixtures required."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_task_layout.py'


class TaskLayoutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='mada-layout-')
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'task'
        self.root.mkdir()

    def touch(self, name):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text('not a seismic payload')

    def check(self):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.root)],
                              capture_output=True, text=True, check=False)

    def test_empty_or_partial_task_is_valid(self):
        self.assertEqual(self.check().returncode, 0)
        for name in ('SConstruct', 'README.md', '.sconsign.dblite',
                     'inputs/rms_vel.txt', 'trials/SConstruct.geometry',
                     'trials/support/geometry_qc.py', 'work/geometry/trial/qc.md',
                     'work/geometry/build/raw_subset.rsf', 'work/geometry/raw.rsf',
                     'work/geometry/figures/maps/layout.pdf',
                     'work/report/figures/plate.tex', 'work/report/report.md',
                     'scratch/opaque_dir/raw.rsf@'):
            self.touch(name)
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_misplaced_roots_scripts_logs_and_figures_are_reported(self):
        names = ('ops.py', 'sources/report/plate.tex', 'Fig/legacy.vpl',
                 'trials/SConstruct.figures', 'trials/audit.py', 'work/mig/legacy.rsf',
                 'work/velocity/rms.log', 'work/velocity/figures/amplitude.rsf')
        for name in names:
            self.touch(name)
        before = {p.relative_to(self.root) for p in self.root.rglob('*')}
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stderr)
        for name in ('ops.py', 'sources:', 'Fig:', 'trials/SConstruct.figures',
                     'trials/audit.py', 'work/mig:', 'work/velocity/rms.log',
                     'work/velocity/figures/amplitude.rsf'):
            self.assertIn(name, r.stdout)
        self.assertEqual({p.relative_to(self.root) for p in self.root.rglob('*')}, before)
        self.assertEqual((self.root / 'ops.py').read_text(), 'not a seismic payload')

    def test_structural_symlink_is_not_followed(self):
        external = self.root.parent / 'external'
        external.mkdir()
        (external / 'outside.log').touch()
        (self.root / 'work').symlink_to(external, target_is_directory=True)
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn('work:', r.stdout)
        self.assertNotIn('outside.log', r.stdout)


if __name__ == '__main__':
    unittest.main()
