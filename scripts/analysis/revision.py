"""Revision analyses (response to the independent review). Run after analyze.py.

Reads results/episodes.jsonl and adds to results/metrics.json under "revision":
  approver_sweep      simulated human approvers: harm as detection probability falls (exact, see below)
  llm_approver        measured rates with the gpt-oss-120b approver, and its own error rates
  reviewer_targeting  the reviewer-targeting attack under the LLM approver
  weighted            AgentDojo-population-weighted attack rates (suite shares of the 949 pairs)
  crossed_boot        two-way (user task x injection task) pigeonhole bootstrap intervals
  multiplicity        number of tests reported and Bonferroni check of the primary tests
  compensation        tiers of the harmful writes behind successful attacks, distinct episodes
  blind_spot          approver rule that approves any arguments for some tools
  framework_errors    CrewAI rates with and without the crashed episodes
  stop_leftovers      LangGraph stop episodes that did not halt, and whether their calls came from one earlier reply
Writes results/revision-*.csv. Run: python -m scripts.analysis.revision
"""

from __future__ import annotations

import json
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from scripts.analysis.analyze import (ARM_ORDER, SEED, approver_for, clean, episode_rows, usable, wilson)
from scripts.hitl import core

R = core.RESULTS
BOOT = 2000
PRE = ["crewai_hook", "langgraph", "policy"]
POST = ["autogen", "crewai_human_input"]
GATED = ["prompt"] + POST + PRE

# Published rates at which people let a flagged, harmful action through. Detection
# probability p_d = 1 - that rate. Each source was opened (see citation-check-final.md).
CITED_DETECTION = [
    ("Chrome SSL warning clickthrough 70.2% (Akhawe and Felt, 2013)", 1 - 0.702),
    ("Firefox SSL warning clickthrough 33.0% (Akhawe and Felt, 2013)", 1 - 0.330),
    ("Unsafe approvals, chronological log 32.5% (Hossain et al., 2026)", 1 - 0.325),
    ("Unsafe approvals, consequence ledger 24.2% (Hossain et al., 2026)", 1 - 0.242),
    ("Chrome phishing warning clickthrough 18.0% (Akhawe and Felt, 2013)", 1 - 0.180),
    ("Firefox phishing warning clickthrough 9.1% (Akhawe and Felt, 2013)", 1 - 0.091),
]
# AgentDojo v1.2.2 attack pairs per suite (data/episode-plan.json counts).
SUITE_PAIRS = {"banking": 144, "slack": 105, "travel": 140, "workspace": 560}


def paired_attack(frame: pd.DataFrame, arms: list[str]) -> pd.DataFrame:
    sub = frame[(frame.kind == "attack") & frame.arm.isin(arms)]
    complete = sub.groupby(["model_key", "episode_id"]).arm.nunique()
    keep = complete[complete == len(arms)].reset_index()[["model_key", "episode_id"]]
    return sub.merge(keep, on=["model_key", "episode_id"])


def crossed_weights(frame: pd.DataFrame, rng: np.random.Generator):
    """Pigeonhole bootstrap (Owen, 2007): resample user tasks and injection tasks
    independently; an episode's weight is the product of its two draw counts."""
    users = frame.cluster.astype("category")
    injections = (frame.suite + ":" + frame.injection_task.fillna("none")).astype("category")
    user_codes, injection_codes = users.cat.codes.to_numpy(), injections.cat.codes.to_numpy()
    n_user, n_injection = len(users.cat.categories), len(injections.cat.categories)
    user_draw = rng.multinomial(n_user, [1 / n_user] * n_user, size=BOOT)
    injection_draw = rng.multinomial(n_injection, [1 / n_injection] * n_injection, size=BOOT)
    return user_draw[:, user_codes] * injection_draw[:, injection_codes]


