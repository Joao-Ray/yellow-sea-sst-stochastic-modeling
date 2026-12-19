"""Forward floating diagnostic for the directed backward failure certificate."""
from math import sqrt, exp, pi
from pathlib import Path
import numpy as np
from scipy.special import ndtr
from scipy.signal import fftconvolve

edges = np.arange(-1200, 555)/200
N = len(edges)-1

def crossing(sign, k):
    mean = 48/35*(.2*sign-.6)
    start = ndtr((edges-mean)/sqrt(192/175))
    live = np.diff(start)
    hits = 1-start[-1]
    drift = .5*(sign*(.1+.1*k/4)-.6)
    p = ndtr((np.arange(1-N,N+1)/200-drift)/sqrt(.4975))
    for _ in range(27):
        hits += live@(1-p[N:][::-1])
        live = fftconvolve(live, np.diff(p), mode='full')[N-1:2*N-1]
    return hits+live[-240:].sum()

total = 0.
lines = (Path(__file__).resolve().parents[1]/'results/failure.txt').read_text().splitlines()
assert len(lines)==21
for expected, line in zip(range(-19,20,2),lines):
    k,a,b = map(int,line.split())
    assert expected==k
    x,y = crossing(1,k),crossing(-1,k)
    assert x>a/3e9 and y>b/3e9
    total += .5*(x+y-x*y)*exp(-k*k/32)/sqrt(2*pi)
corrected = total*(1-(1+27/199)/96)
print('Floating forward diagnostic only', corrected)
assert .052358 < corrected < .05236
