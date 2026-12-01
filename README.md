# Accuracy, Latency, and Token Efficiency of Prompting Strategies on Multi-Category Reasoning: An Empirical Evaluation of DeepSeek

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24721988.svg)](https://doi.org/10.5281/zenodo.24721988)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

**Author:** Qinyao Chu (褚沁尧) · Independent Researcher (`chuqinyao@qq.com`)  
**Published Preprint (Zenodo):** https://doi.org/10.5281/zenodo.24721988

This repository contains the paper, programmatically verified 40-problem reasoning benchmark, raw DeepSeek API logs (240 calls, 77,246 tokens), statistical analysis scripts, and vector figures for our empirical study of prompting strategies.

## Key Results (`deepseek-chat` / `deepseek-flash`, $N=40$)

| Strategy | Accuracy | 95% Wilson CI | Mean Latency (Seq / Par) | Mean Total Tokens |
| :--- | :---: | :---: | :---: | :---: |
| Zero-Shot Direct | 47.5% (19/40) | [32.9%, 62.5%] | 0.52s / 0.52s | 119.8 |
| Few-Shot (3-shot) Direct | 40.0% (16/40) | [26.4%, 55.4%] | 0.55s / 0.55s | 267.4 |
| **Zero-Shot CoT** | **97.5% (39/40)** | **[87.1%, 99.6%]** | **1.40s / 1.40s** | **368.1** |
| Self-Consistency ($k=3$) | 97.5% (39/40) | [87.1%, 99.6%] | 4.69s / 1.82s | 1,175.9 |

- **+50.0 percentage-point accuracy jump** from Zero-Shot CoT over Zero-Shot Direct (exact McNemar $p = 1.1 \times 10^{-5}$).
- **Pareto Frontier**: Only Zero-Shot Direct and Zero-Shot CoT are Pareto-optimal; answer-only Few-Shot and Self-Consistency ($k=3$) are strictly Pareto-dominated.
- **Overthinking Truncation Paradox**: The sole problem missed by CoT and Self-Consistency (`LG08`) was solved correctly by Zero-Shot—all four CoT/SC traces exhausted the 1,024-token budget during redundant self-verification.

## Repository Structure

```text
prompt-paper/
├── paper/
│   ├── paper.pdf          # Publication-ready 5-page two-column PDF
│   ├── paper.tex          # arXiv-ready LaTeX source
│   ├── references.bib     # BibTeX bibliography
│   └── paper.html         # Styled HTML source used for PDF rendering
├── data/
│   └── benchmark.json     # 40 programmatically verified problems (4 categories)
├── results/
│   ├── raw_runs.jsonl     # All 240 raw API responses, latencies & token counts
│   └── summary.json       # Aggregated metrics, Wilson CIs & McNemar p-values
├── figures/
│   ├── fig1_accuracy_by_category.svg
│   ├── fig2_pareto_frontier.svg
│   └── fig3_heatmap_and_tokens.svg
└── scripts/
    ├── build_benchmark.py # Generates & verifies all 40 benchmark problems
    ├── run_experiment.py  # Runs the 240 DeepSeek API calls (resumable)
    ├── analyze_and_plot.py# Statistical analysis & SVG figure generation
    └── build_pdf.py       # Renders two-column PDF via headless Chrome
```

## Reproducing the Experiment

```bash
export DEEPSEEK_API_KEY="your-key-here"
python3 scripts/build_benchmark.py
python3 scripts/run_experiment.py
python3 scripts/analyze_and_plot.py
python3 scripts/build_pdf.py
```
