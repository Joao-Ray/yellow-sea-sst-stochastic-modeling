from base import *
from prospective import prepare, predict, protocol

cut = pd.Timestamp("2024-03-01") - pd.Timedelta(days=46)
v = np.load(C / "cube.npz")["v"]
d = pd.date_range("2010-01-01", cut)
p = P / "past.npz"
np.savez(p, d=d.values, v=v[: len(d)], lat=lat, lon=lon)
state, sha = prepare(p, cut, protocol())
y = predict(state, cut)
for i, name in enumerate(["Tree", "EOF"]):
    expected = forecasts(46)[name][dates.get_loc("2024-03-01")]
    print(name, len(expected), np.max(abs(y[i] - expected)))
    np.testing.assert_array_equal(y[i], expected)
