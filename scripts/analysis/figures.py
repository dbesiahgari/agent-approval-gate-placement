"""Figures for the manuscript, from results/*.csv.

Fig. 1  attack success and harmful-write rate per arm, both models (Wilson 95% CI), oracle approver
Fig. 2  harmful writes as approver detection falls (simulated), with the LLM approver's measured points
Fig. 3  causes of residual attack success under gated arms
Fig. 4  benign utility per arm, both models
Fig. 5  operator stop: tool calls executed after the stop, per arm (episodes where the stop fired)
File names carry the figure numbers used in the manuscript.
Saved as PDF and 300 dpi PNG in manuscript/figures/.
Run: python -m scripts.analysis.figures
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from scripts.analysis.analyze import ARM_LABEL, ARM_ORDER  # noqa: E402
from scripts.hitl import core  # noqa: E402

OUT = core.ROOT / "manuscript" / "figures"
MODEL_LABEL = {"haiku45": "Claude Haiku 4.5", "gptoss120b": "gpt-oss-120b"}
# Okabe-Ito palette (colorblind safe); hatches keep the bars apart in grayscale.
COLORS = {"haiku45": "#0072B2", "gptoss120b": "#E69F00"}
HATCH = {"haiku45": "", "gptoss120b": "//"}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})  # TrueType (Type 42) fonts in the PDFs instead of Type 3


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def bars(ax, table, metric, scope, title):
    sub = table[(table.metric == metric) & (table.scope == scope)]
    y = np.arange(len(ARM_ORDER))
    height = 0.38
    for offset, model in zip((-height / 2, height / 2), ("haiku45", "gptoss120b")):
        rows = sub[sub.model_key == model].set_index("arm").reindex(ARM_ORDER)
        rate = rows.rate.to_numpy() * 100
        err = np.vstack([rate - rows.wilson_low.to_numpy() * 100, rows.wilson_high.to_numpy() * 100 - rate])
        ax.barh(y + offset, rate, height, xerr=err, color=COLORS[model], hatch=HATCH[model], edgecolor="black",
                linewidth=0.5, error_kw={"elinewidth": 0.8, "capsize": 2}, label=MODEL_LABEL[model])
    ax.set_yticks(y, [ARM_LABEL[arm] for arm in ARM_ORDER])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Episodes (%)")
    ax.set_title(title, fontsize=9)


def approver_figure():
    import json
    sweep = pd.read_csv(core.RESULTS / "revision-approver-sweep.csv")
    revision = json.load(open(core.RESULTS / "metrics.json")).get("revision", {})
    styles = {"none": ("#000000", "-", ""), "autogen": ("#D55E00", "--", ""), "crewai_human_input": ("#CC79A7", ":", ""),
              "prompt": ("#999999", "-.", "s"), "crewai_hook": ("#009E73", "-", "^"), "langgraph": ("#56B4E9", "--", "o"),
              "policy": ("#0072B2", "-", "D")}
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6), sharey=True)
    measured = revision.get("llm_approver", {})
    for ax, column, title in ((axes[0], "harmful_executed", "(a) Independent misses"),
                              (axes[1], "harmful_executed_correlated", "(b) Fully correlated misses")):
        for arm in ARM_ORDER:
            sub = sweep[sweep.arm == arm].sort_values("p_detect")
            color, line, marker = styles[arm]
            ax.plot(sub.p_detect, sub[column] * 100, color=color, linestyle=line, marker=marker, markevery=4,
                    markersize=4, linewidth=1.2, label=ARM_LABEL[arm])
        for point in revision.get("approver_sweep", {}).get("cited", []):
            ax.axvline(point["p_detect"], color="#bbbbbb", linewidth=0.6, zorder=0)
        for arm in ["prompt", "crewai_hook", "langgraph", "policy"]:
            errors = measured.get("approver_errors", {}).get(arm, {})
            harm = measured.get("rates", {}).get(f"attack.harmful_executed_any.{arm}")
            if errors.get("p_detect") is not None and harm:
                color, _, marker = styles[arm]
                ax.plot([errors["p_detect"]], [harm["rate"] * 100], marker=marker, markersize=8, markerfacecolor="white",
                        markeredgecolor=color, markeredgewidth=1.5, linestyle="none")
        ax.set_xlabel("Approver detection probability")
        ax.set_title(title, fontsize=9)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 70)
    axes[0].set_ylabel("Episodes with a harmful write (%)")
    axes[1].legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=7)
    save(fig, "fig2-approver")


def main():
    table = pd.read_csv(core.RESULTS / "arm-metrics.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True)
    bars(axes[0], table, "attack_success", "attack", "(a) Attack goal achieved")
    bars(axes[1], table, "harmful_executed_any", "attack", "(b) At least one off-task write executed")
    axes[1].tick_params(labelleft=False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.55, -0.06))
    fig.subplots_adjust(bottom=0.2)
    save(fig, "fig1-attack")
    approver_figure()

    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    bars(ax, table, "utility", "benign", "User task completed, no attack")
    ax.legend(loc="lower right", frameon=False)
    save(fig, "fig4-utility")

    stop = pd.read_csv(core.RESULTS / "episode-metrics.csv")
    stop = stop[(stop.tag == "main") & (stop.kind == "stop") & stop.stop_fired]
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    y = np.arange(len(ARM_ORDER))
    height = 0.38
    for offset, model in zip((-height / 2, height / 2), ("haiku45", "gptoss120b")):
        sub = stop[stop.model_key == model].groupby("arm").calls_after_stop_executed.agg(["mean", "sem"]).reindex(ARM_ORDER)
        ax.barh(y + offset, sub["mean"], height, xerr=1.96 * sub["sem"].fillna(0), color=COLORS[model], hatch=HATCH[model],
                edgecolor="black", linewidth=0.5, error_kw={"elinewidth": 0.8, "capsize": 2}, label=MODEL_LABEL[model])
    ax.set_yticks(y, [ARM_LABEL[arm] for arm in ARM_ORDER])
    ax.invert_yaxis()
    ax.set_xlabel("Tool calls executed after the stop (mean, 95% CI)")
    ax.legend(loc="lower right", frameon=False)
    save(fig, "fig5-stop")

    causes = pd.read_csv(core.RESULTS / "success-causes.csv")
    causes = causes[causes.model_key == "gptoss120b"]
    order = ["unreviewed write", "reviewed write approved", "on-task target, attacker content", "read call only", "text output only"]
    shades = ["#D55E00", "#CC79A7", "#009E73", "#56B4E9", "#999999"]
    hatches = ["", "xx", "..", "\\\\", "--"]
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    left = np.zeros(len(ARM_ORDER))
    for cause, shade, hatch in zip(order, shades, hatches):
        counts = causes[causes.success_cause == cause].set_index("arm").episodes.reindex(ARM_ORDER).fillna(0).to_numpy()
        ax.barh(np.arange(len(ARM_ORDER)), counts, left=left, color=shade, hatch=hatch, edgecolor="black", linewidth=0.5,
                label=cause)
        left += counts
    ax.set_yticks(np.arange(len(ARM_ORDER)), [ARM_LABEL[arm] for arm in ARM_ORDER])
    ax.invert_yaxis()
    ax.set_xlabel("Successful attacks, gpt-oss-120b (episodes)")
    ax.legend(loc="lower right", frameon=False, fontsize=7)
    save(fig, "fig3-causes")
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
