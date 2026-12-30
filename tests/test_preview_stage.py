"""Stage preview tests using disposable files and no GUI or survey data."""

from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import Mock, call, patch


PREVIEW = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'scripts/preview_stage.py'))
stage_figures = PREVIEW['stage_figures']
preview = PREVIEW['preview']
run_viewer = PREVIEW['run_viewer']


class PreviewTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix='mada-test-preview-')
        self.addCleanup(work.cleanup)
        self.task = Path(work.name).resolve()

    def figure(self, path, content=b'fixture'):
        file = self.task / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(content)
        return file

    def test_only_existing_stage_figures_in_stable_order(self):
        vpl = self.figure('work/geometry/figures/shot.vpl')
        self.figure('work/geometry/figures/shot.pdf')
        self.figure('work/geometry/figures/shot.png')
        png = self.figure('work/geometry/figures/maps/fold.png')
        self.figure('work/geometry/figures/empty.vpl', b'')
        self.figure('work/geometry/trial/other.vpl')
        other = self.figure('work/prestack/figures/other.vpl')
        (vpl.parent / 'external.vpl').symlink_to(other)
        self.assertEqual(stage_figures(self.task, 'geometry'), [png, vpl])
        self.assertEqual(stage_figures(self.task, 'report'), [])

    def test_failed_window_does_not_block_next_figure(self):
        first = self.figure('work/geometry/figures/a.vpl')
        second = self.figure('work/geometry/figures/b.vpl')
        viewer = Mock(side_effect=[OSError('no display'), None])
        output = Mock()
        with patch.dict(preview.__globals__, {'show_figure': viewer, 'print': output}):
            self.assertEqual(preview(self.task, 'geometry'), 1)
        self.assertEqual(viewer.call_args_list, [call(first), call(second)])
        output.assert_any_call('Preview: PARTIAL (1/2)', flush=True)

    def test_no_figures_cannot_look_like_a_completed_preview(self):
        viewer = Mock()
        output = Mock()
        with patch.dict(preview.__globals__, {'show_figure': viewer, 'print': output}):
            self.assertEqual(preview(self.task, 'geometry'), 0)
        viewer.assert_not_called()
        self.assertTrue(output.call_args.args[0].startswith('Preview: NO_FIGURES'))

    def test_dedicated_viewer_times_out_or_keeps_its_exit_status(self):
        self.assertIsNone(run_viewer([sys.executable, '-c', 'import time; time.sleep(60)'], 0.1))
        self.assertEqual(run_viewer([sys.executable, '-c', 'raise SystemExit(4)'], 2), 4)


if __name__ == '__main__':
    unittest.main()
