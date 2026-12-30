"""Exercise cleanup on disposable files, never on a real processing task."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/cleanup.py'


class CleanupTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory(prefix='mada-test-cleanup-')
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        (self.root / 'scripts').mkdir()
        shutil.copyfile(SCRIPT, self.root / 'scripts/cleanup.py')
        self.task = self.root / 'runs/npr3'
        self.work = self.task / 'work'
        self.work.mkdir(parents=True)
        (self.work / '.qc').mkdir()
        (self.work / '.qc/pass.json').write_text('{}')
        (self.task / 'scratch').mkdir()
        (self.task / 'scratch/raw.rsf@').write_bytes(b'generated')
        (self.task / 'SConstruct').write_text('# graph\n')
        (self.task / 'qc.py').write_text('# helper\n')
        (self.task / '.sconsign.dblite').write_bytes(b'cache')
        self.source = self.root / 'data/input.sgy'
        self.source.parent.mkdir()
        self.source.write_bytes(b'raw input')
        self.other = self.root / 'runs/other/work'
        self.other.mkdir(parents=True)
        (self.other / 'keep.rsf').write_bytes(b'other job')

    def make_staged_task(self):
        (self.work / '.qc/pass.json').unlink()
        relative = self.task.relative_to(self.root)
        self.stage_roots = (self.work, self.task / 'Fig/work', self.task / 'scratch/work',
                            self.task / 'scratch' / self.root.name / relative / 'work')
        self.stages = ('geometry', 'prestack', 'velocity', 'poststack', 'report')
        for stage in self.stages:
            for root in self.stage_roots:
                path = root / stage / 'trial'
                path.mkdir(parents=True)
                (path / 'output').write_text(stage)
        self.receipt_paths = (
            ('work/.qc/geometry.verified.json', 'work/.qc/geometry_figures.gate.json'),
            ('work/.qc/shot_trial.verified.json', 'work/.qc/shot_figures.built.json'),
            ('work/.qc/velocity_trial.gate.json', 'work/.qc/velocity_figures.verified.tmp'),
            ('work/.qc/poststack.verified.json',),
            ('.qc/report.verified.json',),
        )
        for stage_receipts in self.receipt_paths:
            for receipt in stage_receipts:
                path = self.task / receipt
                path.parent.mkdir(exist_ok=True)
                path.write_text(receipt)

    def cleanup(self, *args):
        return subprocess.run([sys.executable, 'scripts/cleanup.py', *args], cwd=self.root,
                              text=True, capture_output=True, timeout=40)

    def assert_ok(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_preview_never_deletes(self):
        r = self.cleanup('runs/npr3', '--reset-task')
        self.assert_ok(r)
        self.assertIn('SConstruct', r.stdout)
        self.assertIn('This is a preview', r.stdout)
        self.assertTrue((self.work / '.qc/pass.json').is_file())
        self.assertTrue((self.task / 'SConstruct').is_file())

    @unittest.skipUnless(shutil.which('lsof'), 'actual deletion requires lsof')
    def test_apply_preserves_graph_inputs_and_other_tasks(self):
        (self.work / 'external-link').symlink_to(self.other, target_is_directory=True)
        self.assert_ok(self.cleanup('runs/npr3', '--apply'))
        for name in ('work', 'scratch', '.sconsign.dblite'):
            self.assertFalse((self.task / name).exists(), name)
        for name in ('SConstruct', 'qc.py'):
            self.assertTrue((self.task / name).is_file(), name)
        self.assertEqual(self.source.read_bytes(), b'raw input')
        self.assertEqual((self.other / 'keep.rsf').read_bytes(), b'other job')
        self.assert_ok(self.cleanup('runs/npr3', '--apply', '--reset-task'))
        self.assertFalse((self.task / 'SConstruct').exists())
        self.assertFalse((self.task / 'qc.py').exists())
        self.assert_ok(self.cleanup('runs/npr3', '--apply', '--reset-task'))

    def test_refuses_unsafe_paths_before_deleting(self):
        (self.root / 'runs/alias').symlink_to(self.task, target_is_directory=True)
        for name in ('.', 'data', 'runs', 'runs/alias', 'runs/npr3/..', 'runs/npr3/work'):
            with self.subTest(name=name):
                self.assertNotEqual(self.cleanup(name, '--apply').returncode, 0)
        (self.work / 'unexpected.SGY').write_bytes(b'raw input')
        self.assertNotEqual(self.cleanup('runs/npr3', '--apply').returncode, 0)
        (self.work / 'unexpected.SGY').unlink()
        (self.task / 'report').symlink_to(self.other, target_is_directory=True)
        self.assertNotEqual(self.cleanup('runs/npr3', '--apply').returncode, 0)
        self.assertTrue((self.work / '.qc/pass.json').is_file())
        self.assertTrue((self.other / 'keep.rsf').is_file())

    @unittest.skipUnless(shutil.which('lsof'), 'actual deletion requires lsof')
    def test_from_stage_three_preserves_upstream_and_invalidates_downstream(self):
        self.make_staged_task()
        external_payload = self.other / 'shared.rsf@'
        external_payload.write_bytes(b'shared binary')
        (self.work / 'velocity/old.rsf').write_text(f'in="{external_payload}"\n')
        scope = ('runs/npr3', '--from-stage', '3')
        preview = self.cleanup(*scope)
        self.assert_ok(preview)
        self.assertIn('Stages to keep: 1 geometry, 2 prestack', preview.stdout)
        for stage in self.stages[2:]:
            self.assertIn(f'work/{stage}/', preview.stdout)
            self.assertTrue((self.work / stage).is_dir())
        for stage in self.stages[:2]:
            self.assertNotIn(f'work/{stage}/', preview.stdout)

        self.assert_ok(self.cleanup(*scope, '--apply'))
        self.assert_ok(self.cleanup(*scope, '--apply'))  # Idempotent.
        for number, stage in enumerate(self.stages, 1):
            for root in self.stage_roots:
                if number < 3:
                    self.assertEqual((root / stage / 'trial/output').read_text(), stage)
                else:
                    self.assertFalse((root / stage).exists())
            for receipt in self.receipt_paths[number - 1]:
                if number < 3:
                    self.assertEqual((self.task / receipt).read_text(), receipt)
                else:
                    self.assertFalse((self.task / receipt).exists())
        for name in ('SConstruct', 'qc.py', '.sconsign.dblite', 'scratch/raw.rsf@'):
            self.assertTrue((self.task / name).is_file(), name)
        self.assertEqual(external_payload.read_bytes(), b'shared binary')
        self.assertEqual(self.source.read_bytes(), b'raw input')

    def test_stage_boundaries_and_conflicting_options(self):
        self.make_staged_task()
        first = self.cleanup('runs/npr3', '--from-stage', '1')
        last = self.cleanup('runs/npr3', '--from-stage', '5')
        self.assert_ok(first)
        self.assert_ok(last)
        self.assertIn('work/geometry/', first.stdout)
        self.assertIn('work/report/', last.stdout)
        self.assertNotIn('work/poststack/', last.stdout)
        for args in (('--from-stage', '0'), ('--from-stage', '6'),
                     ('--from-stage', '3', '--reset-task')):
            self.assertNotEqual(self.cleanup('runs/npr3', *args, '--apply').returncode, 0)
        self.assertTrue((self.work / 'report').is_dir())

    def test_stage_cleanup_rejects_unknown_receipt_or_linked_parent(self):
        self.make_staged_task()
        scope = ('runs/npr3', '--from-stage', '3', '--apply')
        unowned = self.work / '.qc/shared.verified.json'
        unowned.write_text('{}')
        result = self.cleanup(*scope)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Cannot determine which stage owns the acceptance receipt', result.stderr)
        unowned.unlink()
        self.work.rename(self.task / 'saved-work')
        self.work.symlink_to(self.other, target_is_directory=True)
        self.assertNotEqual(self.cleanup(*scope).returncode, 0)
        self.assertTrue((self.task / 'saved-work/velocity').is_dir())
        self.assertTrue((self.other / 'keep.rsf').is_file())

    @unittest.skipUnless(shutil.which('lsof'), 'process check requires lsof')
    def test_refuses_a_task_used_by_a_live_process(self):
        self.make_staged_task()
        with subprocess.Popen([sys.executable, '-c', 'import time; print("ready", flush=True); time.sleep(45)'],
                              cwd=self.task, stdout=subprocess.PIPE, text=True) as process:
            try:
                self.assertEqual(process.stdout.readline().strip(), 'ready')
                for scope in ((), ('--from-stage', '3')):
                    result = self.cleanup('runs/npr3', *scope, '--apply')
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('still in use by a process', result.stderr)
                    self.assertTrue((self.work / 'velocity').is_dir())
                self.assertTrue(self.work.is_dir())
            finally:
                process.terminate()


if __name__ == '__main__':
    unittest.main()
