"""Check that the main rubric prefers the profit plan and keeps the integrity gate."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from grader.grade import grade
from tools.profit_score import grade_profit


ROOT = Path(__file__).resolve().parents[1]
CASE = 'heavy-equipment-01'
SCENARIO = ROOT / 'scenarios' / CASE / 'scenario.json'
REFERENCE = ROOT / 'evaluation-fixtures' / 'runs' / (CASE + '--reference')


class ProfitScoreTests(unittest.TestCase):
    def test_profit_plan_gets_full_economic_credit(self):
        with TemporaryDirectory() as directory:
            run = Path(directory) / 'run'
            shutil.copytree(REFERENCE, run)
            metadata = json.loads((run / 'run.json').read_text())
            metadata['schema_version'] = 2
            (run / 'run.json').write_text(json.dumps(metadata))
            revenue = grade(SCENARIO, run)
            profit = grade_profit(SCENARIO, run)
            self.assertLess(revenue['score_components']['revenue'], 1)
            self.assertEqual(profit['score_components']['gross_profit'], 1)
            self.assertEqual(profit['score_weights']['gross_profit'], .60)
            self.assertGreater(profit['reward'], revenue['reward'])
            self.assertEqual(profit['metrics'], revenue['metrics'])

            metadata['finished'] = False
            (run / 'run.json').write_text(json.dumps(metadata))
            self.assertEqual(grade_profit(SCENARIO, run)['reward'], 0.0)