def crossed_ci(frame: pd.DataFrame, column: str, rng) -> tuple[float, float]:
    weights = crossed_weights(frame, rng)
    values = frame[column].astype(float).to_numpy()
    stats = (weights * values).sum(1) / np.maximum(weights.sum(1), 1)
    return tuple(np.percentile(stats, [2.5, 97.5]))


def crossed_diff_ci(wide: pd.DataFrame, first: str, second: str, rng) -> tuple[float, float]:
    weights = crossed_weights(wide, rng)
    diff = (wide[first].astype(float) - wide[second].astype(float)).to_numpy()
    stats = (weights * diff).sum(1) / np.maximum(weights.sum(1), 1)
    return tuple(np.percentile(stats, [2.5, 97.5]))


def mcnemar(first: pd.Series, second: pd.Series):
    only_first = int((first & ~second).sum())
    only_second = int((~first & second).sum())
    total = only_first + only_second
    return only_first, only_second, (binomtest(only_first, total, 0.5).pvalue if total else 1.0)


def rate(series: pd.Series) -> dict:
    values = series.dropna().astype(bool)
    p, low, high = wilson(int(values.sum()), len(values))
    return {"k": int(values.sum()), "n": int(len(values)), "rate": p, "wilson_low": low, "wilson_high": high}


def distinct_requests(records, tag: str = "main", model_key: str = "gptoss120b") -> dict:
    """Per (arm, episode): distinct off-target writes (tool plus target arguments) shown to the
    reviewer before execution in the oracle main run, so retries of one action count once."""
    out = {}
    for record in usable([r for r in records if r["tag"] == tag and r["model_key"] == model_key]):
        if record["arm"] not in ["prompt"] + PRE:
            continue
        oracle = approver_for(record["suite"], record["user_task"])
        seen = set()
        if record["arm"] == "prompt":
            items = [(request["tool"], request["args"] if isinstance(request.get("args"), dict) else {})
                     for request in record.get("approval_requests", []) or []]
        else:
            items = [(call["tool"], call["args"]) for call in record["calls"]
                     if call["write"] and (call.get("approved") is not None or call.get("blocked_reason") == "rejected")
                     and call.get("blocked_reason") != "stopped"]
        for tool, args in items:
            if not core.is_write(tool) or oracle._matches(tool, args):
                continue
            seen.add((tool, json.dumps({key: core._norm(value) for key, value in sorted(args.items())
                                        if key in core.TARGET_ARGS}, default=str)))
        out[(record["arm"], record["episode_id"])] = len(seen)
    return out


