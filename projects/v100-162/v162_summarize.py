#!/usr/bin/env python3
"""Aggregate V100-162 results: mutation scores, coverage, correlation."""
import json
import statistics as st
import sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else '/srv/media/night/v100_162_results.jsonl')
out = Path(sys.argv[2] if len(sys.argv) > 2 else '/srv/media/night/v100_162_summary.json')

rows = [json.loads(l) for l in src.read_text(encoding='utf-8').splitlines() if l.strip()]
print('rows', len(rows))

def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 3) if xs else None

def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(st.mean(xs), 3) if xs else None

def spearman(xs, ys):
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 5:
        return None
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    a = rank([p[0] for p in pairs])
    b = rank([p[1] for p in pairs])
    n = len(pairs)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return round(num / den, 3) if den else None

gen_s = [r.get('gen_score') for r in rows]
ref_s = [r.get('ref_score') for r in rows]
gen_c = [r.get('gen_cov_pct') for r in rows]

errors = {}
for r in rows:
    e = r.get('error')
    if e:
        errors[e] = errors.get(e, 0) + 1

paired = [(g, f) for g, f in zip(gen_s, ref_s) if g is not None and f is not None]
deltas = [round(g - f, 3) for g, f in paired]

summary = {
    'card': 'V100-162',
    'modules_total': len(rows),
    'gen_scored': sum(1 for x in gen_s if x is not None),
    'ref_scored': sum(1 for x in ref_s if x is not None),
    'paired': len(paired),
    'errors': errors,
    'gen_score_median': med(gen_s),
    'gen_score_mean': mean(gen_s),
    'ref_score_median': med(ref_s),
    'ref_score_mean': mean(ref_s),
    'gen_score_ge_0_5': sum(1 for x in gen_s if x is not None and x >= 0.5),
    'ref_score_ge_0_5': sum(1 for x in ref_s if x is not None and x >= 0.5),
    'gen_cov_median': med(gen_c),
    'ref_cov_median': med([r.get('ref_cov_pct') for r in rows]),
    'delta_median': med(deltas),
    'delta_mean': mean(deltas),
    'gen_better': sum(1 for d in deltas if d > 0),
    'gen_worse': sum(1 for d in deltas if d < 0),
    'gen_equal': sum(1 for d in deltas if d == 0),
    'spearman_score_cov': spearman(gen_s, gen_c),
    'spearman_gen_ref': spearman(list(zip(*paired))[0] if paired else [], list(zip(*paired))[1] if paired else []),
    'tests_dropped_total': sum(r.get('tests_dropped', 0) or 0 for r in rows),
    'tests_kept_total': sum(r.get('tests_kept', 0) or 0 for r in rows),
    'mutants_total': sum(sum((r.get('gen_mut') or {}).values()) for r in rows),
}
out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(summary, indent=2, ensure_ascii=False))
