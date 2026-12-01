#!/usr/bin/env python3
"""Analyze DeepSeek prompting results, run statistical tests, and generate publication-grade SVG figures."""

import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/Users/yaoyao/prompt-paper")
BENCHMARK_PATH = ROOT / "data" / "benchmark.json"
RAW_PATH = ROOT / "results" / "raw_runs.jsonl"
SUMMARY_PATH = ROOT / "results" / "summary.json"
FIG_DIR = ROOT / "figures"

STRATEGIES = ["zero_shot", "few_shot", "cot", "self_consistency"]
STRAT_LABELS = {
    "zero_shot": "Zero-Shot",
    "few_shot": "Few-Shot (3-shot)",
    "cot": "Zero-Shot CoT",
    "self_consistency": "Self-Consistency (k=3)",
}
STRAT_SHORT = {
    "zero_shot": "Zero-Shot",
    "few_shot": "Few-Shot",
    "cot": "CoT",
    "self_consistency": "SC (k=3)",
}
CATEGORIES = ["arithmetic", "logic", "algorithmic", "counterfactual"]
CAT_LABELS = {
    "arithmetic": "Arithmetic",
    "logic": "Logic",
    "algorithmic": "Algorithmic",
    "counterfactual": "Counterfactual",
}
COLORS = {
    "zero_shot": "#4C72B0",
    "few_shot": "#DD8452",
    "cot": "#55A868",
    "self_consistency": "#8172B3",
}