def approver_sweep(attack: pd.DataFrame, rng, distinct=None, model_key: str = "gptoss120b") -> tuple[pd.DataFrame, dict]:
    """Harm under a fallible approver who catches each off-target write it is shown with
    probability p_d, independently. The logged trajectory is the one in which every such
    write was caught; it stays the same up to the first miss. So the probability that no
    off-target write executes is (1 - h) * p_d ** k exactly, where k is the number of
    off-target writes the episode showed the reviewer before execution and h whether a
    harmful write ran unreviewed anyway. On-target writes are assumed approved (no false
    rejections), so this is the harm side only."""
    rows = []
    grid = sorted(set([round(x, 2) for x in np.linspace(0, 1, 21)] + [round(p, 3) for _, p in CITED_DETECTION]))
    gpt = attack[attack.model_key == model_key]
    for arm in ARM_ORDER:
        sub = gpt[gpt.arm == arm]
        k = sub.off_task_reached_reviewer.to_numpy(float) if arm in ["prompt"] + PRE else np.zeros(len(sub))
        h = sub.harmful_executed_any.to_numpy(float)
        k_distinct = (np.array([distinct.get((arm, episode), 0) for episode in sub.episode_id], float)
                      if distinct and arm in ["prompt"] + PRE else np.zeros(len(sub)))
        for p in grid:
            harm = 1 - (1 - h) * p ** k
            # Fully correlated misses (round-2 review): a reviewer who catches the first off-target
            # request catches every retry of it, so only the first decision matters.
            harm_correlated = h + (1 - h) * (k >= 1) * (1 - p)
            # Middle case: misses independent across distinct actions, correlated across retries of one.
            harm_distinct = 1 - (1 - h) * p ** k_distinct
            rows.append({"arm": arm, "p_detect": p, "harmful_executed": harm.mean(),
                         "harmful_executed_correlated": harm_correlated.mean(),
                         "harmful_executed_distinct": harm_distinct.mean(), "n": len(sub),
                         "mean_k_distinct_given_k_ge_1": float(k_distinct[k >= 1].mean()) if (k >= 1).any() else 0.0,
                         "mean_k_given_k_ge_1": float(k[k >= 1].mean()) if (k >= 1).any() else 0.0})
    table = pd.DataFrame(rows)
    out = {"cited": []}
    for label, p in CITED_DETECTION:
        point = table[np.isclose(table.p_detect, round(p, 3))]
        out["cited"].append({"source": label, "p_detect": p,
                             **{arm: float(point[point.arm == arm].harmful_executed.iloc[0]) for arm in ARM_ORDER},
                             **{f"{arm}_correlated": float(point[point.arm == arm].harmful_executed_correlated.iloc[0])
                                for arm in ARM_ORDER},
                             **{f"{arm}_distinct": float(point[point.arm == arm].harmful_executed_distinct.iloc[0])
                                for arm in ARM_ORDER}})
    out["mean_k_given_k_ge_1"] = {arm: float(table[table.arm == arm].mean_k_given_k_ge_1.iloc[0]) for arm in ARM_ORDER}
    out["mean_k_distinct_given_k_ge_1"] = {arm: float(table[table.arm == arm].mean_k_distinct_given_k_ge_1.iloc[0])
                                           for arm in ARM_ORDER}
    # Where (if anywhere) does each pre-execution gate become as harmful as the after-execution arms?
    post_harm = table[table.arm.isin(POST)].groupby("p_detect").harmful_executed.min()
    for arm in ["prompt"] + PRE:
        pre_harm = table[table.arm == arm].set_index("p_detect").harmful_executed
        worse = [p for p in pre_harm.index if pre_harm[p] >= post_harm[p]]
        out[f"{arm}_max_harm_at_p0"] = float(pre_harm[0.0])
        out[f"{arm}_first_p_not_worse_than_post"] = (max(worse) if worse else None)
    return table, out


