"""Freeze selection, then run a retrospective, equal-cost SST ranking comparison."""
import argparse
from datetime import datetime, timezone
from itertools import product
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import pandas as pd
import scipy
from scipy.stats import t as student_t

from archive import PHASES, Temperatures, audit, sha, verified_paths

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "protocol.json"
STRATEGIES = ("A", "B", "C")
METRICS = {
    "width": ("width", None),
    "declared": ("declared", None),
    "correct_resolved": ("correct", "resolved"),
    "wrong_resolved": ("wrong", "resolved"),
    "wrong_given_declared": ("wrong", "declared_resolved"),
}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def put(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def get(path):
    return json.loads(path.read_text(encoding="utf-8"))


def file_hashes():
    return {name: sha(HERE / name) for name in ("archive.py", "experiment.py", "protocol.json")}


def read_values(frame, reader):
    return np.fromiter((reader.read(r.month, r.row) for r in frame.itertuples()),
                       dtype=float, count=len(frame))


def date_blocks(dates, starts):
    return np.searchsorted(starts, dates.dt.month.to_numpy(), side="right") - 1


def score_weights(frame, pooled):
    if pooled:
        per_day = frame.groupby("day").day.transform("size").to_numpy()
        return 1.0 / (frame.day.nunique() * per_day)
    return np.full(len(frame), 1.0 / len(frame))


def temperatures_box(frame, mode, box, slack):
    if mode == "box":
        return np.full(len(frame), box[0]), np.full(len(frame), box[1])
    low = np.maximum(box[0], np.minimum(frame.O, frame.A).to_numpy() - slack[mode])
    high = np.minimum(box[1], np.maximum(frame.O, frame.A).to_numpy() + slack[mode])
    if (low > high).any():
        raise ValueError("One or more development envelope boxes have empty intersections")
    return low, high


def freeze(private, out, root, cfg):
    audit_stamp = get(private / "audit.json")
    if sha(private / "candidates.pkl") != audit_stamp["candidates_sha256"]:
        raise ValueError("Blinded candidate cache differs from its audit digest")
    verified_paths(root)
    candidates = pd.read_pickle(private / "candidates.pkl")
    dev = candidates[candidates.partition.eq("development")]
    dev_months = dev.month.unique()
    reader = Temperatures(root, dev_months)
    dev_y = read_values(dev, reader)
    base_low, base_high = cfg["rules"]["primary_box_celsius"]
    if not np.all((dev_y >= base_low) & (dev_y <= base_high)):
        raise ValueError("A development reading violates the prespecified Phase 5 box")
    excess = np.maximum.reduce([np.minimum(dev.O, dev.A) - dev_y,
                                dev_y - np.maximum(dev.O, dev.A), np.zeros(len(dev))])
    q = cfg["rules"]["sensitivity_quantile"]
    pad = {"proxy_q95": float(np.quantile(excess, q, method=cfg["rules"]["sensitivity_quantile_method"])),
           "proxy_devmax": float(excess.max())}
    held = candidates[candidates.partition.eq("held")].sort_values(["alias", "day"])
    if int(held.date.dt.year.min()) != cfg["holdout_year"] or int(held.date.dt.year.max()) != cfg["holdout_year"]:
        raise ValueError("Holdout years do not match")
    starts = cfg["reference"]["block_start_months"]
    block = pd.Series(date_blocks(held.date, starts), index=held.index)
    seeds = range(cfg["strategies"]["A"]["seed_start"],
                  cfg["strategies"]["A"]["seed_start"] + cfg["strategies"]["A"]["seed_count"])
    priorities = pd.DataFrame([np.random.default_rng(seed).random(len(held)) for seed in seeds],
                              columns=held.index)
    plans = []
    for deleted in [-1, *range(len(starts))]:
        eligible = held.loc[block.ne(deleted)]
        designs = [("platform", tag, frame) for tag, frame in eligible.groupby("alias")]
        if deleted == -1:
            designs.append(("pooled", "all_held", eligible))
        for design, case, frame in designs:
            w = score_weights(frame, design == "pooled")
            q_abs = 2 * w * abs(frame.E - frame["T"]).to_numpy()
            rank_A = np.argsort(priorities.loc[:, frame.index].to_numpy(), axis=1, kind="stable").tolist()
            rank_B = np.argsort(-abs(frame.O - frame.A).to_numpy(), kind="stable").tolist()
            for mode in ("box", *pad):
                lower, upper = temperatures_box(frame, mode, [base_low, base_high], pad)
                rank_C = np.argsort(-q_abs * (upper - lower), kind="stable").tolist()
                plans.append(dict(design=design, deleted_block=deleted, case=case, mode=mode,
                    candidate_index=frame.index.tolist(), w=w.tolist(), lo=lower.tolist(), hi=upper.tolist(),
                    A=rank_A, B=[rank_B], C=[rank_C]))
    plan_path = private / "plan.json"
    put(plan_path, plans)
    receipt = dict(frozen_at_utc=utc_now(), stage="before this replay queried held SST",
                   phase5_base=cfg["phase5_base"], file_sha256=file_hashes(),
                   plan_sha256=sha(plan_path), candidates_sha256=sha(private / "candidates.pkl"),
                   audit_sha256=sha(private / "audit.json"), audit=audit_stamp,
                   held_candidate_count=len(held), held_sst_queried=False, orders_frozen=len(plans),
                   dev_platform_days=len(dev), dev_platforms=dev.alias.nunique(),
                   sensitivity_expansion_degC=pad,
                   random_seeds=list(seeds),
                   note="Internal timestamp and checksum. Historical archives and summaries were already inspected.")
    put(private / "freeze.json", receipt)
    put(out / "freeze_receipt.json", receipt)
    return receipt


def decision_sign(lo, hi, eps):
    return np.where(np.asarray(lo) > eps, 1, np.where(np.asarray(hi) < -eps, -1, 0))


def exact_path(q, midpoint, lo, hi, order, fetch, eps):
    """Frozen Cartesian box; one exact reference operand returned per selected index."""
    q, midpoint, lo, hi = (np.asarray(x)[order] for x in (q, midpoint, lo, hi))
    y = np.asarray([fetch(i) for i in order], dtype=float)
    floor, ceiling = q * (midpoint - lo), q * (midpoint - hi)
    lower, upper = np.minimum(floor, ceiling), np.maximum(floor, ceiling)
    seen = np.r_[0.0, np.cumsum(q * (midpoint - y))]
    lower = seen + np.r_[np.cumsum(lower[::-1])[::-1], 0.0]
    upper = seen + np.r_[np.cumsum(upper[::-1])[::-1], 0.0]
    violations = np.r_[0, np.cumsum((y < lo) | (y > hi))]
    safe = (violations == 0)
    safe[-1] = True
    sign = np.where(safe, decision_sign(lower, upper, eps), 0)
    return lower, upper, sign, violations


def block_reference(loss, w, blocks, cfg):
    occupied = np.unique(blocks)
    mean = float(w @ loss)
    shares = np.array([w[blocks == b].sum() for b in occupied])
    deleted = np.array([np.average(loss[blocks != b], weights=w[blocks != b])
                        for b in occupied]) if len(occupied) >= 2 else np.array([])
    lo, hi = np.nan, np.nan
    if len(deleted):
        se = np.sqrt((len(deleted) - 1) / len(deleted) * np.sum((deleted - deleted.mean())**2))
        half = student_t.ppf(1 - cfg["reference"]["alpha"] / 2, len(deleted) - 1) * se
        lo, hi = mean - half, mean + half
    eps = cfg["rules"]["decision_epsilon_degC2"]
    direction = int(decision_sign(mean, mean, eps))
    r = cfg["reference"]
    reasons = []
    if len(loss) < r["min_site_days"]:
        reasons.append("days_below_min")
    if len(occupied) < r["min_occupied_blocks"]:
        reasons.append("blocks_below_min")
    if shares.max() > r["max_block_weight"] + 1e-12:
        reasons.append("one_block_exceeds_weight_limit")
    if int(decision_sign(lo, hi, eps)) == 0 or not len(deleted) or not np.all(decision_sign(deleted, deleted, eps) == direction):
        reasons.append("unstable_block_sign")
    return dict(contrast=mean, block_lo=lo, block_hi=hi, n=len(loss), occupied_blocks=len(occupied),
                max_block_weight=float(shares.max()), finite_sample_sign=direction,
                resolved_sign=direction if not reasons else 0, unresolved_reason=";".join(reasons))


def compatibility(private, out, reader, primary_box):
    phase4 = pd.read_csv(PHASES / "phase_04_validation/logs/matching.csv")
    radii = phase4.query("km == 20 and h == 3 and split == 'cal'").iloc[0]
    old = phase4.query("km == 20 and h == 3 and split == 'hold'").iloc[0]
    a = pd.read_pickle(private / "ledger.pkl")
    strict = a[a.matched_products & a.partition.eq("held")].copy()
    matches = read_values(strict, reader)
    strict["phase4_screen"] = (-2 <= matches) & (matches <= 35)
    strict["O2"] = (strict.O - matches)**2
    strict["A2"] = (strict.A - matches)**2
    strict["gap2"] = (strict.O - strict.A)**2
    rows = []

    def row(domain, frame, w):
        o, a, dist = np.sqrt(np.average(frame[["O2", "A2", "gap2"]], axis=0, weights=w))
        total = radii.upperO + radii.upperA
        rows.append(dict(domain=domain, readings=len(frame), days=frame.day.nunique(),
            platforms=frame.platform.nunique(), RMS_oisst_vs_iquam=o, RMS_amsr2_vs_iquam=a,
            RMS_oisst_vs_amsr2=dist, frozen_radius_O=radii.upperO, frozen_radius_A=radii.upperA,
            radius_sum=total, excess=dist - total, two_ball_feasible=bool(dist <= total),
            ratio_needed_for_compatibility=dist / total))
    historical = strict[strict.phase4_screen]
    w_history = 1.0 / (historical.groupby(["day", "platform"]).day.transform("size")
                       * historical.groupby("day").platform.transform("nunique"))
    row("phase4_held_replay", historical, w_history)
    if len(historical) != old.records or not np.allclose(
            [rows[0][k] for k in ("RMS_oisst_vs_iquam", "RMS_amsr2_vs_iquam", "RMS_oisst_vs_amsr2")],
            [old.O, old.A, old.R], rtol=0, atol=1e-12):
        raise ValueError("Historical held compatibility did not reproduce")
    can = pd.read_pickle(private / "candidates.pkl")
    can = can[can.partition.eq("held")].copy()
    y = read_values(can, reader)
    can["O2"] = (can.O - y)**2
    can["A2"] = (can.A - y)**2
    can["gap2"] = (can.O - can.A)**2
    row("pooled_budget_support", can, score_weights(can, True))
    for tag, f in can.groupby("alias", sort=True):
        row(tag, f, score_weights(f, False))
    pd.DataFrame(rows).to_csv(out / "compatibility.csv", index=False)
    return dict(held_min_SST_degC=float(y.min()), held_max_SST_degC=float(y.max()),
                held_outside_box=int(np.sum((y < primary_box[0]) | (y > primary_box[1]))),
                phase4_holdout_records_replayed=len(historical))


def evaluate(private, out, root, cfg):
    receipt = get(private / "freeze.json")
    for filename, expected in receipt["file_sha256"].items():
        if sha(HERE / filename) != expected:
            raise ValueError(f"Protocol or implementation changed after freeze: {filename}")
    for filename, key in (("plan.json", "plan_sha256"), ("candidates.pkl", "candidates_sha256"),
                          ("audit.json", "audit_sha256")):
        if sha(private / filename) != receipt[key]:
            raise ValueError(f"Frozen input changed: {filename}")
    verified_paths(root)
    plans = get(private / "plan.json")
    all_held = pd.read_pickle(private / "candidates.pkl").query("partition == 'held'")
    reader = Temperatures(root, all_held.month.unique())
    states, digest = [], hashlib.sha256()
    eps = cfg["rules"]["decision_epsilon_degC2"]
    revealed_started = utc_now()
    for p in plans:
        f = all_held.loc[p["candidate_index"]]
        locations = list(zip(f.month, f.row))
        q = 2 * np.array(p["w"]) * (f.E - f["T"]).to_numpy()
        mid = (f.E + f["T"]).to_numpy() / 2
        for strategy in STRATEGIES:
            for replicate, order in enumerate(p[strategy]):
                def fetch(index):
                    return reader.read(*locations[index])
                path = exact_path(q, mid, p["lo"], p["hi"], np.array(order), fetch, eps)
                digest.update(np.stack(path).tobytes())
                states.append((p, strategy, replicate, path))
    state_hash = digest.hexdigest()
    reference_started = utc_now()
    # The independent reference/eligibility step starts after each policy path is fixed.
    y = pd.Series(read_values(all_held, reader), index=all_held.index)
    refs, boxes, rows, costs = {}, {}, [], []
    for p, strategy, replicate, (lower, upper, direction, violations) in states:
        design, deleted, case, mode = (p[k] for k in ("design", "deleted_block", "case", "mode"))
        key = (design, deleted, case)
        n = len(p["candidate_index"])
        target = y.loc[p["candidate_index"]].to_numpy()
        if key not in refs:
            f = all_held.loc[p["candidate_index"]]
            e_loss = (f.E.to_numpy() - target)**2
            t_loss = (f["T"].to_numpy() - target)**2
            weights = np.asarray(p["w"])
            block = date_blocks(f.date, cfg["reference"]["block_start_months"])
            refs[key] = dict(design=design, deleted_block=deleted, case=case,
                **block_reference(e_loss - t_loss, weights, block, cfg),
                rmse_eof_ar=float(np.sqrt(weights @ e_loss)),
                rmse_extra_trees=float(np.sqrt(weights @ t_loss)),
                D_oisst=float(weights @ ((f.E - f.O)**2 - (f["T"] - f.O)**2)),
                D_amsr2=float(weights @ ((f.E - f.A)**2 - (f["T"] - f.A)**2)))
        ref = refs[key]
        finite, resolved = ref["finite_sample_sign"], ref["resolved_sign"]
        d = ref["contrast"]
        if not np.isclose(lower[-1], d, atol=1e-10, rtol=0):
            raise AssertionError("Fully observed contrast differs from the reference")
        key_mode = (*key, mode)
        if key_mode not in boxes:
            above = target > np.array(p["hi"])
            below = target < np.array(p["lo"])
            boxes[key_mode] = dict(design=design, deleted_block=deleted, case=case, mode=mode,
                n=n, below=int(below.sum()), above=int(above.sum()),
                temperature_boxes_violated=int((below | above).sum()),
                full_observed_box_compatible=not (below | above).any())
        caps = cfg["comparison"][f"{design}_caps"]
        for cap in caps:
            b = n if cap == "full" else min(int(cap), n)
            decide = int(direction[b])
            declared = int(decide != 0)
            rows.append(dict(design=design, deleted_block=deleted, case=case, mode=mode,
                strategy=strategy, replicate=replicate, cap=str(cap), n=n, spend=b,
                lower=lower[b], upper=upper[b], width=upper[b] - lower[b],
                declares_tree=int(decide == 1), declares_eof_ar=int(decide == -1), declared=declared,
                resolved=int(resolved != 0), declared_resolved=int(declared and resolved != 0),
                unresolved_declaration=int(declared and resolved == 0),
                correct=int(declared and decide == resolved),
                wrong=int(declared and resolved != 0 and decide != resolved),
                opposite_finite_sign=int(declared and finite != 0 and decide != finite),
                misses_finite_contrast=int(d < lower[b] - eps or d > upper[b] + eps),
                violated_revealed_boxes=int(violations[b]),
                invalid_abstention=int(violations[b] > 0 and b < n)))
        if deleted == -1:
            call = np.flatnonzero(direction)
            good = np.flatnonzero((direction == resolved) & (resolved != 0))
            bad = np.flatnonzero((direction != 0) & (resolved != 0) & (direction != resolved))
            costs.append(dict(design=design, case=case, mode=mode, strategy=strategy,
                replicate=replicate, resolved=bool(resolved), n=n,
                first_declaration=int(call[0]) if len(call) else np.nan,
                first_reference_correct=int(good[0]) if len(good) else np.nan,
                first_reference_wrong=int(bad[0]) if len(bad) else np.nan,
                first_declaration_correct=int(direction[call[0]] == resolved) if len(call) and resolved else np.nan))
    refs = pd.DataFrame(refs.values())
    refs.to_csv(out / "reference.csv", index=False)
    pd.DataFrame(boxes.values()).to_csv(out / "box_checks.csv", index=False)
    pd.DataFrame(costs).to_csv(out / "cost_by_seed.csv", index=False)
    table = pd.DataFrame(rows)
    totals = summarize(table, out)
    details = compatibility(private, out, reader, cfg["rules"]["primary_box_celsius"])
    report = dict(stage="evaluation completed", started_selective_reveals_utc=revealed_started,
        started_complete_reference_utc=reference_started, finished_utc=utc_now(),
        protocol_receipt_sha256=sha(private / "freeze.json"), evaluation_paths_sha256=state_hash,
        **details, evaluated_paths=len(states), evaluated_case_budget_seed_rows=len(table),
        summary_rows=len(totals), verified_historical_archive_files=receipt["audit"]["hashes_verified"],
        python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, scipy=scipy.__version__)
    put(out / "run.json", report)
    return report


def rates(groups):
    # Expected numbers of declarations under the random strategy are seed averages.
    s = groups.sum(numeric_only=True)
    n = len(groups)
    return dict(cases=n, spend_total=int(s.spend), resolved_cases=int(s.resolved),
        uncertain_cases=n - int(s.resolved), width=s.width / n,
        declarations=s.declared, declared_fraction=s.declared / n,
        correct_declarations=s.correct, wrong_declarations=s.wrong,
        declared_resolved=s.declared_resolved, unresolved_declarations=s.unresolved_declaration,
        correct_resolved=s.correct / s.resolved if s.resolved else np.nan,
        wrong_resolved=s.wrong / s.resolved if s.resolved else np.nan,
        wrong_given_declared=s.wrong / s.declared_resolved if s.declared_resolved else np.nan,
        opposite_finite_sign=s.opposite_finite_sign,
        misses_finite_contrast=s.misses_finite_contrast, invalid_abstentions=s.invalid_abstention)


def summarize(table, out):
    keys = ["design", "deleted_block", "mode", "cap", "strategy"]
    case_rows = table.groupby(keys + ["case"], sort=False).mean(numeric_only=True).reset_index()
    main_case = case_rows[case_rows.deleted_block.eq(-1)].drop(columns="replicate")
    main_case.to_csv(out / "by_platform.csv", index=False)
    totals = pd.DataFrame([dict(zip(keys, k), **rates(g))
                           for k, g in case_rows.groupby(keys, sort=False)])
    totals.to_csv(out / "budget_curves.csv", index=False)
    paired_comparisons(case_rows, totals, out)
    return totals


def metric(frame, metric_name, indices):
    numerator, denominator = METRICS[metric_name]
    v = frame[numerator].to_numpy()[indices]
    if denominator:
        count = frame[denominator].to_numpy()[indices].sum(axis=-1)
        return np.divide(v.sum(axis=-1), count, out=np.full_like(count, np.nan, dtype=float), where=count > 0)
    return v.mean(axis=-1)


def paired_comparisons(by_case, totals, out):
    full = by_case[by_case.design.eq("platform") & by_case.deleted_block.eq(-1)]
    d = totals[totals.design.eq("platform") & totals.deleted_block.ge(0)].copy()
    d["declared"] = d.declared_fraction
    records = []
    for (mode, cap), cohort in full.groupby(["mode", "cap"], sort=False):
        c = cohort[cohort.strategy.eq("C")].sort_values("case")
        n = len(c)
        grid = np.array(list(product(range(n), repeat=n)), dtype=int)
        for other in ("A", "B"):
            f = cohort[cohort.strategy.eq(other)].sort_values("case")
            if not np.array_equal(c.case, f.case):
                raise AssertionError("Unpaired budget curves")
            bc = d[d["mode"].eq(mode) & d.cap.eq(cap) & d.strategy.eq("C")].set_index("deleted_block")
            bb = d[d["mode"].eq(mode) & d.cap.eq(cap) & d.strategy.eq(other)].set_index("deleted_block")
            for label in METRICS:
                estimate = float(metric(c, label, np.arange(n)) - metric(f, label, np.arange(n)))
                boot = metric(c, label, grid) - metric(f, label, grid)
                boot = boot[np.isfinite(boot)]
                loo = (bc[label] - bb[label]).dropna()
                records.append(dict(mode=mode, cap=cap, comparator=other, metric=label,
                    C_minus_other=estimate,
                    paired_platform_p025=np.quantile(boot, 0.025) if len(boot) else np.nan,
                    paired_platform_p975=np.quantile(boot, 0.975) if len(boot) else np.nan,
                    platform_resamples_defined=len(boot), platform_resamples_total=len(grid),
                    synchronous_block_drop_min=loo.min(), synchronous_block_drop_max=loo.max(),
                    date_deletions_defined=len(loo), date_deletions_total=len(bc)))
    pd.DataFrame(records).to_csv(out / "paired_differences.csv", index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "freeze", "evaluate"))
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--private", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    cfg = get(CONFIG)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.stage == "audit":
        stats = audit(args.data, args.private, args.out)
        put(args.private / "audit.json", stats)
    elif args.stage == "freeze":
        stats = freeze(args.private, args.out, args.data, cfg)
    else:
        stats = evaluate(args.private, args.out, args.data, cfg)
    print(json.dumps(stats, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

