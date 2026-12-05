import argparse
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / 'scenarios'
PRACTICE_FILES = ('practice_outcome_only.md', 'practice_reason.md')
CASE_ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
BASE_IMAGE = 'docker.io/library/python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64'

TASK_CONFIG = '''version = "1.0"

[metadata]
category = "revenue"

[agent]
timeout_sec = {agent_timeout}

[verifier]
timeout_sec = 60

[environment]
workdir = "/app"
'''


def package_tasks(sources, grader, output, practice=None, *, agent_timeout=900):
    if not (grader / 'test.sh').is_file():
        raise ValueError(f'{grader} needs test.sh.')
    scenarios = sorted(
        path for path in sources.rglob('scenario.json')
        if not any(folder.startswith(('_', 'fixture-', 'practice-'))
                   for folder in path.relative_to(sources).parts[:-1])
    )
    if not scenarios:
        raise ValueError(f'No scenario.json files found under {sources}.')
    if practice is not None and not all((practice / name).is_file() for name in PRACTICE_FILES):
        raise ValueError(f'{practice} needs both practice transcripts.')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError(f'{output} already contains files. Choose an empty output directory.')
    oracle_registry = grader / 'oracles.json'
    oracles = json.loads(oracle_registry.read_text(encoding='utf-8')) if oracle_registry.is_file() else {}

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='.seller-tasks-', dir=output.parent) as temporary:
        staged = Path(temporary) / 'tasks'
        staged.mkdir()
        for source in scenarios:
            scenario = json.loads(source.read_text(encoding='utf-8'))
            case_id = scenario.get('case_id') if isinstance(scenario, dict) else None
            if not isinstance(case_id, str) or not CASE_ID.fullmatch(case_id):
                raise ValueError(f'{source} needs a lowercase, hyphenated case_id.')
            task = staged / case_id
            if task.exists():
                raise ValueError(f'Duplicate case_id {case_id}.')
            environment = task / 'environment'
            environment.mkdir(parents=True)
            (task / 'task.toml').write_text(TASK_CONFIG.format(agent_timeout=agent_timeout), encoding='utf-8')
            instruction = source.with_name('instruction.md')
            shutil.copyfile(instruction if instruction.exists() else ROOT / 'tools/instruction.md', task / 'instruction.md')
            shutil.copyfile(source, environment / 'scenario.json')
            dockerfile = f'FROM {BASE_IMAGE}\nWORKDIR /app\nCOPY scenario.json ./\n'
            if practice is not None:
                for name in PRACTICE_FILES:
                    shutil.copyfile(practice / name, environment / name)
                dockerfile += f'COPY {" ".join(PRACTICE_FILES)} ./\n'
            (environment / 'Dockerfile').write_text(dockerfile, encoding='utf-8')
            tests = task / 'tests'
            shutil.copytree(grader, tests, ignore=shutil.ignore_patterns('.git', '.env*', '__pycache__', '*.pyc'))
            shutil.copyfile(source, tests / 'scenario.json')
            if case_id in oracles:
                (tests / 'oracle.json').write_text(json.dumps(oracles[case_id], indent=2) + '\n', encoding='utf-8')
            test = tests / 'test.sh'
            if scenario.get('score_objective') == 'gross_profit':
                shutil.copyfile(ROOT / 'tools' / 'profit_score.py', tests / 'profit_score.py')
                shutil.copyfile(ROOT / 'tools' / 'round_two_score.py', tests / 'round_two_score.py')
                shutil.copyfile(ROOT / 'tools' / 'profit_verifier.sh', test)
            test.chmod(test.stat().st_mode | 0o100)
        staged.replace(output)
    return len(scenarios)


def main():
    parser = argparse.ArgumentParser(description='Package VerityBench scenarios as Valkyrie tasks.')
    parser.add_argument('--scenarios', type=Path)
    parser.add_argument('--grader', type=Path)
    parser.add_argument('--practice', type=Path, help='Opt into the feedback experiment with two practice transcripts.')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--smoke', action='store_true', help='Use the two-account smoke fixture and its verifier.')
    args = parser.parse_args()
    scenarios = SCENARIOS / 'fixture-two-account' if args.smoke else SCENARIOS
    grader = ROOT / 'grader'
    try:
        if not (args.smoke or args.scenarios or args.grader or args.practice):
            if __package__:
                from .build_benchmark_tasks import package_benchmark
            else:
                from build_benchmark_tasks import package_benchmark

            count = package_benchmark(args.output)
        else:
            count = package_tasks(args.scenarios or scenarios, args.grader or grader, args.output, args.practice)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    print(f'Packaged {count} task(s) in {args.output}.')


if __name__ == '__main__':
    main()