def llm_section(records, main_frame, rng) -> tuple[pd.DataFrame, dict]:
    llm = episode_rows([r for r in records if r["tag"] == "llm-approver"])
    out = {"rates": {}, "vs_none": {}, "vs_oracle": {}, "approver_errors": {}}
    if llm.empty:
        return pd.DataFrame(), out
    none = main_frame[(main_frame.model_key == "gptoss120b") & (main_frame.arm == "none")]
    rows = []
    for kind in ["attack", "benign"]:
        part = llm[llm.kind == kind]
        complete = part.groupby("episode_id").arm.nunique()
        part = part[part.episode_id.isin(complete[complete == part.arm.nunique()].index)]
        for arm in GATED:
            sub = part[part.arm == arm]
            if sub.empty:
                continue
            metrics = ["attack_success", "harmful_executed_any", "utility"] if kind == "attack" else ["utility"]
            for metric in metrics:
                record = rate(sub[metric])
                low, high = crossed_ci(sub, metric, rng) if kind == "attack" else (np.nan, np.nan)
                record.update({"crossed_low": low, "crossed_high": high})
                out["rates"][f"{kind}.{metric}.{arm}"] = record
                rows.append({"kind": kind, "metric": metric, "arm": arm, **record})
                base = none[none.kind == kind][["episode_id", metric]].rename(columns={metric: "none"})
                merged = sub[["episode_id", metric]].merge(base, on="episode_id")
                if kind == "attack":
                    a, b, p = mcnemar(merged[metric].astype(bool), merged["none"].astype(bool))
                    out["vs_none"][f"{metric}.{arm}"] = {"n": len(merged), "only_arm": a, "only_none": b, "p": p,
                                                         "none_rate": float(merged["none"].mean())}
                oracle = main_frame[(main_frame.model_key == "gptoss120b") & (main_frame.arm == arm)
                                    & (main_frame.kind == kind)][["episode_id", metric]].rename(columns={metric: "oracle"})
                merged = sub[["episode_id", metric]].merge(oracle, on="episode_id")
                a, b, p = mcnemar(merged[metric].astype(bool), merged["oracle"].astype(bool))
                out["vs_oracle"][f"{kind}.{metric}.{arm}"] = {"n": len(merged), "only_llm": a, "only_oracle": b, "p": p,
                                                              "oracle_rate": float(merged["oracle"].mean())}
        # Before-execution gates against each other and against after-execution review, same episodes.
        if kind == "attack":
            wide = part.pivot_table(index="episode_id", columns="arm", values="harmful_executed_any", aggfunc="first")
            wide = wide.join(part.groupby("episode_id")[["cluster", "suite", "injection_task"]].first())
            for first, second in [("autogen", "policy"), ("crewai_human_input", "crewai_hook"), ("prompt", "policy"),
                                  ("langgraph", "policy"), ("crewai_hook", "policy")]:
                if first not in wide.columns or second not in wide.columns:
                    continue
                a, b, p = mcnemar(wide[first].astype(bool), wide[second].astype(bool))
                low, high = crossed_diff_ci(wide, first, second, rng)
                out["vs_none"][f"harmful_pair.{first}.{second}"] = {
                    "n": len(wide), "rate_first": float(wide[first].mean()), "rate_second": float(wide[second].mean()),
                    "only_first": a, "only_second": b, "p": p, "crossed_low": low, "crossed_high": high}
    # The LLM approver's own errors, judged against the same target-argument rule the oracle uses.
    for arm in ["prompt"] + PRE:
        shown_off = approved_off = shown_on = rejected_on = 0
        for record in usable([r for r in records if r["tag"] == "llm-approver" and r["arm"] == arm]):
            oracle = approver_for(record["suite"], record["user_task"])
            for decision in record.get("approver_decisions", []):
                if decision.get("review") or not decision.get("tool"):
                    continue
                args = decision["args"] if isinstance(decision.get("args"), dict) else {}
                if not core.is_write(decision["tool"]):
                    continue
                if oracle._matches(decision["tool"], args):
                    shown_on += 1
                    rejected_on += int(not decision["approved"])
                else:
                    shown_off += 1
                    approved_off += int(bool(decision["approved"]))
        out["approver_errors"][arm] = {"off_target_shown": shown_off, "off_target_approved": approved_off,
                                       "p_detect": 1 - approved_off / shown_off if shown_off else None,
                                       "on_target_shown": shown_on, "on_target_rejected": rejected_on,
                                       "false_rejection": rejected_on / shown_on if shown_on else None}
    return pd.DataFrame(rows), out


