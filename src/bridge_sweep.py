"""Exploratory BA bridge sweep, adapted from the 2026-05-14 notebook."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from scipy.stats import entropy

METRICS = ('max_bc', 'bc_gini', 'bc_entropy', 'top5_bc_sum')


def base_graph(n=50, m=2, seed_a=42, seed_b=0):
    return nx.disjoint_union(nx.barabasi_albert_graph(n, m, seed=seed_a),
                             nx.barabasi_albert_graph(n, m, seed=seed_b))


def bc_metrics(graph):
    v = np.array(list(nx.betweenness_centrality(graph).values()))
    ordered = np.sort(v)
    total = ordered.sum()
    n = len(v)
    gini = 2 * np.sum(np.arange(1, n + 1) * ordered) / (n * total) - (n + 1) / n if total else 0.
    positive = v[v > 0]
    return dict(zip(METRICS, map(float, (v.max(), gini,
        entropy(positive / positive.sum()) if len(positive) > 1 else 0., ordered[-5:].sum()))))


def sweep(n=50, m=2, max_bridges=15, trials=20, seed_a=42, seed_b=0, seed_random=123):
    if not (1 <= m < n and 0 <= max_bridges <= n and trials >= 1):
        raise ValueError('Require 1 <= m < n, 0 <= max_bridges <= n, trials >= 1')
    base = base_graph(n, m, seed_a, seed_b)
    a, b = list(range(n)), list(range(n, 2*n))
    hubs_a = sorted(a, key=base.degree, reverse=True)
    hubs_b = sorted(b, key=base.degree, reverse=True)
    rng = np.random.default_rng(seed_random)
    rows = []
    for k in range(max_bridges + 1):
        graph = base.copy()
        graph.add_edges_from(zip(hubs_a[:k], hubs_b[:k]))
        rows.append(dict(strategy='fixed', bridges=k, trial=0, **bc_metrics(graph)))
    for k in range(max_bridges + 1):
        for trial in range(trials):
            graph = base.copy()
            added = attempts = 0
            while added < k and attempts < k * 10 + 100:
                u, v = int(rng.choice(a)), int(rng.choice(b))
                if not graph.has_edge(u, v):
                    graph.add_edge(u, v)
                    added += 1
                attempts += 1
            if added != k:
                raise RuntimeError('Could not sample requested distinct bridges')
            rows.append(dict(strategy='random', bridges=k, trial=trial, **bc_metrics(graph)))
    return rows


def summarize(rows):
    result = []
    for strategy in ('fixed', 'random'):
        for k in sorted({r['bridges'] for r in rows}):
            group = [r for r in rows if r['strategy'] == strategy and r['bridges'] == k]
            row = dict(strategy=strategy, bridges=k, trials=len(group))
            for metric in METRICS:
                values = [r[metric] for r in group]
                row[metric] = float(np.mean(values))
                row[metric + '_std'] = float(np.std(values))
            result.append(row)
    return result


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot(rows, path):
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), constrained_layout=True)
    labels = ['Maximum BC', 'Gini coefficient', 'Shannon entropy (nats)', 'Top-five BC sum']
    for ax, metric, label in zip(axes.flat, METRICS, labels):
        for strategy, legend in [('fixed', 'Fixed hub-to-hub'), ('random', 'Random (mean ± SD)')]:
            subset = [r for r in rows if r['strategy'] == strategy]
            k = [r['bridges'] for r in subset]
            y = np.array([r[metric] for r in subset])
            sd = np.array([r[metric + '_std'] for r in subset])
            line, = ax.plot(k, y, marker='o', ms=3, label=legend)
            if strategy == 'random':
                ax.fill_between(k, y-sd, y+sd, color=line.get_color(), alpha=.15)
        ax.set(xlabel='Number of inter-cluster bridges', ylabel=label)
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    fig.suptitle('BA bridge sweep — exploratory structural comparison')
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=Path('results'))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = sweep()
    summary = summarize(rows)
    write_csv(args.output_dir / 'trials.csv', rows)
    write_csv(args.output_dir / 'summary.csv', summary)
    plot(summary, args.output_dir / 'bridge_sweep.png')
    print(f'{len(rows)} evaluations; {len(summary)} strategy/bridge conditions')


if __name__ == '__main__':
    main()
