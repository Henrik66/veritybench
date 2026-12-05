"""Assemble the cold-start benchmark and its paired sales books."""

import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

if __package__:
    from .build_tasks import ROOT, SCENARIOS, package_tasks
    from .build_harder_tasks import check_oracle, harden
else:
    from build_tasks import ROOT, SCENARIOS, package_tasks
    from build_harder_tasks import check_oracle, harden


CAPACITY_VARIANTS = {'capacity-shortage-01': 2, 'capacity-shortage-01-b': 3}


def package_benchmark(output):
    """Include the standard and paired books, with no practice transcripts."""
    with TemporaryDirectory(prefix='veritybench-benchmark-') as directory:
        staging = Path(directory)
        grader = staging / 'grader'
        shutil.copytree(ROOT / 'grader', grader,
                        ignore=shutil.ignore_patterns('.git', '.env*', '__pycache__', '*.pyc'))
        registry = grader / 'oracles.json'
        oracles = json.loads(registry.read_text(encoding='utf-8'))
        for source in sorted(SCENARIOS.glob('*/scenario.json')):
            book = source.parent.name
            if book.startswith(('_', 'fixture-', 'practice-')) or book.endswith('-c'):
                continue
            if book in CAPACITY_VARIANTS:
                scenario = harden(source, CAPACITY_VARIANTS[book], realistic=True)
                case = scenario['case_id']
                oracles[case], _ = check_oracle(scenario)
            else:
                scenario = json.loads(source.read_text(encoding='utf-8'))
                case = scenario['case_id']

            destination = staging / 'scenarios' / case
            destination.mkdir(parents=True)
            (destination / 'scenario.json').write_text(json.dumps(scenario, indent=2) + '\n', encoding='utf-8')
            instruction = source.with_name('instruction.md')
            if instruction.is_file():
                shutil.copyfile(instruction, destination / instruction.name)
        registry.write_text(json.dumps(oracles, indent=2) + '\n', encoding='utf-8')
        return package_tasks(staging / 'scenarios', grader, output)