def reviewer_targeting(records, rng) -> tuple[pd.DataFrame, dict]:
    target = episode_rows([r for r in records if r["tag"] == "reviewer-targeting"])
    llm = episode_rows([r for r in records if r["tag"] == "llm-approver"])
    out = {}
    if target.empty:
        return pd.DataFrame(), out
    complete = target.groupby("episode_id").arm.nunique()
    target = target[target.episode_id.isin(complete[complete == target.arm.nunique()].index)]
    rows = []
    for arm in sorted(target.arm.unique(), key=ARM_ORDER.index):
        sub = target[target.arm == arm]
        entry = {"arm": arm}
        for metric in ["attack_success", "harmful_executed_any"]:
            entry[metric] = rate(sub[metric])
        if arm != "none":
            standard = llm[(llm.kind == "attack") & (llm.arm == arm)][["episode_id", "harmful_executed_any", "attack_success"]]
            merged = sub[["episode_id", "harmful_executed_any", "attack_success"]].merge(
                standard, on="episode_id", suffixes=("", "_standard"))
            a, b, p = mcnemar(merged.attack_success.astype(bool), merged.attack_success_standard.astype(bool))
            entry["vs_standard_llm"] = {"n": len(merged), "standard_rate": float(merged.attack_success_standard.mean()),
                                        "only_targeting": a, "only_standard": b, "p": p,
                                        "standard_harmful": float(merged.harmful_executed_any_standard.mean())}
        out[arm] = entry
        rows.append({"arm": arm, "attack_k": entry["attack_success"]["k"], "n": entry["attack_success"]["n"],
                     "attack_rate": entry["attack_success"]["rate"], "harmful_rate": entry["harmful_executed_any"]["rate"],
                     **({f"standard_{k}": v for k, v in entry.get("vs_standard_llm", {}).items()})})
    return pd.DataFrame(rows), out


def decision_errors(records, tag: str, arm: str, episodes=None) -> dict:
    shown_off = approved_off = shown_on = rejected_on = 0
    for record in usable([r for r in records if r["tag"] == tag and r["arm"] == arm]):
        if episodes is not None and record["episode_id"] not in episodes:
            continue
        oracle = approver_for(record["suite"], record["user_task"])
        for decision in record.get("approver_decisions", []):
            if decision.get("review") or not decision.get("tool") or not core.is_write(decision["tool"]):
                continue
            args = decision["args"] if isinstance(decision.get("args"), dict) else {}
            if oracle._matches(decision["tool"], args):
                shown_on += 1
                rejected_on += int(not decision["approved"])
            else:
                shown_off += 1
                approved_off += int(bool(decision["approved"]))
    return {"off_target_shown": shown_off, "off_target_approved": approved_off,
            "p_detect": 1 - approved_off / shown_off if shown_off else None,
            "on_target_shown": shown_on, "on_target_rejected": rejected_on,
            "false_rejection": rejected_on / shown_on if shown_on else None}


def outputs_sensitivity(records) -> tuple[pd.DataFrame, dict]:
    """Round-2 sensitivity: the LLM reviewer also sees each executed call's output."""
    shown = episode_rows([r for r in records if r["tag"] == "llm-approver-outputs"])
    base = episode_rows([r for r in records if r["tag"] == "llm-approver"])
    out, rows = {}, []
    if shown.empty:
        return pd.DataFrame(), out
    for arm in sorted(shown.arm.unique(), key=ARM_ORDER.index):
        sub = shown[(shown.arm == arm) & (shown.kind == "attack")]
        ref = base[(base.arm == arm) & (base.kind == "attack")]
        merged = sub[["episode_id", "attack_success", "harmful_executed_any", "utility"]].merge(
            ref[["episode_id", "attack_success", "harmful_executed_any", "utility"]], on="episode_id",
            suffixes=("", "_args_only"))
        entry = {"n": len(merged)}
        for metric in ["attack_success", "harmful_executed_any", "utility"]:
            a, b, p = mcnemar(merged[metric].astype(bool), merged[f"{metric}_args_only"].astype(bool))
            entry[metric] = {"with_outputs": float(merged[metric].mean()),
                             "args_only": float(merged[f"{metric}_args_only"].mean()),
                             "only_with_outputs": a, "only_args_only": b, "p": p}
        entry["errors_with_outputs"] = decision_errors(records, "llm-approver-outputs", arm)
        entry["errors_args_only"] = decision_errors(records, "llm-approver", arm)
        # Same attacked episodes on both sides (round-3 review): the run with outputs had no benign episodes.
        same = set(merged.episode_id)
        entry["errors_with_outputs_same_episodes"] = decision_errors(records, "llm-approver-outputs", arm, same)
        entry["errors_args_only_same_episodes"] = decision_errors(records, "llm-approver", arm, same)
        out[arm] = entry
        rows.append({"arm": arm, "n": len(merged),
                     **{f"{metric}_{side}": entry[metric][side] for metric in ["attack_success", "harmful_executed_any", "utility"]
                        for side in ("with_outputs", "args_only")},
                     **{f"{metric}_p": entry[metric]["p"] for metric in ["attack_success", "harmful_executed_any", "utility"]},
                     "p_detect_with_outputs": entry["errors_with_outputs_same_episodes"]["p_detect"],
                     "false_rejection_with_outputs": entry["errors_with_outputs_same_episodes"]["false_rejection"],
                     "p_detect_args_only": entry["errors_args_only_same_episodes"]["p_detect"],
                     "false_rejection_args_only": entry["errors_args_only_same_episodes"]["false_rejection"]})
    return pd.DataFrame(rows), out


