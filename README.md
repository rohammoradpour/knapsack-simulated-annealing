# 0/1 Knapsack Optimization

**Simulated Annealing · Dynamic Programming · Greedy · Hill Climbing**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Notebook-Jupyter-F37626?logo=jupyter&logoColor=white)](Knapsack_Complete_Project.ipynb)
[![Status](https://img.shields.io/badge/Study-Experimental-2EA44F)](docs/EXPERIMENTS.md)

An academic optimization project investigating the 0/1 knapsack problem through a reproducible Python implementation of Simulated Annealing (SA), an exact Dynamic Programming (DP) reference, and a ratio-based Greedy baseline. A separate experiment includes Hill Climbing.

## Highlights

- Reproducible, seeded problem instances and stochastic trials.
- Feasible add, remove, and swap moves with geometric cooling.
- Exact DP reference for measuring solution quality.
- Repeated trials, timing comparisons, sensitivity analysis, and scalability experiments.
- Interactive replay of 110,851 recorded events and an analytical dashboard.
- Original experimental notebook, recorded results, and automated integrity checks.

## Problem formulation

For items with integer weights wᵢ and values vᵢ, select a binary vector x to maximize total value subject to capacity W.

$$
\max_{x_i\in\{0,1\}} \sum_{i=1}^{n} v_i x_i
\quad\text{subject to}\quad
\sum_{i=1}^{n} w_i x_i \le W
$$

For SA, when a feasible neighbor has objective change Δ, it is accepted when Δ ≥ 0, or otherwise with probability exp(Δ/T). Temperature is updated as T ← αT.

## Recorded results

The **supplied final notebook snapshot** uses 50 items, capacity 100, and dataset seed 42. The default SA configuration uses T₀ = 100, α = 0.995, Tₘᵢₙ = 0.1, and 500 proposals per temperature level.

| Algorithm | Value | Weight | Quality | Mean runtime (ms) |
|---|---:|---:|---:|---:|
| Greedy | 1,182 | 100 | 100% | 0.0111 |
| Dynamic Programming | 1,182 | 100 | 100% | 0.8356 |
| Simulated Annealing | 1,182 | 100 | 100% | 7,501.33 |

Greedy and DP timings are means of 1,000 repetitions. SA timing is averaged across 30 trials.

### SA across 30 independent runs

| Metric | Recorded value |
|---|---:|
| Optimal hits | 30 / 30 |
| Best / worst | 1,182 / 1,182 |
| Mean / median | 1,182 / 1,182 |
| Population standard deviation | 0 |
| Mean quality | 100% |
| Mean execution time | 7.5013 s |

These values describe one historical notebook run on its original machine. They are empirical observations and do not guarantee optimality on other instances. A previous checkpoint experiment had 27 optimal hits in 30 trials, and its raw CSVs are archived separately.

### Convergence and scalability

![Best objective versus annealing temperature stage](docs/figures/convergence.png)

![Recorded scalability experiment](docs/figures/scalability.png)

| Items | Capacity | Greedy | DP optimum | SA best | SA hits |
|---:|---:|---:|---:|---:|---:|
| 50 | 195 | 1,956 | 1,974 | 1,974 | 5 / 5 |
| 60 | 268 | 2,477 | 2,493 | 2,493 | 5 / 5 |
| 70 | 296 | 2,819 | 2,824 | 2,824 | 5 / 5 |

The scalability datasets use independent seeds and capacities equal to 40% of total item weight, rounded down. DP was substantially faster on the base dataset. The supplementary high-capacity report studies a different implementation and workload.

[Full experimental methodology, caveats, and data provenance](docs/EXPERIMENTS.md)

## Dashboards

- [Analytical dashboard](docs/dashboards/Knapsack_SA_Dashboard.html) — original charts and tables.
- [Animated dashboard](docs/dashboards/Knapsack_SA_Animated_Dashboard.html) — replay the recorded SA moves, inspect selected items, temperature and best score.
- [All five original charts](docs/figures/)
- [Supplementary reports (Persian)](docs/reports/)

Open the HTML files locally in a browser. To serve them locally from the repository root, run `python -m http.server 8000` and visit [localhost:8000/docs/](http://localhost:8000/docs/).

## Quick start

Python 3.10 or later is recommended. The notebook was originally saved using Python 3.14.5.

```bash
git clone https://github.com/rohammoradpour/knapsack-simulated-annealing.git
cd knapsack-simulated-annealing
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies, verify the recorded data and run the primary notebook:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m jupyter notebook Knapsack_Complete_Project.ipynb
```

Run all notebook cells from the repository root to regenerate the experiments. New CSV, HTML and JSON exports are written to the ignored `outputs/` directory, so recorded results remain unchanged. The full experiment runs many stochastic trials and can take several minutes.

### Other commands

```bash
# Rebuild the interactive dashboard from the original recorded trace
python scripts/create_animated_dashboard.py

# Rebuild from a newly generated trace
python scripts/create_animated_dashboard.py --input outputs/sa_animation_data.json --output outputs/animated_dashboard.html

# Separate four-algorithm benchmark (Greedy, DP, SA, Hill Climbing)
python scripts/four_algorithms_comparison.py
```

## Repository layout

```text
.
├── Knapsack_Complete_Project.ipynb
├── src/                     # Reusable original algorithm functions
├── scripts/                 # Dashboard generator and four-algorithm experiment
├── tests/                   # Algorithm and recorded-data checks
├── data/
│   ├── recorded/            # Final notebook summaries and canonical event trace
│   └── legacy/              # Earlier experimental snapshots
├── docs/
│   ├── dashboards/          # Standalone analytical and animated HTML
│   ├── figures/             # Original experimental plots
│   └── reports/             # Original supplementary Persian PDF reports
├── requirements.txt
└── .gitignore
```

## Algorithms

| Method | Role | Typical cost |
|---|---|---|
| Greedy | Fast value-to-weight ratio baseline | O(n log n) time |
| Dynamic Programming | Exact optimum for integer capacity | O(nW) time and space in this implementation |
| Simulated Annealing | Stochastic optimization | Depends on the cooling schedule, proposals, and neighbor implementation |
| Hill Climbing | Separate local-search baseline | Depends on steps and neighbor evaluations |

## Credits and usage

Academic group project developed for an Artificial Intelligence course at the University of Arak. The original source contains Persian comments and the supplementary reports are in Persian. No open-source license has been assigned pending agreement from the original contributors.
