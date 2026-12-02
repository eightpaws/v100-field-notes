#!/usr/bin/env python3
"""Build the V100-162 corpus: 200 MBPP tasks as modules with reference tests."""
import json
import random
import textwrap
from pathlib import Path

SRC = Path('/srv/media/ai-cache/eval/mbpp.jsonl')
OUT = Path('/srv/media/night/v100_162_dataset.jsonl')
N = 200
SEED = 162

rows = []
for line in SRC.read_text(encoding='utf-8').splitlines():
    line = line.strip()
    if not line:
        continue
    try:
        d = json.loads(line)
    except json.JSONDecodeError:
        continue
    code = d.get('code') or ''
    tests = d.get('test_list') or []
    text = d.get('text') or ''
    if not code.strip() or not tests or not text.strip():
        continue
    tid = d.get('task_id')
    if tid is None:
        continue
    rows.append({'task_id': tid, 'text': text.strip(), 'code': code, 'tests': tests})

rows.sort(key=lambda r: int(r['task_id']))
print('usable tasks:', len(rows))
random.seed(SEED)
pick = rows if len(rows) <= N else random.sample(rows, N)
pick.sort(key=lambda r: int(r['task_id']))

def ref_test_src(tests):
    out = ['from mod import *  # noqa: F401,F403', '', '']
    for i, a in enumerate(tests):
        body = textwrap.indent(a.strip(), '    ')
        out.append(f'def test_ref_{i}():')
        out.append(body)
        out.append('')
    return '\n'.join(out)

with OUT.open('w', encoding='utf-8', newline='\n') as f:
    for r in pick:
        mod = r['code'].replace('\r\n', '\n')
        if not mod.endswith('\n'):
            mod += '\n'
        rec = {
            'task_id': r['task_id'],
            'prompt': r['text'],
            'module': mod,
            'ref_tests': ref_test_src(r['tests']),
            'n_ref_tests': len(r['tests']),
        }
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')

print('written', OUT, 'n=', len(pick))
print('module lines: min/median/max',
      min(len(r['code'].splitlines()) for r in pick),
      sorted(len(r['code'].splitlines()) for r in pick)[len(pick) // 2],
      max(len(r['code'].splitlines()) for r in pick))
