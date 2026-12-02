#!/usr/bin/env python3
"""V100-162 harness: generated tests vs reference tests under mutmut.

For each corpus module:
  1. ask the model to write pytest tests for the module source,
  2. validate: test functions that fail on the unmutated module are dropped
     (the count of dropped functions is recorded),
  3. run mutmut with the surviving generated tests and with the reference tests,
  4. record mutation score, coverage and timings.
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

MUT = '/root/venvs/mut/bin/mutmut'
PY = '/root/venvs/mut/bin/python'
WORK = Path('/root/v162/work')

SYSTEM = (
    'You are a senior Python test engineer. Write pytest tests for the module below. '
    'Output only Python code, no markdown fences, no explanation. '
    'The module must be imported with `import mod` and called as `mod.<function>`. '
    'Cover every function, including edge cases and error branches.'
)

def chat(base_url, model, prompt, max_tokens=1600, timeout=600):
    body = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': prompt},
        ],
        'temperature': 0.0,
        'max_tokens': max_tokens,
        'chat_template_kwargs': {'enable_thinking': False},
    }
    req = urllib.request.Request(
        base_url.rstrip('/') + '/v1/chat/completions',
        data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    ch = d['choices'][0]
    return ch['message'].get('content') or '', ch.get('finish_reason'), d.get('usage', {})

def strip_fences(text):
    t = text.strip()
    t = re.sub(r'^```[a-zA-Z]*\n', '', t)
    t = re.sub(r'\n```\s*$', '', t)
    if t.startswith('```'):
        t = t.split('\n', 1)[-1]
    if t.rstrip().endswith('```'):
        t = t.rstrip()[:-3]
    return t.strip() + '\n'

def write_case(d, module_src, test_src):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    (d / 'mod.py').write_text(module_src, encoding='utf-8', newline='\n')
    (d / 'test_mod.py').write_text(test_src, encoding='utf-8', newline='\n')
    (d / 'pyproject.toml').write_text(
        '[tool.mutmut]\nsource_paths = ["mod.py"]\n'
        'pytest_add_cli_args = ["-x", "-q", "-p", "no:cacheprovider"]\n',
        encoding='utf-8', newline='\n')
    return d

def run_pytest(d, cov=False):
    cmd = [PY, '-m', 'pytest', '-q', '--tb=no', '-p', 'no:cacheprovider']
    if cov:
        cmd += ['--cov=mod', '--cov-report=term-missing']
    cmd += ['test_mod.py']
    p = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=300)
    out = p.stdout + p.stderr
    cov_pct = None
    m = re.search(r'mod\.py\s+(\d+)\s+(\d+)\s+(\d+)%', p.stdout)
    if m:
        cov_pct = int(m.group(3))
    failed = re.findall(r'^(?:FAILED|ERROR) \S+::(\w+)', out, re.M)
    return p.returncode, failed, cov_pct, out[-700:]

def drop_functions(src, names):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    lines = src.splitlines(keepends=True)
    kill = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            start = node.lineno - 1
            if node.decorator_list:
                start = min(d.lineno for d in node.decorator_list) - 1
            kill.append((start, node.end_lineno))
    out, last = [], 0
    for a, b in sorted(kill):
        out.extend(lines[last:a])
        last = b
    out.extend(lines[last:])
    return ''.join(out)

def n_tests(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return 0
    return sum(1 for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith('test'))

def run_mutmut(d, timeout=900):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    t0 = time.time()
    p = subprocess.run([MUT, 'run', '--max-children', '4'], cwd=d, capture_output=True,
                       text=True, timeout=timeout, env=env)
    dt = time.time() - t0
    r = subprocess.run([MUT, 'results', '--all', 'true'], cwd=d, capture_output=True,
                       text=True, timeout=120, env=env)
    status = {}
    for line in r.stdout.splitlines():
        m = re.match(r'\s+(\S+):\s+(\w+)', line)
        if m:
            status[m.group(1)] = m.group(2)
    counts = {}
    for s in status.values():
        counts[s] = counts.get(s, 0) + 1
    return counts, dt, p.returncode, (p.stdout + p.stderr)[-400:]

def score(c):
    if not c:
        return None
    killed = c.get('killed', 0) + c.get('timeout', 0)
    tot = sum(v for k, v in c.items() if k not in ('not', 'skipped'))
    return round(killed / tot, 3) if tot else None

def one(base_url, model, rec, out_dir):
    tid = rec['task_id']
    prompt = ('Module source:\n```python\n' + rec['module'] + '```\n\n'
              'Write the test file now.')
    res = {'task_id': tid}
    t0 = time.time()
    try:
        text, fin, usage = chat(base_url, model, prompt)
    except Exception as e:  # noqa: BLE001
        res.update(error=f'gen:{e}', sec=round(time.time() - t0, 1))
        return res
    res.update(gen_sec=round(time.time() - t0, 1), finish=fin,
               gen_tokens=usage.get('completion_tokens'))
    gen_tests = strip_fences(text)
    res['gen_chars'] = len(gen_tests)
    (out_dir / f'gen_{tid}.py').write_text(gen_tests, encoding='utf-8', newline='\n')
    total_tests = n_tests(gen_tests)
    res['tests_total'] = total_tests
    if total_tests == 0:
        res.update(error='no_test_functions')
        return res

    dg = write_case(WORK / f'{tid}_gen', rec['module'], gen_tests)
    rc, failed, cov, log = run_pytest(dg, cov=True)
    res['strict_rc'] = rc
    res['strict_failed'] = failed
    rounds = 0
    dropped = 0
    while failed and rounds < 4:
        rounds += 1
        gen_tests = drop_functions(gen_tests, set(failed))
        dropped += len(failed)
        dg = write_case(WORK / f'{tid}_gen', rec['module'], gen_tests)
        rc, failed, cov, log = run_pytest(dg, cov=True)
    if rounds:
        res['tests_dropped'] = dropped
        res['repair_rounds'] = rounds
    if failed:
        res['still_failing'] = failed
    kept = n_tests(gen_tests)
    res['tests_kept'] = kept
    res['gen_cov_pct'] = cov
    if rc != 0 or kept < 2:
        res['gen_rc'] = rc
        res['error'] = 'gen_tests_unusable'
        res['gen_log'] = log[-300:]
        res['gen_mut'] = None
        res['gen_score'] = None
    else:
        cg, tg, _, mlog = run_mutmut(dg)
        res['gen_mut'] = cg
        res['gen_mut_sec'] = round(tg, 1)
        res['gen_score'] = score(cg)
        res['gen_mut_log'] = mlog[-200:]

    dr = write_case(WORK / f'{tid}_ref', rec['module'], rec['ref_tests'])
    rcr, rfail, covr, rlog = run_pytest(dr, cov=True)
    res['ref_rc'] = rcr
    res['ref_cov_pct'] = covr
    if rcr != 0:
        res['ref_failed'] = rfail
        res['ref_err'] = rlog[-300:]
        res['ref_mut'] = None
        res['ref_score'] = None
    else:
        cr, tr, _, _ = run_mutmut(dr)
        res['ref_mut'] = cr
        res['ref_mut_sec'] = round(tr, 1)
        res['ref_score'] = score(cr)
    res['sec'] = round(time.time() - t0, 1)
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base-url', required=True)
    ap.add_argument('--model', required=True)
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--offset', type=int, default=0)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    data = [json.loads(l) for l in Path('/srv/media/night/v100_162_dataset.jsonl')
            .read_text(encoding='utf-8').splitlines() if l.strip()]
    data = data[args.offset:]
    if args.limit:
        data = data[:args.limit]
    out_dir = Path(args.out).parent / 'gen'
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(args.out, 'a', encoding='utf-8', newline='\n') as f:
        for i, rec in enumerate(data, 1):
            res = one(args.base_url, args.model, rec, out_dir)
            f.write(json.dumps(res, ensure_ascii=False) + '\n')
            f.flush()
            print(f'{i}/{len(data)} tid={res["task_id"]} '
                  f'gen={res.get("gen_score")} ref={res.get("ref_score")} '
                  f'kept={res.get("tests_kept")}/{res.get("tests_total")} '
                  f'cov={res.get("gen_cov_pct")} '
                  f'err={res.get("error", "-")} {res.get("sec")}s '
                  f'elapsed={int(time.time() - t0)}s', flush=True)
    print('HARNESS_DONE', len(data), int(time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
