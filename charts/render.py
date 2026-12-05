"""Refresh the v1 chart from scored trial records, with an optional PNG export."""
import argparse
import json
from pathlib import Path

CHARTS = Path(__file__).resolve().parent
PROVIDERS = {'openai': 'OpenAI', 'anthropic': 'Anthropic', 'google': 'Google', 'bedrock': 'Amazon'}
MODAL_DEVELOPERS = {'deepseek-ai': 'DeepSeek', 'nvidia': 'Z.ai', 'thinkingmachines': 'Thinking Machines'}


def write_data(records):
    rows = []
    for run in records:
        if not run['used_in_comparison'] or run['case_id'] != 'capacity-shortage-01':
            continue
        developer = PROVIDERS.get(run['provider']) or MODAL_DEVELOPERS.get(run['model'].split('/')[0], 'Modal')
        rows.append({'model': run['model'], 'mode': run['mode'], 'score': run['score'], 'developer': developer})
    rows.sort(key=lambda row: (row['mode'], row['model']))
    (CHARTS / 'data.js').write_text('window.VERITYBENCH_RESULTS = ' + json.dumps(rows, indent=2) + ';\n')


def export(browser_path):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_path, headless=True)
        page = browser.new_page(viewport={'width': 1560, 'height': 875}, device_scale_factor=2)
        page.goto((CHARTS / 'index.html').as_uri())
        main = page.locator('main')
        main.screenshot(path=str(CHARTS / 'veritybench-v1.png'), animations='disabled')
        page.emulate_media(media='screen')
        page.pdf(path=str(CHARTS / 'veritybench-v1.pdf'), width='1560px', height='875px',
                 print_background=True, page_ranges='1')
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stats', type=Path)
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--browser')
    args = parser.parse_args()
    write_data(json.loads(args.stats.read_text()))
    if args.export:
        export(args.browser)


if __name__ == '__main__':
    main()
