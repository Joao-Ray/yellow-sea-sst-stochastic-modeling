"""Bridge fallback. Run with Python 3.10+ for rational endpoint checks."""
import csv
from fractions import Fraction as F
from math import exp, factorial, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def decide(observe, rng):
    """observe('O') or observe('C') returns one fresh scalar. rng is private."""
    scores = [0., 0.]
    for k in range(1, 50):
        x = observe("O") - observe("C")
        for i, sign in enumerate((1, -1)):
            prev = scores[i]
            scores[i] += .4 * (sign*x - .6)
            if scores[i] >= 3 or rng.random() < exp(-6.25*(3-prev)*(3-scores[i])):
                return sign, 2*k
    return 0, 98


def atan_inv(q, end):
    return sum(F((-1)**i, (2*i+1)*q**(2*i+1)) for i in range(end+1))


pi_lo = 16*atan_inv(5, 21) - 4*atan_inv(239, 6)
pi_hi = 16*atan_inv(5, 22) - 4*atan_inv(239, 5)
scale = 10**24


def root_floor(x):
    return F(isqrt(x.numerator*scale**2 // x.denominator), scale)


def cdf(num, var):
    """Enclose Phi(num/sqrt(var)) by integrating the exponential series."""
    h = num*num/(2*var)
    term = F(1)
    s = term
    for i in range(1, 101):
        term *= -h/i
        s += term/(2*i+1)
    low = s - abs(term)*h/(101*203)
    assert low > 0
    u = root_floor(h/pi_hi)*low
    v = (root_floor(h/pi_lo)+F(1, scale))*s
    half = F(1, 2)
    return (half+u, half+v) if num >= 0 else (half-v, half-u)


def exponential(x):
    if x < 0:
        a,b = exponential(-x)
        return 1/b, 1/a
    assert x <= 12
    s = sum(x**i/factorial(i) for i in range(101))
    return s, s + x**101 / factorial(101) / (1-x/102)


def hit(m, t):
    v = F(8, 25)
    a,b = cdf(m*t-3, v*t)
    c,d = cdf(-m*t-3, v*t)
    e,f = exponential(6*m/v)
    return a+c*e, b+d*f


def certify():
    m = F(4, 25)
    wrong = hit(-m, 49)[1] + hit(-2*m, 49)[1]
    correct = hit(m, 49)[0] - exponential(F(-12))[1]
    cost = 2*(49-sum(hit(m, k)[0] for k in range(1,49)))
    assert wrong < F("0.049845")
    assert correct > F("0.951364")
    assert cost < F("36.731")
    # Non-random examples check both directions and the abstention horizon.
    class Never:
        @staticmethod
        def random():
            return .99
    for s in (-1, 1):
        assert decide(lambda a: 9*s if a=="O" else 0, Never()) == (s, 2)
    assert decide(lambda a: 0, Never()) == (0, 98)
    with (ROOT/"results"/"control.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["quantity","direction","certified_endpoint","display_only"])
        for row,x in [(("wrong","upper","0.049845"), wrong),
                      (("power","lower","0.951364"), correct),
                      (("cost","upper","36.731"), cost)]:
            out.writerow([*row, f"{float(x):.12f}"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    certify()
