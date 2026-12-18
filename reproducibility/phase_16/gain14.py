from pathlib import Path
from hashlib import sha256
import numpy as np,pandas as pd
from scipy.stats import norm,binom
from scipy.optimize import minimize_scalar,brentq
from scipy.io import netcdf_file
from urllib.request import urlopen
def src(pattern):return next(Path('..').glob(pattern))
def check(p,h):assert sha256(p.read_bytes()).hexdigest()==h
def gain(u,c,Z,d):
    if (1-u)*Z<=d:return 0.
    if (1-u)*Z<=2*d:return u*(Z-d/(1-u))
    l=c*u
    return .5*(u*Z+l*((1-u)*Z-2*d)/(1-l))
