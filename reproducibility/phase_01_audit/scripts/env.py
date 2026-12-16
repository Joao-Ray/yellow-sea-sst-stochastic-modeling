import sys, os, platform, importlib.metadata as md

print(sys.version, platform.system(), platform.machine(), platform.release())
for k in [
    "numpy",
    "pandas",
    "xarray",
    "netCDF4",
    "scipy",
    "scikit-learn",
    "h5py",
    "shapely",
    "matplotlib",
    "joblib",
    "statsmodels",
    "threadpoolctl",
    "dask",
    "requests",
    "pytest",
    "reportlab",
    "Pillow",
]:
    print(k + "==" + md.version(k))
for k in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]:
    print(k, os.getenv(k))