def wilson_ci(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def exact_mcnemar_p(b: int, c: int) -> float:
    """Two-sided exact McNemar test p-value from discordant counts b and c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Binomial(n, 0.5) tail probability * 2
    prob = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * prob)


def load_and_aggregate():
    items = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
    item_map = {it["id"]: it for it in items}
    raw = [json.loads(line) for line in RAW_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]

    grouped = defaultdict(list)
    models_seen = set()
    for r in raw:
        grouped[(r["id"], r["strategy"])].append(r)
        models_seen.add(r.get("model_returned", "deepseek-chat"))

    # Per-item, per-strategy resolved outcome
    eval_table = {}  # (id, strategy) -> dict
    sc_agreement = Counter()

    for it in items:
        iid = it["id"]
        gt = it["answer"].strip().lower()
        for strat in STRATEGIES:
            runs = sorted(grouped[(iid, strat)], key=lambda x: x["sample_idx"])
            assert len(runs) in (1, 3), f"Unexpected run count for {(iid, strat)}: {len(runs)}"
            if strat != "self_consistency":
                r = runs[0]
                eval_table[(iid, strat)] = {
                    "id": iid,
                    "category": it["category"],
                    "ground_truth": it["answer"],
                    "predicted": r["predicted"],
                    "correct": r["predicted"].strip().lower() == gt,
                    "latency_seq": r["latency_sec"],
                    "latency_par": r["latency_sec"],
                    "prompt_tokens": r["prompt_tokens"],
                    "completion_tokens": r["completion_tokens"],
                    "total_tokens": r["total_tokens"],
                }
            else:
                preds = [r["predicted"].strip() for r in runs]
                preds_norm = [p.lower() for p in preds]
                counts = Counter(preds_norm)
                top_val, top_cnt = counts.most_common(1)[0]
                if top_cnt == 3:
                    sc_agreement["3/3_unanimous"] += 1
                elif top_cnt == 2:
                    sc_agreement["2/3_majority"] += 1
                else:
                    sc_agreement["1/1/1_split"] += 1
                    top_val = preds_norm[0]  # deterministic tie-break: first sample
                # preserve original casing of winning prediction
                chosen_pred = next(p for p in preds if p.lower() == top_val)
                eval_table[(iid, strat)] = {
                    "id": iid,
                    "category": it["category"],
                    "ground_truth": it["answer"],
                    "predicted": chosen_pred,
                    "correct": top_val == gt,
                    "latency_seq": round(sum(r["latency_sec"] for r in runs), 4),
                    "latency_par": round(max(r["latency_sec"] for r in runs), 4),
                    "prompt_tokens": sum(r["prompt_tokens"] for r in runs),
                    "completion_tokens": sum(r["completion_tokens"] for r in runs),
                    "total_tokens": sum(r["total_tokens"] for r in runs),
                    "sample_preds": preds,
                }

    summary = {
        "models_returned": sorted(models_seen),
        "n_items": len(items),
        "n_api_calls": len(raw),
        "total_tokens_all_calls": sum(r["total_tokens"] for r in raw),
        "total_prompt_tokens": sum(r["prompt_tokens"] for r in raw),
        "total_completion_tokens": sum(r["completion_tokens"] for r in raw),
        "sc_agreement": dict(sc_agreement),
        "strategies": {},
        "mcnemar_tests": {},
        "error_cases": [],
    }

    for strat in STRATEGIES:
        recs = [eval_table[(it["id"], strat)] for it in items]
        k = sum(1 for r in recs if r["correct"])
        n = len(recs)
        ci_lo, ci_hi = wilson_ci(k, n)
        lat_seq = [r["latency_seq"] for r in recs]
        lat_par = [r["latency_par"] for r in recs]
        p_tok = [r["prompt_tokens"] for r in recs]
        c_tok = [r["completion_tokens"] for r in recs]
        t_tok = [r["total_tokens"] for r in recs]

        by_cat = {}
        for cat in CATEGORIES:
            crecs = [r for r in recs if r["category"] == cat]
            ck = sum(1 for r in crecs if r["correct"])
            cn = len(crecs)
            by_cat[cat] = {
                "correct": ck,
                "total": cn,
                "accuracy": round(ck / cn, 4),
                "mean_latency_seq": round(statistics.mean(r["latency_seq"] for r in crecs), 3),
                "mean_tokens": round(statistics.mean(r["total_tokens"] for r in crecs), 1),
            }

        summary["strategies"][strat] = {
            "label": STRAT_LABELS[strat],
            "correct": k,
            "total": n,
            "accuracy": round(k / n, 4),
            "wilson_95_ci": [round(ci_lo, 4), round(ci_hi, 4)],
            "mean_latency_seq": round(statistics.mean(lat_seq), 3),
            "median_latency_seq": round(statistics.median(lat_seq), 3),
            "mean_latency_par": round(statistics.mean(lat_par), 3),
            "mean_prompt_tokens": round(statistics.mean(p_tok), 1),
            "mean_completion_tokens": round(statistics.mean(c_tok), 1),
            "mean_total_tokens": round(statistics.mean(t_tok), 1),
            "acc_per_1k_tokens": round((k / n * 100.0) / (statistics.mean(t_tok) / 1000.0), 2),
            "by_category": by_cat,
        }

    # Pairwise McNemar tests
    pairs = [
        ("zero_shot", "few_shot"),
        ("zero_shot", "cot"),
        ("zero_shot", "self_consistency"),
        ("few_shot", "cot"),
        ("few_shot", "self_consistency"),
        ("cot", "self_consistency"),
    ]
    for s1, s2 in pairs:
        b = sum(1 for it in items if eval_table[(it["id"], s1)]["correct"] and not eval_table[(it["id"], s2)]["correct"])
        c = sum(1 for it in items if not eval_table[(it["id"], s1)]["correct"] and eval_table[(it["id"], s2)]["correct"])
        p = exact_mcnemar_p(b, c)
        summary["mcnemar_tests"][f"{s1}_vs_{s2}"] = {
            "s1_only_correct": b,
            "s2_only_correct": c,
            "p_value": round(p, 6),
        }

    # Record all error cases for qualitative error analysis
    for it in items:
        iid = it["id"]
        row = {
            "id": iid,
            "category": it["category"],
            "ground_truth": it["answer"],
            "results": {
                s: {"pred": eval_table[(iid, s)]["predicted"], "correct": eval_table[(iid, s)]["correct"]}
                for s in STRATEGIES
            },
        }
        if not all(eval_table[(iid, s)]["correct"] for s in STRATEGIES):
            summary["error_cases"].append(row)

    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return items, eval_table, summary


def svg_header(w, h):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'<style>\n'
        f'  text {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; fill: #1f2937; }}\n'
        f'  .title {{ font-size: 13px; font-weight: 700; }}\n'
        f'  .axis-label {{ font-size: 11px; font-weight: 600; }}\n'
        f'  .tick {{ font-size: 10px; fill: #4b5563; }}\n'
        f'  .val {{ font-size: 9px; font-weight: 600; fill: #111827; }}\n'
        f'  .legend {{ font-size: 10px; }}\n'
        f'  .grid {{ stroke: #e5e7eb; stroke-width: 1; }}\n'
        f'  .axis {{ stroke: #374151; stroke-width: 1.2; }}\n'
        f'</style>\n'
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>\n'
    )


def make_fig1_accuracy(summary):
    w, h = 680, 340
    ml, mr, mt, mb = 55, 20, 52, 50
    pw, ph = w - ml - mr, h - mt - mb
    groups = CATEGORIES + ["overall"]
    group_labels = [CAT_LABELS[c] for c in CATEGORIES] + ["Overall (N=40)"]

    lines = [svg_header(w, h)]
    lines.append(f'<text x="{w/2}" y="20" text-anchor="middle" class="title">Accuracy (%) by Reasoning Category and Prompting Strategy</text>')

    # Legend
    lx = 95
    for idx, s in enumerate(STRATEGIES):
        x = lx + idx * 145
        lines.append(f'<rect x="{x}" y="30" width="11" height="11" rx="2" fill="{COLORS[s]}"/>')
        lines.append(f'<text x="{x+15}" y="39" class="legend">{STRAT_LABELS[s]}</text>')

    # Y grid & ticks (0 to 100)
    for yv in [0, 20, 40, 60, 80, 100]:
        y = mt + ph - (yv / 100.0) * ph
        lines.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{w-mr}" y2="{y:.1f}" class="grid"/>')
        lines.append(f'<text x="{ml-8}" y="{y+3:.1f}" text-anchor="end" class="tick">{yv}%</text>')

    # Axes
    lines.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" class="axis"/>')
    lines.append(f'<line x1="{ml}" y1="{mt+ph}" x2="{w-mr}" y2="{mt+ph}" class="axis"/>')
    lines.append(f'<text x="16" y="{mt+ph/2}" text-anchor="middle" transform="rotate(-90 16 {mt+ph/2})" class="axis-label">Accuracy (%)</text>')

    # Separator before Overall
    gw = pw / len(groups)
    sep_x = ml + 4 * gw
    lines.append(f'<line x1="{sep_x:.1f}" y1="{mt}" x2="{sep_x:.1f}" y2="{mt+ph}" stroke="#9ca3af" stroke-dasharray="4,3" stroke-width="1"/>')

    bar_w = gw * 0.17
    gap = gw * 0.03
    total_bars_w = 4 * bar_w + 3 * gap

    for gi, g in enumerate(groups):
        gx_center = ml + (gi + 0.5) * gw
        x_start = gx_center - total_bars_w / 2
        for si, s in enumerate(STRATEGIES):
            if g == "overall":
                acc = summary["strategies"][s]["accuracy"] * 100.0
            else:
                acc = summary["strategies"][s]["by_category"][g]["accuracy"] * 100.0
            bh = (acc / 100.0) * ph
            bx = x_start + si * (bar_w + gap)
            by = mt + ph - bh
            lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2" fill="{COLORS[s]}"/>')
            lines.append(f'<text x="{bx+bar_w/2:.1f}" y="{by-4:.1f}" text-anchor="middle" class="val">{acc:.0f}</text>')
        lines.append(f'<text x="{gx_center:.1f}" y="{mt+ph+18}" text-anchor="middle" class="axis-label">{group_labels[gi]}</text>')

    lines.append("</svg>")
    (FIG_DIR / "fig1_accuracy_by_category.svg").write_text("\n".join(lines), encoding="utf-8")


def make_fig2_pareto(summary):
    w, h = 680, 310
    lines = [svg_header(w, h)]
    lines.append(f'<text x="{w/2}" y="20" text-anchor="middle" class="title">Accuracy vs. Latency and Token Consumption Trade-offs (Pareto Frontier)</text>')

    # Two subplots: Left (Latency), Right (Total Tokens)
    panels = [
        {"title": "(a) Accuracy vs. Mean Latency (s)", "x0": 55, "w": 270, "mode": "latency"},
        {"title": "(b) Accuracy vs. Mean Total Tokens", "x0": 395, "w": 265, "mode": "tokens"},
    ]
    mt, ph = 55, 195
    y_min, y_max = 40.0, 105.0

    # Determine min accuracy dynamically so all points fit nicely
    min_acc = min(summary["strategies"][s]["accuracy"] * 100.0 for s in STRATEGIES)
    y_min = max(0.0, math.floor((min_acc - 10.0) / 10.0) * 10.0)
    y_max = 103.0

    for p in panels:
        x0, pw = p["x0"], p["w"]
        lines.append(f'<text x="{x0+pw/2}" y="42" text-anchor="middle" class="axis-label">{p["title"]}</text>')

        if p["mode"] == "latency":
            max_x = max(summary["strategies"][s]["mean_latency_seq"] for s in STRATEGIES) * 1.18
            x_ticks = [round(max_x * i / 4, 1) for i in range(5)]
            x_label = "Mean Latency per Problem (seconds)"
        else:
            max_x = max(summary["strategies"][s]["mean_total_tokens"] for s in STRATEGIES) * 1.18
            step = max(200, int(math.ceil(max_x / 4 / 100.0) * 100))
            max_x = step * 4
            x_ticks = [step * i for i in range(5)]
            x_label = "Mean Total Tokens per Problem"

        # Y grid
        y_step = 10 if (y_max - y_min) <= 65 else 20
        yv = int(y_min)
        while yv <= 100:
            yy = mt + ph - ((yv - y_min) / (y_max - y_min)) * ph
            lines.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x0+pw}" y2="{yy:.1f}" class="grid"/>')
            lines.append(f'<text x="{x0-6}" y="{yy+3:.1f}" text-anchor="end" class="tick">{yv}%</text>')
            yv += y_step

        # X grid & ticks
        for xv in x_ticks:
            xx = x0 + (xv / max_x) * pw
            lines.append(f'<line x1="{xx:.1f}" y1="{mt}" x2="{xx:.1f}" y2="{mt+ph}" class="grid"/>')
            lbl = f"{xv:.1f}" if p["mode"] == "latency" else f"{int(xv)}"
            lines.append(f'<text x="{xx:.1f}" y="{mt+ph+15}" text-anchor="middle" class="tick">{lbl}</text>')

        # Axes
        lines.append(f'<line x1="{x0}" y1="{mt}" x2="{x0}" y2="{mt+ph}" class="axis"/>')
        lines.append(f'<line x1="{x0}" y1="{mt+ph}" x2="{x0+pw}" y2="{mt+ph}" class="axis"/>')
        lines.append(f'<text x="{x0+pw/2}" y="{mt+ph+34}" text-anchor="middle" class="axis-label">{x_label}</text>')
        if p["mode"] == "latency":
            lines.append(f'<text x="16" y="{mt+ph/2}" text-anchor="middle" transform="rotate(-90 16 {mt+ph/2})" class="axis-label">Overall Accuracy (%)</text>')

        # Plot points and Pareto line
        pts = []
        for s in STRATEGIES:
            st = summary["strategies"][s]
            acc = st["accuracy"] * 100.0
            xv = st["mean_latency_seq"] if p["mode"] == "latency" else st["mean_total_tokens"]
            px = x0 + (xv / max_x) * pw
            py = mt + ph - ((acc - y_min) / (y_max - y_min)) * ph
            pts.append((s, xv, acc, px, py))

        # Connect in order of increasing x (Pareto curve)
        pts_sorted = sorted(pts, key=lambda t: t[1])
        pareto = []
        best_y = -1
        for pt in pts_sorted:
            if pt[2] >= best_y:
                pareto.append(pt)
                best_y = pt[2]
        if len(pareto) >= 2:
            poly = " ".join(f"{pt[3]:.1f},{pt[4]:.1f}" for pt in pareto)
            lines.append(f'<polyline points="{poly}" fill="none" stroke="#9ca3af" stroke-width="1.8" stroke-dasharray="5,3"/>')

        # Also plot parallel latency point for Self-Consistency on left panel
        if p["mode"] == "latency":
            sc = summary["strategies"]["self_consistency"]
            par_x = x0 + (sc["mean_latency_par"] / max_x) * pw
            par_y = mt + ph - ((sc["accuracy"] * 100.0 - y_min) / (y_max - y_min)) * ph
            seq_x = x0 + (sc["mean_latency_seq"] / max_x) * pw
            lines.append(f'<line x1="{par_x:.1f}" y1="{par_y:.1f}" x2="{seq_x:.1f}" y2="{par_y:.1f}" stroke="{COLORS["self_consistency"]}" stroke-width="1.2" stroke-dasharray="2,2"/>')
            lines.append(f'<circle cx="{par_x:.1f}" cy="{par_y:.1f}" r="5.5" fill="#ffffff" stroke="{COLORS["self_consistency"]}" stroke-width="2"/>')
            lines.append(f'<text x="{par_x:.1f}" y="{par_y+16:.1f}" text-anchor="middle" class="tick">SC (parallel)</text>')

        for s, xv, acc, px, py in pts:
            lines.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="{COLORS[s]}" stroke="#ffffff" stroke-width="1.5"/>')
            # Smart label placement to avoid overlap
            dy = -10
            dx = 0
            anchor = "middle"
            if s == "few_shot":
                dx = 10
                anchor = "start"
                dy = 4
            elif s == "self_consistency":
                dx = -4
                anchor = "end"
                dy = -10
            elif s == "zero_shot":
                dx = 10
                anchor = "start"
                dy = -6
            lines.append(f'<text x="{px+dx:.1f}" y="{py+dy:.1f}" text-anchor="{anchor}" class="val">{STRAT_SHORT[s]} ({acc:.1f}%)</text>')

    lines.append("</svg>")
    (FIG_DIR / "fig2_pareto_frontier.svg").write_text("\n".join(lines), encoding="utf-8")


def make_fig3_heatmap_and_tokens(items, eval_table, summary):
    w, h = 680, 300
    lines = [svg_header(w, h)]
    lines.append(f'<text x="{w/2}" y="20" text-anchor="middle" class="title">Per-Problem Correctness Matrix (N=40) and Token Breakdown</text>')

    # Top panel: 4 rows (strategies) x 40 columns (problems) heatmap
    hx, hy = 118, 44
    cell_w, cell_h = 13.0, 22.0
    gap_cat = 6.0

    # Category headers
    for ci, cat in enumerate(CATEGORIES):
        cx = hx + ci * (10 * cell_w + gap_cat) + 5 * cell_w
        lines.append(f'<text x="{cx:.1f}" y="{hy-6}" text-anchor="middle" class="axis-label">{CAT_LABELS[cat]}</text>')

    for si, s in enumerate(STRATEGIES):
        ry = hy + si * (cell_h + 4)
        lines.append(f'<text x="{hx-8}" y="{ry+14:.1f}" text-anchor="end" class="tick">{STRAT_SHORT[s]}</text>')
        for idx, it in enumerate(items):
            ci = idx // 10
            rx = hx + idx * cell_w + ci * gap_cat
            ok = eval_table[(it["id"], s)]["correct"]
            fill = "#55A868" if ok else "#E15759"
            lines.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{cell_w-1.5:.1f}" height="{cell_h-1.5:.1f}" rx="2" fill="{fill}" opacity="0.9"/>')

    # Heatmap legend
    ly = hy + 4 * (cell_h + 4) + 8
    lines.append(f'<rect x="{hx}" y="{ly}" width="11" height="11" rx="2" fill="#55A868"/>')
    lines.append(f'<text x="{hx+15}" y="{ly+9}" class="tick">Correct</text>')
    lines.append(f'<rect x="{hx+75}" y="{ly}" width="11" height="11" rx="2" fill="#E15759"/>')
    lines.append(f'<text x="{hx+90}" y="{ly+9}" class="tick">Incorrect</text>')

    # Bottom panel: Horizontal stacked bar chart of Prompt vs Completion tokens
    by0 = ly + 30
    bh = 16
    bx0 = 118
    bw_max = 480
    max_tok = max(summary["strategies"][s]["mean_total_tokens"] for s in STRATEGIES) * 1.15
    lines.append(f'<text x="{bx0 + bw_max/2}" y="{by0-8}" text-anchor="middle" class="axis-label">Mean Token Breakdown per Problem (Prompt vs. Completion Tokens)</text>')

    for si, s in enumerate(STRATEGIES):
        st = summary["strategies"][s]
        pt = st["mean_prompt_tokens"]
        ct = st["mean_completion_tokens"]
        tt = st["mean_total_tokens"]
        y = by0 + si * (bh + 8)
        wp = (pt / max_tok) * bw_max
        wc = (ct / max_tok) * bw_max
        lines.append(f'<text x="{bx0-8}" y="{y+12}" text-anchor="end" class="tick">{STRAT_SHORT[s]}</text>')
        lines.append(f'<rect x="{bx0}" y="{y}" width="{wp:.1f}" height="{bh}" fill="#60A5FA"/>')
        lines.append(f'<rect x="{bx0+wp:.1f}" y="{y}" width="{wc:.1f}" height="{bh}" fill="#1D4ED8"/>')
        lines.append(f'<text x="{bx0+wp+wc+6:.1f}" y="{y+12}" class="val">{tt:.0f} tok ({pt:.0f} in + {ct:.0f} out)</text>')

    # Token legend
    tly = by0 + 4 * (bh + 8) + 2
    lines.append(f'<rect x="{bx0}" y="{tly}" width="11" height="10" fill="#60A5FA"/>')
    lines.append(f'<text x="{bx0+15}" y="{tly+9}" class="tick">Prompt (Input) Tokens</text>')
    lines.append(f'<rect x="{bx0+150}" y="{tly}" width="11" height="10" fill="#1D4ED8"/>')
    lines.append(f'<text x="{bx0+165}" y="{tly+9}" class="tick">Completion (Output) Tokens</text>')

    lines.append("</svg>")
    (FIG_DIR / "fig3_heatmap_and_tokens.svg").write_text("\n".join(lines), encoding="utf-8")


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    items, eval_table, summary = load_and_aggregate()
    make_fig1_accuracy(summary)
    make_fig2_pareto(summary)
    make_fig3_heatmap_and_tokens(items, eval_table, summary)

    print("=== EXPERIMENT SUMMARY ===")
    print(f"Models returned: {summary['models_returned']}")
    print(f"Total API calls: {summary['n_api_calls']} | Total tokens: {summary['total_tokens_all_calls']:,} "
          f"({summary['total_prompt_tokens']:,} prompt + {summary['total_completion_tokens']:,} completion)")
    print(f"SC (k=3) agreement: {summary['sc_agreement']}")
    print()
    for s in STRATEGIES:
        st = summary["strategies"][s]
        print(f"{st['label']:24s} | Acc: {st['correct']:2d}/{st['total']} ({st['accuracy']*100:5.1f}%, 95% CI [{st['wilson_95_ci'][0]*100:.1f}%, {st['wilson_95_ci'][1]*100:.1f}%]) "
              f"| Lat(seq): {st['mean_latency_seq']:5.2f}s | Lat(par): {st['mean_latency_par']:5.2f}s | Tok: {st['mean_total_tokens']:6.1f} ({st['mean_prompt_tokens']:.0f}+{st['mean_completion_tokens']:.0f})")
        cat_str = "  ".join(f"{c[:4]}={st['by_category'][c]['correct']}/10" for c in CATEGORIES)
        print(f"   -> {cat_str}")
    print("\n=== McNemar Exact Tests ===")
    for k, v in summary["mcnemar_tests"].items():
        print(f"  {k:32s}: b={v['s1_only_correct']}, c={v['s2_only_correct']}, p={v['p_value']}")
    print(f"\nError cases count: {len(summary['error_cases'])}")
    for ec in summary["error_cases"]:
        res_s = " | ".join(f"{STRAT_SHORT[s]}={ec['results'][s]['pred']}({'OK' if ec['results'][s]['correct'] else 'X'})" for s in STRATEGIES)
        print(f"  {ec['id']} ({ec['category']}, gt={ec['ground_truth']}): {res_s}")


if __name__ == "__main__":
    main()
