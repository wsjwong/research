#!/usr/bin/env python3
"""Benchmark a dedicated local tqserve. Save measurements, never prompts or completions."""
import argparse
import csv
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
import random
import statistics
import subprocess
import sys
import threading
import time

# Each round includes all five sizes, then the upstream retrieval probe.
ORDERS = ((0, 8, 32, 64, 128), (128, 64, 32, 8, 0), (32, 0, 128, 8, 64))
FIELDS = ('utc', 'round', 'case', 'input_tokens', 'output_tokens', 'first_s',
          'decode_ms', 'tokens_s', 'read_bytes', 'gpu_samples', 'gpu_pct', 'passed')


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def essay(k):
    prefix = ''
    if k:
        rng = random.Random(43)
        numbers = ' '.join(str(rng.randrange(100, 1000)) for _ in range(k * 512))
        prefix = f'Light readings from a field survey: {numbers}\n'
    return (prefix + 'Write a detailed 2500-word article about the history of timekeeping '
            'at sea for a general audience. Include historical examples and explain the physics.')


def retrieval(gate):
    # Keep the upstream memo, question and grader. Only extend the repeated prose.
    _, question, grade = next(q for q in gate.QS if q[0] == 'longdoc')
    block = gate.FILLER * 260
    if question.count(block) != 1:
        raise ValueError('Unexpected longdoc template; check the tqLLM revision')
    return question.replace(block, gate.FILLER * 3972), grade


def read_bytes(pid):
    lines = Path(f'/proc/{pid}/io').read_text().splitlines()
    return int(next(line.split()[1] for line in lines if line.startswith('read_bytes:')))


def sample_gpu(stop, samples):
    while not stop.wait(2):
        result = subprocess.check_output(
            ['nvidia-smi', '--id=0', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'],
            timeout=8, text=True)
        samples.append(int(result.strip()))


def measure(port, pid, label, question, grade=None):
    request = dict(model='tqllm', messages=[dict(role='user', content=question)],
                   max_tokens=256 if grade is None else 64, temperature=0, stream=True,
                   reasoning_effort='low', reasoning_budget_tokens=0)
    body = json.dumps(request)
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=1800)
    parts, samples = [], []
    stop = threading.Event()
    thread = threading.Thread(target=sample_gpu, args=(stop, samples))
    first = None
    print(now(), label, flush=True)
    start = time.monotonic()
    try:
        conn.request('POST', '/v1/chat/completions', body, {'Content-Type': 'application/json'})
        with conn.getresponse() as response:
            if response.status != 200:
                raise RuntimeError(f'HTTP {response.status} from tqserve')
            for line in response:
                if not line.startswith(b'data: ') or line.strip() == b'data: [DONE]':
                    continue
                event = json.loads(line[6:])
                if 'error' in event:
                    raise RuntimeError('tqserve stream failed')
                text = event['choices'][0]['delta'].get('content')
                if text:
                    if first is None:
                        first = time.monotonic()
                        initial = read_bytes(pid)
                        thread.start()
                    if grade is not None:
                        parts.append(text)
                if 'timings' in event:
                    if first is None:
                        raise RuntimeError('No visible text')
                    reads = read_bytes(pid) - initial
                    t = event['timings']
                    break
            else:
                raise RuntimeError('No engine timings')
    finally:
        stop.set()
        if thread.ident is not None:
            thread.join()
        conn.close()
    return dict(case=label, input_tokens=t['prompt_n'], output_tokens=t['predicted_n'],
                first_s=round(first - start, 3), decode_ms=t['predicted_ms'],
                tokens_s=t['predicted_per_second'], read_bytes=reads, gpu_samples=len(samples),
                gpu_pct=round(statistics.mean(samples), 2) if samples else '',
                passed=int(grade(''.join(parts))) if grade is not None else '')


def run(port, pid, tq, output):
    sys.path.insert(0, str(tq.resolve() / 'tools'))
    import coherence_gate as gate
    doc, grade = retrieval(gate)
    read_bytes(pid)
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    conn.request('GET', '/health')
    health = json.load(conn.getresponse())
    conn.close()
    if health['context'] != 133120:
        raise ValueError('Expected a 133120-token server')
    with output.open('x', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
        writer.writeheader()

        def record(r, **row):
            writer.writerow(dict(utc=now(), round=r, **row))
            f.flush()

        for name, question, check in gate.QS[:4]:
            passed = check(gate.ask(f'http://127.0.0.1:{port}', question))
            record(0, case=name, passed=int(passed))
            if not passed:
                raise RuntimeError('Upstream warm-up check failed: ' + name)
        for r, order in enumerate(ORDERS, 1):
            for k in order:
                label = f'{k}K' if k else 'short'
                record(r, **measure(port, pid, label, essay(k)))
            record(r, **measure(port, pid, 'longdoc', doc, grade))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, required=True)
    parser.add_argument('--pid', type=int, required=True, help='PID of the local tqserve process')
    parser.add_argument('--tq', type=Path, required=True, help='Path to the pinned tqLLM checkout')
    parser.add_argument('--output', type=Path, default=Path('rerun.csv'))
    args = parser.parse_args()
    run(args.port, args.pid, args.tq, args.output)
