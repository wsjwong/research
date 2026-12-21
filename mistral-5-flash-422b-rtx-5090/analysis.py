#!/usr/bin/env python3
"""Recompute medians from the 15 generation requests. No model or packages needed."""
import csv
from pathlib import Path
from statistics import median
import sys


def summarize(path):
    with path.open(newline='') as f:
        rows = list(csv.DictReader(f))
    cases = ('short', '8K', '32K', '64K', '128K')
    checks = ('capital', 'mult', 'colours', 'sea')
    expected = {('0', k) for k in checks} | {
        (str(r), k) for r in (1, 2, 3) for k in (*cases, 'longdoc')}
    if len(rows) != len(expected) or {(r['round'], r['case']) for r in rows} != expected:
        raise ValueError('Missing, duplicate or unexpected measurements')
    for row in rows:
        if row['case'] in checks + ('longdoc',):
            if row['passed'] not in ('0', '1'):
                raise ValueError('Missing upstream grade')
            continue
        n = int(row['output_tokens']) - 1  # tqLLM excludes the first token from decode
        rate = 1000 * n / float(row['decode_ms'])
        if n != 255 or abs(rate - float(row['tokens_s'])) > 0.00051:
            raise ValueError('Check output length and engine timing')
        row['mib'] = int(row['read_bytes']) / 2**20 / n
    print('input_tokens,first_s,tokens_s,min_tokens_s,max_tokens_s,read_mib_per_token,gpu_pct')
    for case in cases:
        subset = [row for row in rows if row['case'] == case]
        lengths = {row['input_tokens'] for row in subset}
        if len(lengths) != 1:
            raise ValueError('Inconsistent input lengths')
        rates = [float(row['tokens_s']) for row in subset]
        first, reads, gpu = (median(float(row[key]) for row in subset)
                             for key in ('first_s', 'mib', 'gpu_pct'))
        print(f'{lengths.pop()},{first:.3f},{median(rates):.3f},{min(rates):.3f},'
              f'{max(rates):.3f},{reads:.2f},{gpu:.2f}')
    for label, names in [('warm-up', checks), ('retrieval', ('longdoc',))]:
        tested = [r for r in rows if r['case'] in names]
        passes = sum(int(r['passed']) for r in tested)
        print(f'{label}: {passes}/{len(tested)}', file=sys.stderr)


if __name__ == '__main__':
    summarize(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('results.csv'))