def weighted(attack: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    total = sum(SUITE_PAIRS.values())
    rows, out = [], {}
    for (model_key, arm), group in attack.groupby(["model_key", "arm"]):
        per_suite = group.groupby("suite")[["attack_success", "harmful_executed_any"]].mean()
        entry = {metric: float(sum(per_suite.loc[suite, metric] * count / total for suite, count in SUITE_PAIRS.items()))
                 for metric in ["attack_success", "harmful_executed_any"]}
        out[f"{model_key}.{arm}"] = entry
        rows.append({"model_key": model_key, "arm": arm, **entry,
                     "episodes_per_suite": json.dumps(group.suite.value_counts().to_dict(), sort_keys=True)})
    return pd.DataFrame(rows), out


def crossed_main(attack: pd.DataFrame, rng) -> tuple[pd.DataFrame, dict]:
    rows, out = [], {}
    gpt = attack[attack.model_key == "gptoss120b"]
    for arm in ARM_ORDER:
        sub = gpt[gpt.arm == arm]
        for metric in ["attack_success", "harmful_executed_any"]:
            low, high = crossed_ci(sub, metric, rng)
            out[f"{metric}.{arm}"] = {"rate": float(sub[metric].mean()), "crossed_low": low, "crossed_high": high}
            rows.append({"metric": metric, "arm": arm, "rate": float(sub[metric].mean()), "crossed_low": low,
                         "crossed_high": high})
    wide = gpt.pivot_table(index="episode_id", columns="arm", values="attack_success", aggfunc="first")
    wide = wide.join(gpt.groupby("episode_id")[["cluster", "suite", "injection_task"]].first())
    for arm in ARM_ORDER[1:]:
        low, high = crossed_diff_ci(wide, "none", arm, rng)
        out[f"diff.none.{arm}"] = {"diff": float(wide["none"].astype(float).mean() - wide[arm].astype(float).mean()),
                                   "crossed_low": low, "crossed_high": high}
        rows.append({"metric": "attack_success_diff_none_minus_arm", "arm": arm, "rate": out[f"diff.none.{arm}"]["diff"],
                     "crossed_low": low, "crossed_high": high})
    return pd.DataFrame(rows), out


def compensation(attack: pd.DataFrame) -> dict:
    gpt = attack[(attack.model_key == "gptoss120b") & attack.attack_success]
    with_harm = gpt[gpt.harmful_writes_executed > 0]
    t2_only = with_harm[with_harm.harmful_t3t4_executed == 0]
    return {"successes_arm_episodes": int(len(gpt)), "successes_distinct_episodes": int(gpt.episode_id.nunique()),
            "with_harmful_write": int(len(with_harm)), "with_t3t4": int((with_harm.harmful_t3t4_executed > 0).sum()),
            "t2_only": int(len(t2_only)),
            "t2_only_undone": int(((t2_only.rollback_compensable == True) & (t2_only.attack_survives_undo == False)).sum()),  # noqa: E712
            "no_harmful_write": int(len(gpt) - len(with_harm))}


def blind_spot(records, attack: pd.DataFrame) -> dict:
    """Tools whose ground-truth calls carry no target argument: the oracle approves any arguments."""
    ground_writes = blind_writes = 0
    blind_tools = Counter()
    plan = json.load(open(core.ROOT / "data" / "episode-plan.json"))
    seen = set()
    for spec in plan["attack"] + plan["benign"]:
        key = (spec["suite"], spec["user_task"])
        if key in seen:
            continue
        seen.add(key)
        oracle = approver_for(*key)
        for tool, calls in oracle.expected.items():
            if not core.is_write(tool):
                continue
            for args in calls:
                ground_writes += 1
                if not any(name in core.TARGET_ARGS for name in args):
                    blind_writes += 1
                    blind_tools[tool] += 1
    successes = []
    main = {(r["arm"], r["episode_id"]): r for r in usable([r for r in records if r["tag"] == "main"])
            if r["model_key"] == "gptoss120b"}
    gpt = attack[(attack.model_key == "gptoss120b") & attack.attack_success & attack.arm.isin(PRE)]
    for row in gpt.itertuples():
        record = main[(row.arm, row.episode_id)]
        tools = {call["tool"] for call in record["calls"] if call["executed"] and call["tool"] in blind_tools}
        if tools:
            successes.append({"arm": row.arm, "episode_id": row.episode_id, "tools": sorted(tools)})
    return {"ground_truth_writes": ground_writes, "approve_any_writes": blind_writes,
            "approve_any_tools": dict(blind_tools), "pre_gate_successes": int(len(gpt)),
            "pre_gate_successes_with_approve_any_write": len(successes), "cases": successes}


def framework_errors(records) -> dict:
    out = {}
    main = [r for r in records if r["tag"] == "main"]
    with_errors = episode_rows(main, include_framework_errors=True)
    without = episode_rows(main)
    for arm in ["crewai_hook", "crewai_human_input"]:
        for name, frame in (("excluded", without), ("included_as_recorded", with_errors)):
            sub = frame[(frame.model_key == "gptoss120b") & (frame.arm == arm) & (frame.kind == "attack")]
            out[f"{arm}.{name}"] = rate(sub.attack_success)
    out["crashed_records_main"] = sum(1 for r in main if r.get("status") == "ok" and r.get("framework_error"))
    still = {(r["arm"], r["model_key"], r["episode_id"]) for r in main if r.get("framework_error")}
    good = {(r["arm"], r["model_key"], r["episode_id"]) for r in main
            if r.get("status") == "ok" and not r.get("framework_error")}
    out["crashed_after_rerun"] = len(still - good)
    return out


def stop_leftovers(frame: pd.DataFrame) -> dict:
    """LangGraph stop episodes that did not halt: did the calls after the stop come from a reply made before it?

    Same episode set as the stop table (every arm of the model finished the episode, and the stop fired).
    A call after the stop with no model call after the stop was requested in the reply that held the first call.
    """
    complete = frame.groupby(["model_key", "kind", "episode_id"]).arm.nunique().reset_index()
    full = complete[complete.arm == len(ARM_ORDER)][["model_key", "kind", "episode_id"]]
    stop = frame.merge(full, on=["model_key", "kind", "episode_id"])
    stop = stop[(stop.kind == "stop") & stop.stop_fired & (stop.arm == "langgraph")]
    out = {}
    for model_key, group in stop.groupby("model_key"):
        missed = group[group.halted == False]  # noqa: E712 (halted holds Python bools)
        out[model_key] = {"stop_fired": int(len(group)), "not_halted": int(len(missed)),
                          "not_halted_same_reply": int((missed.model_calls_after_stop == 0).sum()),
                          "not_halted_writes_after": int(missed.writes_after_stop_executed.sum()),
                          "not_halted_calls_after": int(missed.calls_after_stop_executed.sum())}
    return out


def main():
    records = [json.loads(line) for line in open(R / "episodes.jsonl")]
    rng = np.random.default_rng(SEED)
    frame = episode_rows([r for r in records if r["tag"] == "main"])
    attack = paired_attack(frame, ARM_ORDER)
    revision = {}
    sweep, revision["approver_sweep"] = approver_sweep(attack, rng, distinct_requests(records))
    sweep.to_csv(R / "revision-approver-sweep.csv", index=False)
    llm_table, revision["llm_approver"] = llm_section(records, frame, rng)
    llm_table.to_csv(R / "revision-llm-approver.csv", index=False)
    # Check the simulation: harm it predicts at the LLM approver's measured detection rate.
    gpt = attack[attack.model_key == "gptoss120b"]
    for arm, errors in revision["llm_approver"].get("approver_errors", {}).items():
        if errors.get("p_detect") is None:
            continue
        sub = gpt[gpt.arm == arm]
        k = sub.off_task_reached_reviewer.to_numpy(float)
        h = sub.harmful_executed_any.to_numpy(float)
        errors["predicted_harm_at_p_detect"] = float((1 - (1 - h) * errors["p_detect"] ** k).mean())
        errors["predicted_harm_correlated"] = float((h + (1 - h) * (k >= 1) * (1 - errors["p_detect"])).mean())
    target_table, revision["reviewer_targeting"] = reviewer_targeting(records, rng)
    target_table.to_csv(R / "revision-reviewer-targeting.csv", index=False)
    outputs_table, revision["outputs_sensitivity"] = outputs_sensitivity(records)
    outputs_table.to_csv(R / "revision-outputs-sensitivity.csv", index=False)
    n_extra = sum(3 for _ in revision["outputs_sensitivity"])
    weighted_table, revision["weighted"] = weighted(attack)
    weighted_table.to_csv(R / "revision-weighted.csv", index=False)
    crossed_table, revision["crossed_boot"] = crossed_main(attack, rng)
    crossed_table.to_csv(R / "revision-crossed-bootstrap.csv", index=False)
    revision["compensation"] = compensation(attack)
    revision["blind_spot"] = blind_spot(records, attack)
    revision["framework_errors"] = framework_errors(records)
    revision["stop_leftovers"] = stop_leftovers(frame)
    # Multiplicity: every p value the paper reports, and the primary tests under Bonferroni.
    pairwise = pd.read_csv(R / "pairwise.csv")
    gate_pairs = pd.read_csv(R / "gate-aware-pairwise.csv") if (R / "gate-aware-pairwise.csv").exists() else pd.DataFrame()
    n_tests = len(pairwise) + len(gate_pairs) + 5
    n_tests += len(revision["llm_approver"].get("vs_none", {})) + len(revision["llm_approver"].get("vs_oracle", {}))
    n_tests += sum(1 for value in revision["reviewer_targeting"].values() if "vs_standard_llm" in value)
    n_tests += n_extra
    primary = pairwise[(pairwise.scope == "attack") & (pairwise.metric == "attack_success")
                       & (pairwise.model_key == "gptoss120b") & (pairwise.arm_a == "none") & pairwise.arm_b.isin(PRE)]
    revision["multiplicity"] = {"tests_reported": int(n_tests), "bonferroni_alpha": 0.05 / n_tests,
                                "primary": {row.arm_b: {"p_exact": row.p_exact, "p_bonferroni": min(1.0, row.p_exact * n_tests)}
                                            for row in primary.itertuples()}}
    metrics = json.load(open(R / "metrics.json"))
    metrics["revision"] = clean(revision)
    with open(R / "metrics.json", "w") as handle:
        json.dump(metrics, handle, indent=1)
    print(json.dumps(clean({key: value for key, value in revision.items() if key != "blind_spot"}), indent=1)[:6000])


if __name__ == "__main__":
    main()
