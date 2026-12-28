<div align="center">

# Putting a new spin on microwave reheating through evolutionary plate design

**Radial plate design and food placement during reheating**

Teddy Lazebnik · Research software accompanying the manuscript

![Python](https://img.shields.io/badge/Python-3.12-306998)
![Platform](https://img.shields.io/badge/Platform-Linux-333333)
![Data](https://img.shields.io/badge/Data-simulated-14796d)

<img src="assets/microwave.png" width="480" alt="Cutaway of a microwave with a pizza on a rotating plate">

[Quick start](#quick-start) · [Algorithm](#algorithm) · [Figure guide](#figure-guide) · [Physical trials](#physical-trials) · [Citation](#citation)

</div>

## Abstract

A turntable moves every bite through different angles, while its distance from the axis stays fixed. Can the thickness of a plate compensate for the radial variation that remains? This repository builds a family of smooth, volume-preserving surfaces, optimizes their profiles and compares a single selected geometry with a flat control.

The simulation predicts a benefit for a specific group of shallow loads. An independent flat reference determines which fields qualify. Applying the same geometry everywhere reverses the average effect.

| Comparison | Mean reduction in relative nonuniformity |
| --- | ---: |
| Selected plate in 186 qualifying modal fields | 11.250% |
| Selected plate in 73 qualifying analytic fields | 11.257% |
| Choose between plates using the flat reference across 400 fields | 5.231% |
| Use the shaped plate across all 400 fields | −11.142% |

Positive values mean a smaller volume coefficient of variation of temperature rise. They do not imply hotter food. The numerical checks concern model components. Physical testing remains pending.

## Quick start

From the repository root on Linux with Python 3.12, run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
```

The last command starts from random seeds, runs both optimization experiments, evaluates the designs, regenerates the figures and STL meshes, and checks numerical landmarks. No experimental files or downloads are required after installation. Generated files in `data/`, `fig/` and `experiment/prototypes/` are replaced on a new run. Keep any edited outputs elsewhere.

```bash
python reproduce.py --check
```

This checks an existing run. Expect the final message `All figures checked. Mean eligible gain = 11.249883%`. Floating-point differences can arise across platforms. Use the pinned versions when comparing a result with the manuscript.

### Explore the design

Open [the standalone Three.js scene](scene/Microwave.html) locally in a browser. Drag to rotate, scroll to zoom and double-click to reset. The illustration shows the oven arrangement. The calculated fields appear in Figure 3.

<img src="assets/Core15_map.png" width="560" alt="Oblique CAD rendering with the height of the optimized plate encoded in colour">

Download the [shaped prototype](experiment/prototypes/Core15.stl) and [flat control](experiment/prototypes/Flat5.stl). Both meshes use millimetres and have a 200 mm diameter. Qualify the finished material, surface treatment and geometry for the intended application before any physical trials.

## Algorithm

1. Generate 192 training exposures. For each cavity, superpose the 12 nearest modes and compute the ratio of inner-quarter to whole-disk mean rise on a flat reference.
2. Optimize a tapered cubic spline with 15 bounded coefficients. Weighted centring keeps the volume fixed. The main search uses 71 fields with a ratio at or below 0.90. A separate control uses all fields.
3. Evolve 72 candidates over 100 updates in each of 100 seeded runs per search. Select the lowest training loss and refine under bounds. No evaluation scores enter selection.
4. Evaluate independent modal and analytic fields with four paired perturbations each. Reuse the modal fields for wider loads, placement and six one-variable sensitivity sweeps.
5. Bootstrap complete fields to retain the dependence between loads. Score each pair as 100 × (1 − shaped CV / flat CV).

### Figure guide

All paths in the output column are relative to the repository root. PDF plots have PNG counterparts except for the appendix verification plot.

| Manuscript | Source | Output |
| --- | --- | --- |
| 1 · Workflow | [diagrams.py](diagrams.py) | `fig/plan.pdf` |
| 2 · Oven cutaway | [Three.js scene](scene/scene.js) | `fig/microwave.png` |
| 3 · Angular averaging | [diagrams.py](diagrams.py) | `fig/rotation.pdf` |
| 4 · Search progress | [summary.py](summary.py), [evolution.py](evolution.py) | `fig/curve.pdf`, `data/figure4_steps.csv` |
| 5 · Selected geometry | [meshes.py](meshes.py), [plateplot.py](plateplot.py) | `fig/winner.pdf` |
| 6 · Local changes | [rotation.py](rotation.py), [change.py](change.py) | `fig/change.pdf`, `data/change.csv` |
| 7 · Placement | [placement.py](placement.py) | `fig/placement.pdf`, `data/placement_summary.csv` |
| 8 · Sensitivity | [sensitivity.py](sensitivity.py), [sensitivity_plot.py](sensitivity_plot.py) | `fig/sensitivity.pdf`, `data/sensitivity_summary.csv` |
| S1 · Component checks | [verify.py](verify.py) | `fig/verification.pdf`, `data/modes.csv`, `data/penetration.csv` |

### Data preparation

[study.py](study.py) implements the layered model, thermal moments and genetic operators. [testplate.py](testplate.py) trains the profiles. [evaluate.py](evaluate.py) produces `data/evaluation.csv`. Read `data/summary.csv` for field-level averages and bootstrap intervals.

- Seeds 4391, 71931 and 51325 generate training, modal test and analytic test exposures. The search uses seeds 0–99. Seed 67 supplies the example profiles in Figure 4.
- `cold` is the internal eligibility flag. `target` denotes the selected design and `general` the control trained on every field. `screen` and `noisy` denote plate selection policies.
- `curve.csv` starts with the best member of the initial population. The displayed trajectory starts at the flat control. The remaining points use the saved winners.
- Sensitivity holds eligibility fixed at the reference exposure. The wavelength axis uses millimetres. The underlying input frequency is stored in MHz.
- [verify.py](verify.py) embeds component benchmarks from Tang (2015, Table 3) and Zhou et al. (2023, Table 1). See Appendix C for source details.

## Physical trials

For the separate Excel workbook, save a completed copy outside the repository and run the following commands from this folder. Supply a new directory for the CSV export. The exporter recomputes volume weights and reference ratios from the entered measurements.

```bash
python export_excel.py ../completed.xlsx ../raw_export
python reproduce.py --physical ../raw_export
```


The physical data will accompany the submission separately. The simulation command never reads measured outcomes. See [the protocol](experiment/PROTOCOL.md) and Appendix F. Keep completed files outside the repository.

| External CSV | Preparation |
| --- | --- |
| [allocation.csv](experiment/allocation.csv) | Complete the randomized 300 rows in their original order. Record exclusions and reasons. |
| [sites.csv](experiment/sites.csv) | Use [sites_template.csv](experiment/sites_template.csv) for 24 sites per included specimen. Enter coordinates, sampling depth, volume weights and initial and final temperatures. |
| [screening.csv](experiment/screening.csv) | Record three independent reference disks for each of five ovens. |

```bash
python reproduce.py --physical /absolute/path/to/completed_files
```

This separate command processes complete pairs in a temporary copy and writes observations, contrasts, oven effects, screening summaries and `table1_rows.tex` into `physical_results/`. The LaTeX rows are for review before replacing Table 1. Remove the placeholder caption and update the text only after verifying real outcomes. The in-memory test in `python trials.py test` uses synthetic records and saves no observations.

## Dependencies

Use the pinned [requirements](requirements.txt) on Linux with Python 3.12. The genetic search uses forked workers. The default pipeline uses the included oven illustration and CAD inset. To rebuild both renders as well, install Blender 4.3 on the executable path, then run

```bash
python -m pip install playwright
python -m playwright install chromium
python reproduce.py --render
```

Set `CHROME_BIN` to an absolute Chromium executable if using an existing installation. Three.js is bundled under its [MIT license](scene/LICENSE.txt).

## Citation

For the manuscript under preparation, use

```bibtex
@unpublished{lazebnik_radial_plate,
  author = {Lazebnik, Teddy},
  title = {Can a plate outsmart a microwave? Radial plate design and food placement during reheating},
  note = {Manuscript in preparation}
}
```

## Contributing and bug reports

Please include the exact command, Python and package versions, operating system and first failing check in a repository issue. For numerical changes, include the updated field counts and summary metrics. Keep raw trial records out of issues and pull requests.

## Acknowledgements

Teddy Lazebnik thanks Dr. Meirav Har Even for suggesting the research idea.
