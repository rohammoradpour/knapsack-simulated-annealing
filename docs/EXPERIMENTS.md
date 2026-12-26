# Experimental methodology and provenance

## Current notebook snapshot

The input archive contains a saved notebook and an analytical dashboard with matching current summary values. These are the source of the README's headline results. The example uses 50 items, capacity 100, weights uniformly sampled as integers 1–20, values as integers 10–100, and dataset seed 42.

- Greedy sorts by value-to-weight ratio and accepts feasible items.
- DP fills a two-dimensional integer-capacity table and reconstructs an exact solution.
- SA starts at a seeded feasible random solution and proposes feasible removals, additions, or swaps. It records improving and non-improving accepted moves and cools geometrically. The default schedule has 1,379 levels and 689,500 proposals.
- The 30 independent trials use seeds 1–30. Sensitivity uses three trials per setting (seeds 0–2). Scalability uses five trials per size with dataset seed 42+n and SA seed 1000+10n+run.
- Quality = 100 × SA objective / DP optimum. Hit rate = 100 × exact optimum hits / trials.

## Recorded data

| File | Source and scope |
|---|---|
| `base_comparison.csv` | Saved notebook comparison and timing cells, displayed precision |
| `sa_30_runs_summary.csv` | Saved summary output for 30 trials (not individual timing records) |
| `sensitivity_summary.csv` | Saved notebook sensitivity output (three trials per setting) |
| `scalability_summary.csv` | Saved notebook scalability output (five trials per size) |
| `items.csv` | Original animation payload |
| `convergence.csv` | Temperature-end records extracted from the original event trace |
| `sa_animation_data.json` | Original full compact animation payload, 110,851 events |
| `notebook_experiment_output.txt` | Recorded notebook summary and validation output |

Current per-trial timing CSVs were absent from the source archive outside the older checkpoint directory. No missing trial timings, standard deviations, or unprinted values were invented. The notebook can recreate fresh per-trial data. Original recorded charts were extracted directly from the current analytical HTML.

## Earlier snapshots

The original archive also contains separate earlier records. These remain unchanged under `data/legacy/`:

- Three checkpoint CSVs, with original values and timing precision. The 30-run CSV reports 27/30 optimal hits. The legacy scalability CSV contains 10, 20, 30 and 50-item experiments.
- A backup analytical dashboard reporting 90% optimal hits; its displayed times should be interpreted as its own snapshot.
- A compressed original older event trace (`sa_dashboard_data.json.gz`), whose final value is 1,165. Its run is distinct from the current animation.

Do not combine these snapshots into one experiment. The compact dashboard JSON in the original ZIP duplicated the canonical animation history and was omitted; the same 110,851-event history is preserved.

## Supplementary experiments

The standalone four-algorithm Python script uses a separate 20-item, capacity-50 instance and 20 SA/Hill Climbing trials. Do not compare its objective values directly with the 50-item notebook.

The two supplied Persian PDFs document additional parameter sweeps and a high-capacity C++ comparison. They are retained as original reports. The corresponding supplementary C++ source and complete raw experiment data were not supplied in this archive, so this repository cannot independently reproduce those report-only claims.

## Limitations

- One benchmark instance and a small set of scalability instances cannot establish that SA always reaches the optimum.
- Timing depends on hardware, Python version, implementation, capacity, and experiment protocol.
- The primary DP implementation uses O(nW) memory; the supplementary high-capacity report instead describes a one-dimensional capacity-based DP.
- Sensitivity measurements with only three trials per configuration are exploratory.
- The notebook's displayed historical outputs are retained; reruns may differ.
- The original analytical dashboard conclusion was clarified to reflect the recorded 100% hit rates across the three current scalability sizes.

## Release preparation

The Python environment, IDE settings, Jupyter checkpoints, duplicate compact trace and obsolete dashboard generator were excluded. The earlier experimental CSVs and old trace were retained as separate archived data. The original slideshow was omitted from the public package because its metadata contained a personal email address and its media were unnecessary for reproducing the project. Original PDFs were retained after text and metadata checks. No new license was added.
