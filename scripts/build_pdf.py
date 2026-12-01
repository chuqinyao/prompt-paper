#!/usr/bin/env python3
"""Build a publication-grade two-column academic HTML and render it to PDF via headless Chrome."""

import subprocess
from pathlib import Path

ROOT = Path("/Users/yaoyao/prompt-paper")
FIG_DIR = ROOT / "figures"
HTML_OUT = ROOT / "paper" / "paper.html"
PDF_OUT = ROOT / "paper" / "paper.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def read_svg(name: str) -> str:
    return (FIG_DIR / name).read_text(encoding="utf-8")


def main():
    fig1 = read_svg("fig1_accuracy_by_category.svg")
    fig2 = read_svg("fig2_pareto_frontier.svg")
    fig3 = read_svg("fig3_heatmap_and_tokens.svg")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Accuracy, Latency, and Token Efficiency of Prompting Strategies on Multi-Category Reasoning</title>
<style>
  @page {{
    size: letter;
    margin: 0.68in 0.65in 0.72in 0.65in;
    @bottom-center {{
      content: counter(page);
      font-family: "Times New Roman", Times, Georgia, serif;
      font-size: 9.5pt;
      color: #444;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Times New Roman", Times, Georgia, "Songti SC", "STSong", serif;
    font-size: 9.8pt;
    line-height: 1.38;
    color: #111827;
    margin: 0;
    padding: 0;
  }}
  .header {{
    text-align: center;
    margin-bottom: 14pt;
    padding-bottom: 10pt;
    border-bottom: 0.8pt solid #d1d5db;
  }}
  .preprint-tag {{
    font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
    font-size: 8pt;
    letter-spacing: 0.8pt;
    text-transform: uppercase;
    color: #4b5563;
    margin-bottom: 6pt;
  }}
  h1.title {{
    font-size: 16pt;
    line-height: 1.22;
    font-weight: 700;
    margin: 0 0 8pt 0;
    color: #0f172a;
  }}
  .author {{
    font-size: 11pt;
    font-weight: 600;
    margin: 0;
  }}
  .affil {{
    font-size: 9.5pt;
    font-style: italic;
    color: #374151;
    margin: 2pt 0 4pt 0;
  }}
  .meta-links {{
    font-family: "Courier New", monospace;
    font-size: 8.5pt;
    color: #1d4ed8;
  }}
  .abstract-box {{
    margin: 0 auto 14pt auto;
    width: 92%;
    background: #f8fafc;
    border: 0.6pt solid #e2e8f0;
    border-radius: 3pt;
    padding: 9pt 12pt;
    text-align: justify;
    font-size: 9.2pt;
    line-height: 1.36;
  }}
  .abstract-title {{
    text-align: center;
    font-weight: 700;
    font-size: 9.8pt;
    margin-bottom: 4pt;
    text-transform: uppercase;
    letter-spacing: 0.5pt;
  }}
  .keywords {{
    margin-top: 6pt;
    font-size: 8.8pt;
    color: #374151;
  }}
  .two-col {{
    column-count: 2;
    column-gap: 0.26in;
    text-align: justify;
    hyphens: auto;
  }}
  h2 {{
    font-size: 11.2pt;
    font-weight: 700;
    margin: 11pt 0 4pt 0;
    color: #0f172a;
    border-bottom: 0.5pt solid #e5e7eb;
    padding-bottom: 1.5pt;
    break-after: avoid;
  }}
  h3 {{
    font-size: 10pt;
    font-weight: 700;
    margin: 8pt 0 3pt 0;
    color: #1e293b;
    break-after: avoid;
  }}
  p {{
    margin: 0 0 6pt 0;
  }}
  ul, ol {{
    margin: 3pt 0 6pt 0;
    padding-left: 15pt;
  }}
  li {{
    margin-bottom: 3pt;
  }}
  code {{
    font-family: "Courier New", Menlo, monospace;
    font-size: 8.6pt;
    background: #f3f4f6;
    padding: 0.5pt 2.5pt;
    border-radius: 2pt;
  }}
  .span-all {{
    column-span: all;
    margin: 10pt 0 11pt 0;
    break-inside: avoid;
  }}
  .figure-box {{
    text-align: center;
    border: 0.5pt solid #e5e7eb;
    border-radius: 3pt;
    padding: 6pt 6pt 4pt 6pt;
    background: #ffffff;
  }}
  .figure-box svg {{
    width: 100%;
    height: auto;
    max-width: 6.9in;
    display: block;
    margin: 0 auto;
  }}
  .caption {{
    font-size: 8.8pt;
    line-height: 1.3;
    color: #374151;
    text-align: left;
    margin-top: 5pt;
    padding: 0 4pt;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.6pt;
    margin: 4pt 0;
  }}
  th, td {{
    padding: 4pt 5pt;
    text-align: center;
  }}
  th:first-child, td:first-child {{
    text-align: left;
  }}
  thead tr {{
    border-top: 1.3pt solid #111827;
    border-bottom: 0.8pt solid #111827;
    background: #f8fafc;
  }}
  tbody tr:last-child {{
    border-bottom: 1.3pt solid #111827;
  }}
  tbody tr.highlight {{
    background: #ecfdf5;
    font-weight: 700;
  }}
  .table-wrap {{
    break-inside: avoid;
    margin: 8pt 0;
  }}
  .table-caption {{
    font-size: 8.8pt;
    color: #1f2937;
    margin-bottom: 3pt;
    text-align: left;
  }}
  .callout {{
    background: #fefce8;
    border-left: 2.5pt solid #ca8a04;
    padding: 6pt 8pt;
    margin: 7pt 0;
    font-size: 9pt;
    break-inside: avoid;
  }}
  .refs {{
    font-size: 8.5pt;
    line-height: 1.32;
    padding-left: 16pt;
  }}
  .refs li {{
    margin-bottom: 3.5pt;
  }}
</style>
</head>
<body>

<div class="header">
  <div class="preprint-tag">Preprint &middot; Empirical AI Evaluation &middot; December 2026</div>
  <h1 class="title">Accuracy, Latency, and Token Efficiency of Prompting Strategies on Multi-Category Reasoning: An Empirical Evaluation of DeepSeek</h1>
  <div class="author">褚沁尧 (Qinyao Chu)</div>
  <div class="affil">Independent Researcher</div>
  <div class="meta-links">chuqinyao@qq.com</div>
</div>

<div class="abstract-box">
  <div class="abstract-title">Abstract</div>
  Prompt engineering provides a training-free mechanism to trade inference-time compute for reasoning accuracy in large language models (LLMs). Yet practitioners often lack controlled, category-resolved measurements of how much accuracy each prompting strategy actually buys per unit of latency and token budget. We construct a programmatically verified 40-problem reasoning benchmark spanning four cognitive domains—multi-step arithmetic, constraint-based logical deduction, algorithmic state tracking, and counterfactual cognitive-reflection traps—and evaluate four canonical prompting strategies on the DeepSeek API (<code>deepseek-chat</code> / <code>deepseek-flash</code>; 240 API calls, 77,246 total tokens): Zero-Shot direct answering, 3-Shot direct answering, Zero-Shot Chain-of-Thought (CoT), and Self-Consistency CoT (<i>k</i>=3). Our controlled evaluation reveals four actionable findings: (1) <b>Zero-Shot CoT boosts accuracy by +50.0 percentage points</b> over Zero-Shot direct answering (97.5% vs. 47.5%, exact McNemar <i>p</i> = 1.1&times;10<sup>&minus;5</sup>) at 2.69&times; latency (0.52s &rarr; 1.40s) and 3.07&times; tokens (119.8 &rarr; 368.1); (2) <b>answer-only Few-Shot demonstrations underperform</b> (40.0%, <i>p</i> = 0.25) while more than doubling token cost (267.4 tokens); (3) <b>Self-Consistency (<i>k</i>=3) exhibits severe diminishing returns</b>, adding zero accuracy (97.5%, 39/40 unanimous) at 3.19&times; the token cost of single-pass CoT (1,175.9 tokens); and (4) error analysis exposes both a sharp <b>category asymmetry</b> (100% direct accuracy on counterfactual traps vs. 10–20% on multi-step arithmetic/algorithms) and an <b>“overthinking truncation” paradox</b> where CoT solves a problem early yet exhausts its 1,024-token budget during redundant self-verification.
  <div class="keywords"><b>Keywords:</b> Prompt Engineering, Chain-of-Thought, Self-Consistency, Inference Efficiency, Pareto Frontier, Large Language Models, DeepSeek</div>
</div>

<div class="two-col">

<h2>1. Introduction</h2>
<p>Inference-time prompting strategies—including Few-Shot in-context learning [1], Chain-of-Thought (CoT) prompting [2, 3], and Self-Consistency decoding [4]—have become foundational tools for eliciting complex reasoning from large language models (LLMs) without modifying model weights. By allowing a model to generate intermediate reasoning tokens before emitting a final answer, CoT transforms fixed-depth forward inference into adaptive serial computation.</p>

<p>In real-world engineering, however, reasoning tokens carry direct latency and monetary costs. Furthermore, recent studies show that modern LLMs can suffer from <i>overthinking</i>—expending hundreds of redundant verification tokens on already-solved problems [7]—while simultaneously solving classic intuition traps in a single pass. Understanding where extra compute pays off and where it is wasted is critical for designing efficient LLM pipelines.</p>

<p>We present a fully reproducible empirical study mapping the <b>accuracy–latency–token Pareto frontier</b> across four canonical prompting strategies on DeepSeek (<code>deepseek-chat</code>, served as <code>deepseek-flash</code>) [6]. We address three research questions:</p>
<ol>
  <li><b>RQ1 (Accuracy Gains):</b> How much accuracy do Few-Shot, Zero-Shot CoT, and Self-Consistency (<i>k</i>=3) gain over Zero-Shot direct answering across four distinct reasoning categories?</li>
  <li><b>RQ2 (Efficiency Frontier):</b> Which strategies lie on the empirical Pareto frontier of accuracy versus latency and token consumption?</li>
  <li><b>RQ3 (Failure Modes):</b> What concrete error mechanisms explain why direct prompting fails—and why CoT fails on its sole missed item?</li>
</ol>

<h2>2. Related Work</h2>
<p>Brown et al. [1] established Few-Shot prompting as an effective mechanism for steering LLM outputs with a small number of in-context demonstrations. Wei et al. [2] demonstrated that inserting intermediate rationales (Chain-of-Thought) unlocks steep gains on multi-step benchmarks such as GSM8K [5], and Kojima et al. [3] showed that simply appending <i>“Let’s think step by step”</i> elicits strong Zero-Shot CoT reasoning. Wang et al. [4] introduced Self-Consistency, sampling multiple reasoning paths at positive temperature and aggregating via majority vote. More recently, Chen et al. [7] documented “overthinking” in reasoning models, showing that verbose self-checking can waste inference budget. Our study complements this literature with a clean, programmatically verified 4-domain benchmark measuring accuracy alongside sequential latency, parallel latency, and input/output token efficiency.</p>

<h2>3. Experimental Setup</h2>

<h3>3.1 Programmatically Verified Benchmark</h3>
<p>To prevent verbatim training-set contamination and guarantee 100% answer-key accuracy, we created a fresh benchmark of <i>N</i> = 40 problems balanced across four categories (10 problems per category). Every ground-truth answer and constraint uniqueness property was verified by executable Python assertions:</p>
<ul>
  <li><b>Arithmetic (<code>AR01–AR10</code>):</b> Multi-step discounts/taxes, staggered pipe work-rates, sequential transfers, mixture evaporation, relative-speed trains, algebraic age systems, tiered pricing, constrained combinatorics, net profit, and modular remainders.</li>
  <li><b>Logic (<code>LG01–LG10</code>):</b> 5-person linear ordering, Knights &amp; Knaves, 3-set inclusion–exclusion, single-true-label box puzzles, conference scheduling, Boolean implication chains, weight ranking, round-robin tournament scoring, house assignment, and modular weekday deduction.</li>
  <li><b>Algorithmic (<code>AL01–AL10</code>):</b> Conditional loop state tracking, stack machine simulation, bitwise XOR/AND/shift arithmetic, 2D robot navigation, second-order recurrences, weighted directed shortest path, modular exponentiation (3<sup>19</sup> mod 13), mixed-base addition, obstacle-constrained grid paths, and array inversion counting.</li>
  <li><b>Counterfactual Traps (<code>CF01–CF10</code>):</b> Parameter-modified cognitive-reflection puzzles (altered bat-and-ball, tripling lily pads, scaled widget machines, snail-in-well escape, harmonic-mean round-trip speed, asymmetric percentage chains, fencepost log cutting, worst-case pigeonhole socks, spouse-excluded handshakes, and race overtaking).</li>
</ul>

<h3>3.2 Prompting Strategies &amp; Controls</h3>
<p>All 240 API calls queried the DeepSeek Chat Completions endpoint (<code>model="deepseek-chat"</code>, returned as <code>deepseek-flash</code>) under identical extraction and scoring rules:</p>
<ol>
  <li><b>Zero-Shot Direct:</b> <i>T</i> = 0.0, <code>max_tokens</code> = 32. Forbids intermediate steps; requires <code>FINAL: &lt;answer&gt;</code>.</li>
  <li><b>Few-Shot (3-shot) Direct:</b> <i>T</i> = 0.0, <code>max_tokens</code> = 32. Prepends three concise answer-only exemplars (arithmetic, logic, algorithmic) without rationales.</li>
  <li><b>Zero-Shot CoT:</b> <i>T</i> = 0.0, <code>max_tokens</code> = 1024. Appends <i>“Let’s think step by step.”</i> and requests <code>FINAL: &lt;answer&gt;</code> on the final line.</li>
  <li><b>Self-Consistency (<i>k</i>=3):</b> Three independent CoT samples at <i>T</i> = 0.7, <code>max_tokens</code> = 1024, aggregated via majority vote (ties broken by sample #0). We report both sequential latency (&Sigma;&ell;<sub>i</sub>) and parallelizable latency (max &ell;<sub>i</sub>).</li>
</ol>

<h3>3.3 Metrics &amp; Statistical Tests</h3>
<p>Predictions are extracted via regex on the last <code>FINAL:</code> marker, normalized (removing whitespace, punctuation, and unit suffixes), and scored by exact case-insensitive match. We compute Wilson 95% confidence intervals [9] and two-sided exact McNemar tests [8] for paired strategy comparisons.</p>

<div class="span-all">
  <div class="table-wrap">
    <div class="table-caption"><b>Table 1.</b> Overall accuracy, Wilson 95% confidence intervals, latency (sequential and parallel), and token consumption across <i>N</i>=40 verified reasoning problems on DeepSeek (<code>deepseek-flash</code>, 240 API calls, 77,246 total tokens).</div>
    <table>
      <thead>
        <tr>
          <th>Prompting Strategy</th>
          <th>Accuracy</th>
          <th>95% Wilson CI</th>
          <th>Lat. Seq (s)</th>
          <th>Lat. Par (s)</th>
          <th>Prompt Tok</th>
          <th>Comp. Tok</th>
          <th>Total Tok</th>
          <th>Acc / 1k Tok</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>Zero-Shot Direct</td>
          <td>47.5% (19/40)</td>
          <td>[32.9%, 62.5%]</td>
          <td>0.52</td>
          <td>0.52</td>
          <td>115.0</td>
          <td>4.8</td>
          <td>119.8</td>
          <td>396.5</td>
        </tr>
        <tr>
          <td>Few-Shot (3-shot) Direct</td>
          <td>40.0% (16/40)</td>
          <td>[26.4%, 55.4%]</td>
          <td>0.55</td>
          <td>0.55</td>
          <td>261.8</td>
          <td>5.6</td>
          <td>267.4</td>
          <td>149.6</td>
        </tr>
        <tr class="highlight">
          <td>Zero-Shot CoT</td>
          <td>97.5% (39/40)</td>
          <td>[87.1%, 99.6%]</td>
          <td>1.40</td>
          <td>1.40</td>
          <td>129.0</td>
          <td>239.1</td>
          <td>368.1</td>
          <td>264.9</td>
        </tr>
        <tr>
          <td>Self-Consistency (<i>k</i>=3)</td>
          <td>97.5% (39/40)</td>
          <td>[87.1%, 99.6%]</td>
          <td>4.69</td>
          <td>1.82</td>
          <td>387.0</td>
          <td>788.9</td>
          <td>1,175.9</td>
          <td>82.9</td>
        </tr>
      </tbody>
    </table>
  </div>
</div>

<h2>4. Experimental Results</h2>

<h3>4.1 Overall Accuracy &amp; Significance</h3>
<p>As shown in Table 1, Zero-Shot direct answering solves 47.5% (19/40) of problems in 0.52s using 119.8 tokens. Adding three answer-only Few-Shot exemplars yields no benefit—accuracy dips slightly to 40.0% (16/40; exact McNemar <i>b</i>=3, <i>c</i>=0, <i>p</i>=0.25, not significant) while more than doubling token consumption to 267.4 tokens.</p>

<p>Enabling <b>Zero-Shot CoT</b> produces a dramatic jump to <b>97.5% (39/40)</b>—a +50.0 percentage-point gain over Zero-Shot (McNemar <i>b</i>=1, <i>c</i>=21, <i>p</i> = 1.1&times;10<sup>&minus;5</sup>) and +57.5 points over Few-Shot (<i>b</i>=1, <i>c</i>=24, <i>p</i> = 2.0&times;10<sup>&minus;6</sup>). Self-Consistency (<i>k</i>=3) achieves the exact same 97.5% accuracy (<i>p</i> = 1.0 vs. CoT): 39 of 40 problems reached unanimous 3/3 agreement across samples, with only 1 problem (<code>LG08</code>) splitting 1/1/1 due to output truncation.</p>

<div class="span-all">
  <div class="figure-box">
    {fig1}
    <div class="caption"><b>Figure 1.</b> Accuracy (%) by reasoning category and overall (<i>N</i>=40). Zero-Shot and Few-Shot direct inference collapse on multi-step Arithmetic (0–10%) and Algorithmic state tracking (20%), whereas Zero-Shot CoT raises both to 100%. Remarkably, Zero-Shot already achieves 100% on Counterfactual Traps.</div>
  </div>
</div>

<h3>4.2 Category-Level Asymmetry</h3>
<p>Figure 1 and Table 2 expose a striking asymmetry across cognitive domains. On <b>Multi-Step Arithmetic</b> and <b>Algorithmic State Tracking</b>, direct prompting collapses to 10% and 20% respectively because sequential intermediate state cannot be computed reliably in a single forward pass. Zero-Shot CoT lifts both categories to <b>100% (10/10)</b> (+90 pp and +80 pp).</p>

<p>Conversely, on <b>Counterfactual Traps</b>, Zero-Shot direct answering already scores <b>100% (10/10)</b>—even with modified numbers and rules (e.g., tripling rather than doubling lily pads). This suggests modern frontier LLMs have internalized resistance to classic cognitive-reflection traps during direct inference, making CoT unnecessary for such tasks.</p>

<div class="table-wrap">
  <div class="table-caption"><b>Table 2.</b> Per-category accuracy (% out of 10 items each).</div>
  <table>
    <thead>
      <tr><th>Strategy</th><th>Arith.</th><th>Logic</th><th>Algo.</th><th>Counterf.</th></tr>
    </thead>
    <tbody>
      <tr><td>Zero-Shot</td><td>10%</td><td>60%</td><td>20%</td><td>100%</td></tr>
      <tr><td>Few-Shot</td><td>0%</td><td>50%</td><td>20%</td><td>90%</td></tr>
      <tr class="highlight"><td>Zero-Shot CoT</td><td>100%</td><td>90%</td><td>100%</td><td>100%</td></tr>
      <tr><td>SC (<i>k</i>=3)</td><td>100%</td><td>90%</td><td>100%</td><td>100%</td></tr>
    </tbody>
  </table>
</div>

<h3>4.3 Pareto Frontier Analysis</h3>
<p>Figure 2 plots accuracy against mean latency and total token consumption. Only two strategies lie on the empirical Pareto frontier:</p>
<ul>
  <li><b>Zero-Shot Direct:</b> Lowest latency (0.52s) and lowest token cost (119.8 tokens), suitable when latency is paramount or tasks are single-step conceptual checks.</li>
  <li><b>Zero-Shot CoT:</b> Achieves peak accuracy (97.5%) at just 2.69&times; the latency (1.40s) and 3.07&times; the tokens (368.1) of Zero-Shot.</li>
</ul>
<p>Both <b>Few-Shot Direct</b> (2.23&times; Zero-Shot tokens, lower accuracy) and <b>Self-Consistency (<i>k</i>=3)</b> (3.19&times; CoT tokens, 3.35&times; sequential latency or 1.30&times; parallel latency, zero extra accuracy) are strictly Pareto-dominated.</p>

<div class="span-all">
  <div class="figure-box">
    {fig2}
    <div class="caption"><b>Figure 2.</b> Empirical Pareto frontier of overall accuracy vs. (a) mean latency per problem and (b) mean total tokens per problem. Hollow circle in (a) indicates Self-Consistency under parallel API execution (1.82s). Only Zero-Shot Direct and Zero-Shot CoT are Pareto-optimal.</div>
  </div>
</div>

<h2>5. Qualitative Error Analysis &amp; Discussion</h2>

<p>Figure 3 visualizes per-problem correctness across all 40 benchmark items alongside input/output token composition. Inspecting the raw model traces reveals two illuminating failure modes.</p>

<div class="span-all">
  <div class="figure-box">
    {fig3}
    <div class="caption"><b>Figure 3.</b> Top: Per-problem correctness matrix across all 40 problems (green = correct, red = incorrect), illustrating the near-total rescue of Arithmetic and Algorithmic items by CoT. Bottom: Input (prompt) vs. output (completion) token breakdown per strategy.</div>
  </div>
</div>

<h3>5.1 Why Answer-Only Few-Shot Underperformed</h3>
<p>Few-Shot missed three items that Zero-Shot solved (<code>AR01</code>, <code>LG09</code>, <code>CF10</code>) and failed on <code>AR06</code> by starting an algebraic derivation (<i>“Let Sam’s current age be s...”</i>) despite the no-reasoning system prompt, hitting the 32-token cap before answering. On the remaining misses, answer-only demonstrations anchored the model toward immediate pattern-matched guessing without intermediate computation—raising prompt tokens by +147 per call with negative return.</p>

<div class="callout">
  <b>The “Overthinking Truncation” Paradox (<code>LG08</code>):</b> Remarkably, the <i>only</i> item missed by both CoT and Self-Consistency—a 4-team round-robin tournament puzzle (ground truth = <code>1</code>)—was answered <b>correctly</b> by both Zero-Shot and Few-Shot!
</div>

<h3>5.2 Overthinking Truncation on <code>LG08</code></h3>
<p>Inspecting all four CoT/SC raw transcripts for <code>LG08</code> shows that every single trace hit the exact <code>completion_tokens = 1024</code> limit. In two of the three Self-Consistency samples, the model had already computed the exact right answer (<code>D = 1</code>) by Step 7, yet continued executing exhaustive match-by-match feasibility verification (<i>“Step 10 – D’s points... Total =”</i>) until truncated one token before emitting <code>FINAL: 1</code>. This confirms Chen et al.’s [7] overthinking phenomenon in a concrete, bounded-budget API setting: unconstrained CoT can turn a solved problem into a timeout/truncation failure unless guided by concise-reasoning instructions or adaptive output caps.</p>

<h2>6. Limitations &amp; Future Work</h2>
<p>This study evaluates one model endpoint (<code>deepseek-flash</code>) across 40 problems with <i>k</i>=3 for Self-Consistency. While the +50.0 pp CoT gain is overwhelmingly significant (<i>p</i> = 1.1&times;10<sup>&minus;5</sup>), harder competition-level tasks (where single-pass CoT sits around 50–70%) are more likely to benefit from Self-Consistency majority voting. Future work should extend this exact programmatically verified harness to multiple model families, concise/budget-aware CoT prompts, and adaptive routing classifiers that invoke CoT only on multi-step state-tracking queries.</p>

<h2>7. Conclusion</h2>
<p>Through 240 controlled DeepSeek API evaluations on a programmatically verified 40-problem benchmark, we demonstrate that <b>Zero-Shot Chain-of-Thought</b> is the clear Pareto-optimal default for reasoning tasks—delivering a +50.0 percentage-point accuracy gain (47.5% &rarr; 97.5%, <i>p</i> = 1.1&times;10<sup>&minus;5</sup>) at modest latency (1.40s) and token overhead (368.1 tokens). Answer-only Few-Shot prompting and 3-sample Self-Consistency are both Pareto-dominated on this benchmark. Finally, our discovery of strong category asymmetry and overthinking truncation suggests that practical LLM systems should pair task-aware routing with concise, budget-conscious CoT prompts.</p>

<h2>References</h2>
<ol class="refs">
  <li>T. Brown et al., “Language Models are Few-Shot Learners,” <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 33, pp. 1877–1901, 2020.</li>
  <li>J. Wei et al., “Chain-of-Thought Prompting Elicits Reasoning in Large Language Models,” <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 35, pp. 24824–24837, 2022.</li>
  <li>T. Kojima, S. S. Gu, M. Reid, Y. Matsuo, and Y. Iwasawa, “Large Language Models are Zero-Shot Reasoners,” <i>Advances in Neural Information Processing Systems (NeurIPS)</i>, vol. 35, pp. 22199–22213, 2022.</li>
  <li>X. Wang et al., “Self-Consistency Improves Chain of Thought Reasoning in Language Models,” <i>International Conference on Learning Representations (ICLR)</i>, 2023.</li>
  <li>K. Cobbe et al., “Training Verifiers to Solve Math Word Problems,” <i>arXiv preprint arXiv:2110.14168</i>, 2021.</li>
  <li>DeepSeek-AI, “DeepSeek-V3 Technical Report,” <i>arXiv preprint arXiv:2412.19437</i>, 2024.</li>
  <li>X. Chen et al., “Do NOT Think That Much for 2+3=? On the Overthinking of o1-Like LLMs,” <i>arXiv preprint arXiv:2412.21187</i>, 2024.</li>
  <li>Q. McNemar, “Note on the sampling error of the difference between correlated proportions or percentages,” <i>Psychometrika</i>, vol. 12, no. 2, pp. 153–157, 1947.</li>
  <li>E. B. Wilson, “Probable inference, the law of succession, and statistical inference,” <i>Journal of the American Statistical Association</i>, vol. 22, no. 158, pp. 209–212, 1927.</li>
</ol>

</div>
</body>
</html>
"""
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {HTML_OUT}")

    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--user-data-dir=/tmp/chrome-pdf-profile",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        HTML_OUT.as_uri(),
    ]
    subprocess.run(cmd, check=True)
    print(f"Rendered PDF to {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
