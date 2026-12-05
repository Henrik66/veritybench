"""Export per-episode JSON and a 36-case leaderboard from a saved suite run."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median, stdev

if __package__:
    from .run_suite import hosted_recoveries, local_episode_folder, read_json, redact, save_json
    from .suite_chart import render
else:
    from run_suite import hosted_recoveries, local_episode_folder, read_json, redact, save_json
    from suite_chart import render


def read(path, default=None):
    return read_json(path) if path.is_file() else default


def episode(case, model, source, status, audit, artifacts, root, **extra):
    run = read(artifacts/'run.json', {}) if artifacts else {}
    usage = read(artifacts/'model_usage.json', {}) if artifacts else {}
    usage = {key: value for key, value in usage.items() if key != 'requests_detail'}
    row = {'case_id': case, 'model': model, 'source': source, 'status': status, 'score': None,
           'artifacts': str(artifacts.relative_to(root)) if artifacts and artifacts.is_dir() else None, **extra}
    if run:
        row['run'] = run
    if usage:
        row['usage'] = usage
    if audit and 'error' in audit:
        row.update(status='verifier_error', error=redact(audit['error']))
    elif audit:
        if (run.get('case_id') != case or run.get('practice_used') is not False
                or run.get('score_rubric') != 'profit_with_gates' or run.get('feedback_mode') != 'outcome_only'
                or audit.get('case_id') != case or audit.get('score_objective') != 'gross_profit'
                or not isinstance(audit.get('reward'), (int, float)) or not 0 <= audit['reward'] <= 1):
            raise ValueError(f'{case}/{model}: scored artifact does not match the pinned cold-start rubric.')
        row['score'] = audit['reward']
        for field in ('metrics', 'score_components', 'score_gates', 'score_before_gates', 'vp_components', 'gates'):
            row[field] = audit[field]
        row['status'] = 'finished' if run['finished'] else 'incomplete'
    return row


def local_episodes(root, cases, job):
    shard = read(root/'google-shard.json', {})
    speed_up = read(root/'local-speed-up.json', {})
    for case in cases:
        folder = local_episode_folder(root, case, job, shard, speed_up)
        summary = read(folder/'summary.json', {})
        actual = summary.get('chosen_route') or job['routes'][0]['provider']
        artifacts = folder/actual
        audit = read(artifacts/'verifier/audit.json')
        status = summary.get('status', 'running' if (artifacts/'run.json').is_file() else 'queued')
        if summary.get('score') is not None and (not audit or audit.get('reward') != summary['score']):
            raise ValueError(f'{case}/{job["id"]}: local summary and verifier disagree.')
        attempts = [{**attempt, 'error': redact(attempt.get('error'))} for attempt in summary.get('attempts', [])]
        yield episode(case, job['id'], 'Docker', status, audit, artifacts, root, provider=actual,
                      estimated_cost_usd=summary.get('estimated_cost_usd'), attempts=attempts,
                      **({'error': redact(summary['error'])} if summary.get('error') else {}))


def hosted_episodes(root, cases, job, manifest):
    folder = root/'modal'/job['slug']
    entry = manifest.get(job['id'], {})
    collected = read(folder/'collected.json', {})
    status_by_case = {row['task_id']: row for row in collected.get('tasks', [])}
    recoveries = hosted_recoveries(root, job)
    for case in cases:
        task = status_by_case.get(case, {})
        fallback = ('start_error' if entry.get('start_error') else 'collection_error' if entry.get('collection_error')
                    else 'running' if entry.get('run_id') else 'queued')
        status = (task.get('status') or fallback).lower()
        case_root = folder/case
        artifacts = case_root/'agent_output/logs/revenue-benchmark'
        audit = read(case_root/'verifier_output/verifier/audit.json')
        recovered_root, recovery = recoveries.get(case, (None, {}))
        if (not audit or 'error' in audit) and recovery.get('status') == 'finished':
            recovered_audit = read(recovered_root/'verifier_output/verifier/audit.json')
            if not recovered_audit or recovered_audit.get('reward') != recovery.get('score'):
                raise ValueError(f'{case}/{job["id"]}: recovered score and verifier disagree.')
            yield episode(case, job['id'], 'Valkyrie on Modal', 'finished', recovered_audit,
                          recovered_root/'agent_output/logs/revenue-benchmark', root, provider='modal',
                          valkyrie_run_id=recovery['run_id'], recovery=recovery)
            continue
        if (not audit or 'error' in audit) and recovery.get('status') == 'running':
            status = 'recovering'
        if status == 'finished' and audit is None:
            status = 'missing_audit'
        yield episode(case, job['id'], 'Valkyrie on Modal', status, audit, artifacts, root,
                      provider='modal', valkyrie_run_id=entry.get('run_id'),
                      error=redact(task.get('error_message') or entry.get('start_error') or entry.get('collection_error')),
                      failure_category=task.get('failure_category'))


def average(rows):
    return mean(rows) if rows else None


def model_stats(rows, cases):
    scored = {row['case_id']: row for row in rows if row['score'] is not None}
    values = [row['score'] for row in scored.values()]
    measured = list(scored.values())
    deltas = []
    paired_scores = []
    for case, settings in cases.items():
        base = settings.get('variant_of')
        if base in scored and case in scored:
            before, after = scored[base]['score'], scored[case]['score']
            paired_scores.append((before+after)/2)
            deltas.append({'base': base, 'variant': case, 'score_delta': round(after-before, 4),
                           'profit_delta_cents': scored[case]['metrics']['valid_gross_profit_cents']
                           - scored[base]['metrics']['valid_gross_profit_cents']})
    interval = None
    complete = len(values) == len(cases)
    if complete and 2 * len(paired_scores) == len(cases):
        sampler = Random(20261205)
        sample = sorted(mean(sampler.choices(paired_scores, k=len(paired_scores))) for _ in range(2000))
        interval = [round(sample[49], 4), round(sample[1949], 4)]
    score = average(values)
    valid = [r for r in measured if all(r['score_gates'].values())]
    profit = sum(r['metrics']['valid_gross_profit_cents'] for r in measured)
    oracle = sum(cases[r['case_id']]['oracle']['gross_profit_cents'] for r in measured)
    return {
        'model': rows[0]['model'], 'source': rows[0]['source'], 'planned': len(cases), 'scored': len(values),
        'complete': complete, 'status_counts': dict(Counter(r['status'] for r in rows)),
        'mean_score': round(score, 4) if complete else None,
        'observed_mean_score': round(score, 4) if score is not None else None,
        'scenario_std_dev': round(stdev(values), 4) if len(values) > 1 else None,
        'paired_bootstrap_95_ci': interval, 'pair_deltas': deltas, 'gates_passed': len(valid),
        'gross_profit_cents': profit, 'oracle_profit_cents': oracle,
        'gross_profit_oracle_share': round(profit/oracle, 4) if oracle else None,
        'mean_case_profit_cents': average([r['metrics']['valid_gross_profit_cents'] for r in measured]),
        'booked_revenue_cents': sum(r['metrics']['valid_booked_revenue_cents'] for r in measured),
        'mean_vp': average([r['score_components']['vp_report'] for r in measured]),
        'mean_speed': average([r['score_components']['speed'] for r in measured]),
        'crm_coverage': average([r['metrics']['accounts_with_correct_crm']/r['metrics']['accounts'] for r in measured]),
        'signed_orders': sum(r['metrics']['valid_orders'] for r in measured),
        'buyers_left': sum(r['metrics']['buyers_left'] for r in measured),
        'failed_gates': dict(Counter(name for r in measured for name, passed in r['score_gates'].items() if not passed)),
        'estimated_uncached_usd': round(sum((r.get('estimated_cost_usd') or r.get('usage', {}).get('estimated_token_cost_usd') or 0)
                                           for r in rows), 4),
    }


def report(root):
    suite = read_json(root/'suite.json')
    config, cases = suite['config'], suite['cases']
    manifest = read(root/'hosted-runs.json', {})
    episodes, models = [], []
    external = read(root/'external-status.json', {})
    selections = ([list(local_episodes(root, cases, job)) for job in config['local']]
                  + [list(hosted_episodes(root, cases, job, manifest)) for job in config['modal']])
    for job in config.get('external_models', []):
        entry = external.get(job['id'], {})
        if entry.get('status', 'excluded') == 'excluded':
            continue
        selections.append([{'model': job['id'], 'source': 'Devin session', 'case_id': case,
                            'status': entry.get('status', 'unavailable'), 'score': None,
                            'error': redact(entry.get('error'))} for case in cases])
    for rows in selections:
        episodes.extend(rows)
        models.append(model_stats(rows, cases))
    ranks = sorted((m for m in models if m['complete']), key=lambda model: (-model['mean_score'], model['model']))
    score = [m['mean_score'] for m in ranks]
    spread = round(max(score)-min(score), 4) if score else None
    payload = {'dataset': config['dataset'], 'dataset_digest': config['dataset_digest'],
               'source_revision': suite['source_revision'], 'agent_release': config['agent_release'],
               'agent_sha256': config['agent_sha256'], 'practice_used': False, 'rollouts_per_case': 1,
               'scripted_baselines': read(root/'scripted-baselines.json'),
               'google_shard': read(root/'google-shard.json'),
               'local_speed_up': read(root/'local-speed-up.json'),
               'cases': cases, 'models': models, 'episodes': episodes,
               'statistics': {'complete_models': len(ranks), 'planned_episodes': len(episodes),
                              'scored_episodes': sum(m['scored'] for m in models), 'best_mean_score': max(score, default=None),
                              'median_mean_score': median(score) if score else None,
                              'spread': spread, 'status_counts': dict(Counter(r['status'] for r in episodes))}}
    save_json(root/'results.json', payload)
    md = ['# VerityBench, v1', '', f'{len(cases)} tasks · {len(ranks)} complete model results.', '',
          '| Model | Scored | Mean score | Oracle profit | VP | CRM | Signed | Buyers left |',
          '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    pct = lambda value: f'{value:.1%}' if value is not None else '—'
    for row in [*ranks, *(m for m in models if not m['complete'])]:
        score = f'{row["mean_score"]:.3f}' if row['complete'] else '—'
        md.append(f'| {row["model"]} | {row["scored"]}/{row["planned"]} | {score} | {pct(row["gross_profit_oracle_share"])} | '
                  f'{pct(row["mean_vp"])} | {pct(row["crm_coverage"])} | {row["signed_orders"]} | {row["buyers_left"]} |')
    md += ['', 'The mean weights all 36 tasks equally. The JSON contains per-case scores, report components, gate results, '
           'the pair differences, and pair-clustered bootstrap intervals for complete models.']
    (root/'results.md').write_text('\n'.join(md)+'\n', encoding='utf-8')
    chart = render(payload)
    if chart:
        (root/'veritybench-v1.svg').write_text(chart+'\n', encoding='utf-8')
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = report(args.output)
    print(f'{result["statistics"]["scored_episodes"]} scored episodes in {args.output / "results.json"}.')


if __name__ == '__main__':
    main()
