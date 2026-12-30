"""Keep the processing and plotting skill sections aligned with the QC checklist."""

import re
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / ".pi" / "skills"
QC_CHECKLIST = SKILLS / "seismic-qc" / "references" / "stage-deliverables.md"
STAGES = ("geometry", "prestack", "velocity", "poststack", "report")
STAGE = re.compile(r"^#{2,3} \d+\. .*`([a-z]+)`$")
ITEM = re.compile(r"^#### `([a-z][a-z0-9-]*)`$")
ITEM_LINK = re.compile(r"^#### \[`([a-z][a-z0-9-]*)`\]\(([^)#]+)#([^)]*)\)$")


class StageDeliverablesTests(unittest.TestCase):
    def read_stages(self, path, pattern):
        stages = {}
        seen = set()
        stage = None
        for line in path.read_text(encoding="utf-8").splitlines():
            if match := STAGE.fullmatch(line):
                stage = match[1]
                self.assertNotIn(stage, stages, path)
                stages[stage] = []
            elif match := pattern.fullmatch(line):
                self.assertIsNotNone(stage, path)
                item = match[1]
                self.assertNotIn(item, seen, path)
                seen.add(item)
                stages[stage].append(item)
                if pattern is ITEM_LINK:
                    self.assertEqual((path.parent / match[2]).resolve(), QC_CHECKLIST)
                    self.assertEqual(match[3], item, path)
            elif line.startswith("#### "):
                self.fail(f"{path}: invalid deliverable heading: {line}")
        self.assertEqual(tuple(stages), STAGES, path)
        for stage, items in stages.items():
            self.assertTrue(items, f"{path}: empty stage {stage}")
        return stages

    def test_processing_and_plotting_match_qc_by_stage_and_item(self):
        expected = self.read_stages(QC_CHECKLIST, ITEM)
        for skill in ("seismic-processing", "seismic-plotting"):
            with self.subTest(skill=skill):
                actual = self.read_stages(SKILLS / skill / "SKILL.md", ITEM_LINK)
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
