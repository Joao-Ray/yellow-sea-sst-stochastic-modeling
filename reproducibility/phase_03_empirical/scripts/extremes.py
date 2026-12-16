"""Training-only thresholds and calibration. Episode filters use verification data for labeling only."""

from base import *
from scipy.stats import skew, kurtosis, norm

q = np.load(C / "cube.npz")
d = pd.DatetimeIndex(q["d"])
tr = d.year < 2020
v = q["v"].astype(float)


def doy(index):
    return pd.to_datetime("2000-" + index.strftime("%m-%d")).dayofyear.to_numpy() - 1


days = doy(d)


def runs(x):
    a = np.flatnonzero(np.diff(np.r_[False, x, False].astype(int)))
    return a[::2], a[1::2]


def events(x):
    flag = np.zeros_like(x)
    for i, u in enumerate(x.T):
        a, b = runs(u)
        for s, e in zip(a, b):
            if e - s >= 5:
                flag[s:e, i] = True
    return flag


def extreme_labels():
    limits = np.stack(
        [
            np.quantile(
                v[tr & (abs((days - i + 183) % 366 - 183) <= 5)], [0.1, 0.9], axis=0
            )
            for i in range(366)
        ]
    )
    sm = np.mean([np.roll(limits, j, axis=0) for j in range(-15, 16)], axis=0)
    warm = events(v > sm[days, 1])[-len(O) :]
    cold = events(v < sm[days, 0])[-len(O) :]
    return warm, cold


def quantile(x):
    k = min(len(x), int(np.ceil(0.95 * (len(x) + 1))))
    return np.partition(x, k - 1, axis=0)[k - 1]


def main():
    warm, cold = extreme_labels()
    labels = {"warm": warm, "cold": cold, "other": ~(warm | cold)}
    history = d[d.year == 2022]
    results = []
    intervals = []
    stats = []
    curves = []
    space = []
    print("warm/cold", warm[dev].sum(), cold[dev].sum())
    for h in leads:
        f = forecasts(h, True)
        for model, y in f.items():
            cal = abs(y[:365] - v[d.year == 2022])
            assert history[-1] < dates[0]
            # Rolling calibration at each origin only includes labels older than 16 days.
            errors = y[-len(O) :] - O
            total = np.vstack([cal, abs(errors)])
            fixed = quantile(cal)
            season_r = np.stack(
                [quantile(cal[(history.month % 12 // 3) == j]) for j in range(4)]
            )
            block = quantile(cal[:364].reshape(26, 14, -1).max(1))
            rolling = np.empty_like(errors)
            for t in range(len(O)):
                end = 365 + t - h - 16 + 1
                assert end <= 365 + t - h
                rolling[t] = quantile(total[end - 120 : end])
            start = (dates >= pd.Timestamp("2023-02-16")) & dev
            for method, r in [
                ("fixed", fixed),
                ("season", season_r[dates.month % 12 // 3]),
                ("block14max", block),
                ("rolling120", rolling),
            ]:
                radius = np.broadcast_to(r, O.shape)
                for group, m in dict(
                    all=True,
                    JJA=(seas == "JJA")[:, None],
                    DJF=(seas == "DJF")[:, None],
                    **labels
                ).items():
                    use = m & np.broadcast_to(start[:, None], O.shape)
                    err = errors[use]
                    rr = radius[use]
                    intervals.append(
                        dict(
                            h=h,
                            model=model,
                            calibration=method,
                            group=group,
                            n=len(rr),
                            coverage=(abs(err) <= rr).mean(),
                            upper_miss=(err < -rr).mean(),
                            lower_miss=(err > rr).mean(),
                            width=2 * rr.mean(),
                            score=(2 * rr + 40 * np.maximum(abs(err) - rr, 0)).mean(),
                        )
                    )
            for source, obs in [
                ("O_full", O),
                ("A", S),
                ("O_match", np.where(mask, O, np.nan)),
            ]:
                err = y[-len(O) :] - obs
                good = np.isfinite(obs) & dev[:, None]
                x = err[good]
                threshold = np.quantile(abs(x), 0.95)
                exceed = (abs(err) > threshold) & good
                duration = []
                for c in exceed.T:
                    a, b = runs(c)
                    duration.extend(b - a)
                stats.append(
                    dict(
                        h=h,
                        model=model,
                        source=source,
                        n=len(x),
                        bias=x.mean(),
                        skew=skew(x),
                        excess=kurtosis(x),
                        q95=threshold,
                        q99=np.quantile(abs(x), 0.99),
                        maxrun=max(duration),
                        meanrun=np.mean(duration),
                        JJAvar=np.nanvar(err[dev & (seas == "JJA")]),
                        DJFvar=np.nanvar(err[dev & (seas == "DJF")]),
                    )
                )
                bins = np.linspace(-10, 10, 201)
                probs = np.linspace(0.001, 0.999, 200)
                curves.append(
                    pd.DataFrame(
                        dict(
                            h=h,
                            model=model,
                            source=source,
                            center=(bins[:-1] + bins[1:]) / 2,
                            density=np.histogram(x, bins=bins)[0] / len(x) * 10,
                            normal=norm.ppf(probs),
                            residual=(np.quantile(x, probs) - x.mean()) / x.std(),
                        )
                    )
                )
                n = good.sum(0)
                space.append(
                    pd.DataFrame(
                        dict(
                            h=h,
                            model=model,
                            source=source,
                            lat=lat,
                            lon=lon,
                            n=n,
                            exceedances=exceed.sum(0),
                            warm=warm[dev].sum(0),
                            cold=cold[dev].sum(0),
                        )
                    )
                )
                for label, m in labels.items():
                    wt = w * (good & m)
                    den = wt.sum(1)
                    wt /= np.where(den, den, 1)[:, None]
                    xx = daily(err**2, wt)
                    results.append(
                        dict(
                            h=h,
                            model=model,
                            source=source,
                            event=label,
                            days=(den > 0).sum(),
                            cells=(good & m).sum(),
                            rmse=np.sqrt(np.nanmean(xx)),
                            bias=np.nanmean(daily(err, wt)),
                            D_vs_EOF=np.nanmean(
                                daily((f["EOF"][-len(O) :] - obs) ** 2 - err**2, wt)
                            ),
                            rms_product_gap=(
                                np.sqrt(np.nanmean(daily((O - S) ** 2, wt)))
                                if source != "O_full"
                                else np.nan
                            ),
                        )
                    )
    for rows, name in [
        (results, "events"),
        (intervals, "calibration"),
        (stats, "residuals"),
        (pd.concat(curves), "density"),
        (pd.concat(space), "tail_map"),
    ]:
        save(rows, name)


if __name__ == "__main__":
    main()
