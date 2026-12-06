# Scale-Free Network Dynamics

**Barabási–Albert networks · Betweenness centrality · Bridge sweep**  
Independent computational research, May 2026. Reproduction package prepared December 2026.

`Python` · `NumPy` · `NetworkX` · `SciPy` · `Matplotlib` · `Graph Theory` · `Parameter Sweep` · `Statistical Analysis`

## Research question

How do the number and placement of inter-cluster connections affect the concentration of shortest-path betweenness centrality? This experiment provides a structural baseline for investigating potential network bottlenecks. It does not itself measure resilience under attacks or dynamic synchronization.

## Bridge sweep

Two BA graphs (50 nodes each, m=2, seeds 42 and 0) are initially disconnected. Add 0–15 inter-cluster edges using two strategies: deterministic degree-ranked hub-to-hub connections and randomized distinct node pairs (20 trials per bridge count; random seed 123). Each trial starts from an independent copy of the same base graph. The sweep computes normalized node betweenness centrality, Gini coefficient, Shannon entropy in nats, and the sum of the five highest BC values.

![Bridge sweep comparison](results/bridge_sweep.png)

In this particular graph pair, adding one fixed bridge increases maximum BC from 0.109 to 0.614. At 15 bridges the fixed and random mean maximum BC values are 0.275 and 0.265 respectively. The random strategy has a lower Gini coefficient at 15 bridges (0.725 versus 0.796). These are descriptive results for the chosen network realization, not general performance estimates.

## Reproduce

Tested with Python 3.13 in the reproduction environment. From the repository root:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/bridge_sweep.py --output-dir results
```

The script creates its output directory and produces trial-level CSV, summary CSV and a PNG. Run it with a different output directory to preserve the included results. The original notebook used a nonexistent absolute output directory, causing image saving to fail; the reproduction uses a configurable directory and English plot labels to avoid the original missing-glyph warnings.

## Evidence and verification

- `results/archived_2026-05_sweep.txt`: original numerical console output, with subsequent plotting error trace excluded.
- `results/trials.csv`: 336 evaluations (16 fixed + 320 random), regenerated in December 2026.
- `results/summary.csv`: 32 strategy/bridge-count conditions, including means and population standard deviations.
- `results/archive_comparison.csv`: 112 archived printed values compared with the rerun at three decimal places; all matched. The archived output did not print top-five BC sums or all metric standard deviations; those are new rerun outputs, not independently verified against the historical log.
- `tests/test_bridge_sweep.py`: two passing smoke tests for graph structure, repeatability, count and metric bounds.

## Scope and limitations

Only the bridge sweep is included. Earlier spatial network models, growth animations, and other notebooks are not part of this release. All conditions use one pair of base graph seeds. The zero-bridge baseline is disconnected; adding the first bridge changes connectivity itself. Entropy is not divided by its maximum; the top-five sum is not a fraction. BC concentration is a structural proxy, not evidence of actual traffic or vulnerability. Multiple network realizations, node-removal experiments, fractal characterization, and coupled-oscillator experiments remain outside the verified scope.

**Status:** Exploratory implementation / numerical experiments rerun / further validation pending.
