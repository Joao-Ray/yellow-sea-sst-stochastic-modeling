from access import run, W
from probes import psl
import json

u = {
    f"hist{y}.nc": psl(y) for y in range(1991, 2010) if not (W / f"hist{y}.nc").exists()
}
u.update(
    {
        k: v
        for k, v in json.load(open("../phase_03_empirical/configs/zarr.json")).items()
        if k.startswith("ost_time") and not (W / k).exists()
    }
)
u.update(
    {
        "publisher_full": "https://api.elsevier.com/content/article/doi/10.1016/j.jeconom.2025.106068?view=FULL&httpAccept=text/xml",
        "publisher_pdf": "https://api.elsevier.com/content/article/pii/S0304407625001228?httpAccept=application/pdf",
        "IR": "https://www.sciencedirect.com/science/article/pii/S0304407625001228",
        "ndbc_archive": "https://www.ndbc.noaa.gov/view_text_file.php?filename=22101h2024.txt.gz&dir=data/historical/stdmet/",
    }
)
run(u, "retry")
