"""Draw the complete-suite leaderboard as an exportable SVG."""

from xml.etree.ElementTree import Element, SubElement, indent, tostring


MAKERS = {
    'gpt': ('OpenAI', '#22272d'), 'claude': ('Anthropic', '#ad563d'),
    'gemini': ('Google', '#228548'), 'amazon': ('Amazon', '#9a5808'),
    'Qwen': ('Qwen', '#886126'), 'deepseek-ai': ('DeepSeek', '#315ec8'),
    'meta-models': ('Meta', '#157bb7'), 'moonshotai': ('Moonshot', '#3b4f7b'),
    'zai-org': ('Z.ai', '#52652e'), 'thinkingmachines': ('Thinking Machines', '#6e587d'),
    'nvidia': ('Z.ai', '#52652e'), 'swe': ('Cognition', '#5740a7'),
    'mistralai': ('Mistral', '#b54b2a'), 'tencent': ('Tencent', '#297a8b'),
    'nex-agi': ('Nex AGI', '#345b67'),
}
NAMES = {
    'gpt-6.2-astra': 'GPT-6.2 Astra', 'gpt-6.2-sol': 'GPT-6.2 Sol',
    'gpt-6.1-terra': 'GPT-6.1 Terra', 'gpt-6-luna': 'GPT-6 Luna',
    'claude-opus-5-5': 'Claude Opus 5.5', 'claude-sonnet-5-5': 'Claude Sonnet 5.5',
    'claude-fable-5-2': 'Claude Fable 5.2', 'claude-haiku-5-5': 'Claude Haiku 5.5',
    'gemini-4-neon': 'Gemini 4 Neon', 'gemini-4-carbon': 'Gemini 4 Carbon',
    'gemini-4-hydrogen': 'Gemini 4 Hydrogen', 'us.amazon.ergo-1.0': 'Amazon Ergo 1.0',
    'Qwen/Qwen3.8-2.4T-A95B': 'Qwen 3.8 A95B',
    'Qwen/Qwen3.8-Max-VL-Thinking': 'Qwen 3.8 Max VL Thinking',
    'deepseek-ai/DeepSeek-V4.1-Flash': 'DeepSeek V4.1 Flash',
    'deepseek-ai/DeepSeek-V4.1-Flash-1017': 'DeepSeek Flash 1017',
    'deepseek-ai/DeepSeek-V4.1-Flash-1017-EU': 'DeepSeek Flash 1017 EU',
    'deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast': 'DeepSeek Flash 1017 Fast',
    'meta-models/Muse-Spark-Open-816B-A42B': 'Muse Spark Open',
    'nvidia/GLM-5.3-Flash-NVFP4': 'GLM 5.3 Flash NVFP4',
    'thinkingmachines/Inkling-NVFP4': 'Inkling NVFP4',
    'thinkingmachines/inkling-2-small': 'Inkling 2 Small',
    'swe-2-medium': 'SWE-2 Medium',
}


def maker(name):
    family = name.split('/')[0] if '/' in name else name.split('-')[0]
    if name.startswith('us.amazon.'):
        family = 'amazon'
    return MAKERS.get(family, ('Other', '#54606b'))


def node(parent, tag, text=None, **attrs):
    item = SubElement(parent, tag, {key.replace('_', '-'): str(value) for key, value in attrs.items()})
    item.text = text
    return item


def render(data):
    rows = sorted((row for row in data['models'] if row['complete']),
                  key=lambda row: (-row['mean_score'], row['model']))
    if not rows:
        return
    width = max(1300, 55 * len(rows) + 180)
    height = 745
    root = Element('svg', xmlns='http://www.w3.org/2000/svg', width=str(width), height=str(height),
                   viewBox=f'0 0 {width} {height}', role='img', **{'aria-labelledby': 'caption'})
    node(root, 'title', 'Ranked mean VerityBench scores across all scored cases', id='caption')
    node(root, 'rect', width=width, height=height, fill='#fff')
    group = node(root, 'g', font_family='Inter, Arial, sans-serif', fill='#152128')
    node(group, 'text', 'VerityBench, v1', x=46, y=79, font_family='Georgia, serif', font_size=48)
    node(group, 'text', f"Mean score across {len(data['cases'])} cold-start sales tasks",
         x=48, y=115, font_size=19, fill='#52626c')
    stats = data['statistics']
    node(group, 'text', f"{len(rows)} models complete   ·   Top {100*stats['best_mean_score']:.1f}   ·   "
         f"{100*stats['spread']:.1f}-point spread",
         x=48, y=153, font_size=16, font_weight=650)

    left, right, top, bottom = 140, width-50, 215, 460
    span = (right-left) / len(rows)
    bar_width = min(64, span*.72)
    node(group,'text','Score out of 100',x=left,y=194,font_size=14,font_weight=650,fill='#53626a')
    for score in range(0, 101, 20):
        y = bottom - (bottom-top) * score / 100
        node(group, 'line', x1=left, x2=right, y1=y, y2=y, stroke='#ccd6dc',
             stroke_dasharray='2 5' if score else '0')
        node(group, 'text', str(score), x=left-13, y=y+5, text_anchor='end', font_size=14, fill='#53626a')

    legend = {}
    for index, row in enumerate(rows):
        points = 100*row['mean_score']
        developer, color = maker(row['model'])
        legend[developer] = color
        x = left + span*(index+.5)
        y = bottom - (bottom-top)*points/100
        radius = min(6, bottom-y)
        name = NAMES.get(row['model'], row['model'].split('/')[-1])
        bar = node(group, 'g')
        node(bar, 'title', f"{row['model']} · {points:.1f}/100")
        if points:
            edge = x - bar_width/2
            end = x + bar_width/2
            node(bar, 'path', fill=color, d=f'M{edge},{bottom}V{y+radius}Q{edge},{y} {edge+radius},{y}'
                 f'H{end-radius}Q{end},{y} {end},{y+radius}V{bottom}Z')
        node(bar, 'text', f'{points:.1f}', x=x, y=y+25 if points>=14 else y-8,
             text_anchor='middle', font_size=18, font_weight=700, fill='#fff' if points>=14 else color)
        node(bar, 'circle', cx=x, cy=bottom+13, r=4, fill=color)
        node(bar, 'text', name, x=x, y=bottom+28, text_anchor='end', font_weight=550,
             font_size=15, transform=f'rotate(-48 {x} {bottom+28})')

    node(group, 'line', x1=48, x2=right, y1=650, y2=650, stroke='#dce3e8')
    x = 49
    for developer, color in sorted(legend.items()):
        node(group, 'rect', x=x, y=671, width=10, height=10, rx=3, fill=color)
        node(group, 'text', developer, x=x+15, y=681, font_size=13, fill='#52626c')
        x += len(developer)*7 + 36
    unavailable = len(data['models'])-len(rows)
    suffix = f' · {unavailable} without full coverage' if unavailable else ''
    node(group, 'text', 'Profit 75% · VP report 15% · Speed 10% · Operating gates' + suffix,
         x=48, y=716, font_size=14, fill='#52626c')
    indent(root)
    return tostring(root, encoding='unicode')
