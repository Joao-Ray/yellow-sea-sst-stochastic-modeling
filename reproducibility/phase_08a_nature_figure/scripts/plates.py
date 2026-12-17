"""Six argument-led Nature plates from original, archived and generated evidence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import cartopy.crs as ccrs
import cmocean
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt, font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
from PIL import Image
from shapely.geometry import shape

PHASE=Path(__file__).resolve().parents[1]
ROOT=PHASE.parents[1]
S=PHASE.parent/"phase_08_sequential_observation"
P7=PHASE.parent/"phase_07_robust_identifiability"
P6A=PHASE.parent/"phase_06a_figure_upgrade/source_data"
EQ=PHASE.parent/"equal_observation_budget/results"
sys.path.insert(0,str(ROOT/".agents/skills/nature-figure/scripts"))
from audit_panel_alignment import require_matplotlib_panel_alignment
from audit_figure_collisions import audit_pdf
from audit_pdf_text import audit_pdf as text_points

COLORS=["#0072a9","#b65215","#007e68","#745493","#20252b","#666e77","#a44b77"]
MARKERS=["o","s","^","D","v","P","X"]
NAMES=["Random","Uniform","Proxy gap","Loss leverage","Adaptive","Bias robust","Coupled"]
POLICIES=["random","uniform","proxy_disagreement","loss_leverage",
          "adaptive_directional","robust_directional","physical_directional"]
PC=ccrs.PlateCarree()
SHELF=ccrs.LambertConformal(central_longitude=122,central_latitude=37,standard_parallels=(33,41))
REGIONS=["Yellow–Bohai","Kuroshio Extension","Central Mediterranean"]
LAW_NAMES=["Nominal","Heavy tails","Excess offset","MNAR","Regime shift"]
LAWS=["nominal","heavy_tail","shared_bias_outside","mnar","shift"]


def style(font_dir):
    for f in font_dir.glob("*.ttf"):
        font_manager.fontManager.addfont(f)
    font_manager.findfont("Arial",fallback_to_default=False)
    plt.rcParams.update({"font.family":"Arial","font.size":6.4,"axes.labelsize":6.4,
       "axes.linewidth":.62,"xtick.labelsize":6,"ytick.labelsize":6,"legend.fontsize":5.65,
       "legend.frameon":False,"axes.spines.right":False,"axes.spines.top":False,
       "svg.fonttype":"none","pdf.fonttype":42,"svg.hashsalt":"phase8-sequential",
       "lines.linewidth":1.15,"lines.markersize":3.2,"savefig.facecolor":"white",
       "xtick.major.width":.5,"ytick.major.width":.5,"xtick.major.size":2.1,"ytick.major.size":2.1})


def data(name, folder=S/"results"):
    return pd.read_csv(folder/f"{name}.csv")


def array(name):
    return dict(np.load(P6A/f"{name}.npz",allow_pickle=False))


def land(name):
    stuff=json.loads((P6A/f"{name}.geojson").read_text())
    return [shape(f["geometry"]) for f in stuff["features"]]


def coordinates(fig,x,y,w,h,project=None):
    width,height=np.array(fig.get_size_inches())*25.4
    return fig.add_axes([x/width,y/height,w/width,h/height],projection=project)


def four(maps=()):
    fig=plt.figure(figsize=(183/25.4,128/25.4))
    xy=[(19,80),(108,80),(19,24),(108,24)]
    axs=[coordinates(fig,x,y,63,34,SHELF if k in maps else None)
         for k,(x,y) in enumerate(xy)]
    return fig,axs


def name(fig,axes,titles):
    fig.canvas.draw()
    for lbl, ax, title in zip("abcd",axes,titles):
        pos=ax.get_position()
        width=pos.width*fig.get_figwidth()*72
        height=pos.height*fig.get_figheight()*72
        y=1+9/height
        ax.text(0,y,lbl,transform=ax.transAxes,fontsize=8,fontweight="bold",va="center")
        ax.text(12/width,y,title,transform=ax.transAxes,fontsize=6.65,va="center")


def note(fig,msg,x=16,y=4):
    ht=fig.get_figheight()*25.4
    fig.text(x/183,y/ht,msg,fontsize=5.65,va="center")


def cbar(fig,im,x,y,w,label,ticks):
    ax=coordinates(fig,x,y,w,1.7)
    cb=fig.colorbar(im,cax=ax,orientation="horizontal",ticks=ticks)
    cb.ax.tick_params(size=1.6,pad=2.35)
    cb.set_label(label,labelpad=1)
    cb.outline.set_linewidth(.43)


def map_base(ax):
    ax.set_extent([117.2,126.7,33.2,40.9],crs=PC)
    ax.set_facecolor("#ecf0f2")
    ax.spines["geo"].set_linewidth(.55)
    ax.add_geometries(land("land_shelf_10m"),PC,facecolor="#ddd9cf",edgecolor="#66665f",
                      linewidth=.26,zorder=4).set_rasterized(True)
    g=ax.gridlines(xlocs=[118,121,124],ylocs=[34,37,40],linewidth=.28,color="#5c6e77",alpha=.34)
    ax.figure.canvas.draw()
    for artist in (*g.xline_artists,*g.yline_artists):
        artist.set_rasterized(True)
    ax.text(.5,-.115,"117.2°–126.7° E",transform=ax.transAxes,ha="center",va="top",fontsize=5.55)
    ax.text(-.07,.50,"33.2°–40.9° N",transform=ax.transAxes,ha="center",va="center",rotation=90,rotation_mode="anchor",fontsize=5.55)


def field(ax,x,y,v,cm,vmin,vmax):
    return ax.pcolormesh(x,y,np.ma.masked_invalid(v),transform=PC,cmap=cm,vmin=vmin,vmax=vmax,
                         shading="nearest",rasterized=True,zorder=1)


def percent(ax, axis="y", decimals=0):
    (ax.yaxis if axis=="y" else ax.xaxis).set_major_formatter(PercentFormatter(1,decimals=decimals))


def ocean_context():
    f,ax=four((0,1,2))
    for a in ax[:3]:
        map_base(a)
    z=array("shelf_context")
    d=field(ax[0],z["1_x"],z["1_y"],z["1_value"],cmocean.cm.deep,0,110)
    ax[0].plot([119.833,125.333],[35.5,35.5],color="#323133",lw=.85,transform=PC,zorder=5)
    argo=data("argo_profile_audit").query("within_shelf_bounds==True")
    ax[0].scatter(argo.longitude,argo.latitude,transform=PC,s=8,facecolors="white",
                  edgecolors="#482241",lw=.55,zorder=6)
    p=array("night_support")
    t=field(ax[1],p["0_x"],p["0_y"],p["0_value"],cmocean.cm.amp,0,.75)
    q=array("matched_sst")
    diff=q["1_value"]-q["0_value"]
    vmax=max(.5,np.ceil(np.nanmax(abs(diff))/.5)*.5)
    e=field(ax[2],q["0_x"],q["0_y"],diff,cmocean.cm.balance,-vmax,vmax)
    cbar(f,d,26,70,47,"ETOPO1 depth (m)",[0,50,100])
    cbar(f,t,115,70,47,"Accepted fraction of calendar dates",[0,.25,.50,.75])
    cbar(f,e,25,12,50,"AMSR2 − OISST (°C)",[-vmax,0,vmax])
    prof=data("glorys_teos10_section",P7/"source_data")
    exact=prof.loc[(prof.lon-123).abs()<.001]
    for i,(_,g) in enumerate(exact.groupby("month")):
        ax[3].plot(g.sigma0_kg_m3,g.depth_m,color=COLORS[i],ls=["-","--"][i],
                   label=["Feb 2024","Aug 2024"][i])
    ax[3].set(xlabel="Potential density anomaly (kg/m³)",ylabel="Model depth (m)",ylim=(85,0))
    ax[3].legend(loc="upper left",bbox_to_anchor=(0,-.29),ncol=2,borderaxespad=0)
    note(f,"Shelf line, 35.5° N. Open circles, public Argo contexts. 288 of 651 cells had no accepted nighttime retrieval.",y=4)
    name(f,ax,["Shelf depth and sampling context","Nighttime retrieval support",
               "SST products on common nights","GLORYS12 at 123° E"])
    return f,ax,[list("ab")]


def mathematical():
    f,ax=four()
    err=np.linspace(0,1.10,200)
    ax[0].plot(err,np.minimum(2,2*err),c=COLORS[0],label="Contrast sensor")
    ax[0].plot(err,2+err*0,c=COLORS[1],ls="--",label="Common sum")
    cf=json.loads((S/"results/exact_design.json").read_text())
    ax[0].scatter([0,.25,.5],[0,.5,1],c=COLORS[0],s=9)
    ax[0].set(xlabel="Measurement error radius",ylabel="Worst feasible score width",xlim=(0,1.13),ylim=(-.08,2.23))
    ax[0].legend(loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    vals=[cf["adaptive"][0],cf["best_fixed"][0],cf["adaptive_when_regime_always_missing"][0]]
    for i,v in enumerate(vals):
        ax[1].hlines(i,0,v,color=COLORS[i],lw=1.25)
        ax[1].scatter(v,i,color=COLORS[i],marker=MARKERS[i],s=20,zorder=4)
    ax[1].set(xlabel="Minimum worst-case cost (units)",yticks=range(3),
              yticklabels=["Adaptive","Fixed","Regime missing"],ylim=(2.6,-.6),xlim=(0,7.7),xticks=[0,2,4,6])
    p=data("anchor_holdouts",P7.parent/"phase_06_scientific_breakthrough/results")
    labels=["Joint","Year","Season","Latitude","Sensor type","Platform"]
    ax[2].axvline(0,c=COLORS[5],lw=.65,ls=":")
    for i, (category,mask) in enumerate(zip(labels,[p.fold.eq("original"),p.fold.str.startswith("year"),
         p.fold.str.startswith("season"),p.fold.str.startswith("band"),p.fold.str.startswith("platform_type"),
         p.fold.str.startswith("platform_fold")])):
        d=p.loc[mask,"excess"]
        ax[2].scatter(d,i+np.linspace(-.14,.14,len(d)) if len(d)>1 else [i],s=13,marker="D" if i==0 else "o",
                      c=COLORS[1 if i==0 else 0])
    ax[2].set(xlabel="Product RMS minus budget (°C)",yticks=range(6),yticklabels=labels,ylim=(5.5,-.5))
    sys.path.insert(0,str(P7/"scripts"))
    from moments import decision_threshold
    bias=np.linspace(0,.30,141)
    effect=np.linspace(0,1.4,161)
    edge=np.array([decision_threshold(.05,b,.16**2)+b for b in bias])
    decrease=np.fmax(effect[:,None]-edge,0)
    im=ax[3].pcolormesh(bias,effect,decrease**2/(decrease**2+.16**2),shading="nearest",
                        cmap=cmocean.cm.tempo,vmin=0,vmax=1,rasterized=True)
    ax[3].plot(bias,edge,c=COLORS[4],ls="--",lw=.85)
    ax[3].text(.145,.22,"No positive guarantee",ha="center",va="center",fontsize=5.65)
    ax[3].set(xlabel="Certified score bias (°C²)",ylabel="True absolute effect (°C²)")
    cbar(f,im,113,9,53,"Lower probability of a correct declaration",[0,.25,.5,.75,1])
    name(f,ax,["Modulus for two coupled cells","Exact design cost",
               "Observed calibration transfer","Conditional correct-declaration bound"])
    return f,ax,[list("ab"),list("cd")]


def case_intervals(a,frame,y,key):
    for i,r in enumerate(frame.itertuples()):
        if np.isfinite(r.lo) and np.isfinite(r.hi):
            a.plot([r.lo,r.hi],[y[i],y[i]],c=COLORS[5],lw=.85)
        ink=COLORS[int(key[i])]
        filled=ink if np.isfinite(r.lo) and np.isfinite(r.hi) else "none"
        a.scatter(r.estimate,y[i],facecolors=filled,edgecolors=ink,marker=MARKERS[int(key[i])],s=15,zorder=3)


def budget():
    f,ax=four((2,))
    z=data("budget_curves",EQ).query("design=='platform' and deleted_block==-1 and mode=='box'")
    for j,(key,n) in enumerate(zip("ABC",["Random","Product gap","Loss leverage"])):
        d=z.loc[z.strategy.eq(key)]
        ax[0].plot(d.spend_total,d.width,c=COLORS[j],marker=MARKERS[j],label=n)
    ax[0].axvline(49,ls=":",c=COLORS[5],lw=.6)
    ax[0].set(xlabel="In situ readings across four platforms",ylabel="Mean score width (°C²)",xlim=(-3,215))
    ax[0].legend(loc="upper left",bbox_to_anchor=(0,-.30),ncol=3,borderaxespad=0,columnspacing=.75,handlelength=1.3)
    r=data("reference",EQ)
    col=[next(name for name in opts if name in r.columns) for opts in
         [("point_contrast","contrast","actual_contrast","full_contrast","full_score","actual_D","reference_score","D"),
          ("jackknife_lo","ref_lo","diagnostic_lo","reference_lo","lower","ci_lo","block_lo"),
          ("jackknife_hi","ref_hi","diagnostic_hi","reference_hi","upper","ci_hi","block_hi")]]
    y=r.query("design=='platform' and deleted_block==-1").sort_values("case")
    sub=y[col].copy()
    sub.columns=["estimate","lo","hi"]
    ax[1].axvline(0,ls=":",c=COLORS[5],lw=.7)
    case_intervals(ax[1],sub,np.arange(len(y)),[0]*len(y))
    ax[1].set(xlabel="Fully revealed score (°C²)",yticks=np.arange(len(y)),yticklabels=[f"{i} [{j}]" for i,j in zip(y.case,y.occupied_blocks)],ylim=(3.5,-.5),
              xlim=(-1.85,1.16))
    note(f,"Brackets count occupied two-month blocks.",x=108,y=67)
    map_base(ax[2])
    q=data("proxy_case",S/"source_data")
    u=data("proxy_acquisitions")
    selected=u.query("method=='physical_directional' and cost<=49").cell.to_numpy()
    ax[2].scatter(q.longitude,q.latitude,s=4,c="#acb4be",transform=PC,zorder=2,lw=0)
    ax[2].scatter(q.longitude.iloc[selected],q.latitude.iloc[selected],s=11,c=COLORS[2],transform=PC,zorder=5,lw=0)
    note(f,"Gray, 651 wet cells. Green, the 49 reveals.",x=18,y=12)
    g=data("proxy_budget_paths")
    for i,k in enumerate(POLICIES):
        d=g[g.method.eq(k)].groupby("observations").width.agg(["mean","min","max"])
        if k=="random":
            ax[3].fill_between(d.index,d["min"],d["max"],color="#d7e6ec",lw=0)
        ax[3].plot(d.index,d["mean"],c=COLORS[i],marker=MARKERS[i],ls=["-","--",":","-.",":","--","-"][i])
    cutoff=data("cutoff_proxy_sensitivity")
    new_color="#406678"
    ax[3].plot(cutoff.observations,cutoff.width,c=new_color,marker="<",ls=":")
    ax[3].axvline(49,ls=":",c=COLORS[5],lw=.65)
    ax[3].set(xlabel="OISST grid values revealed",ylabel="Feasible score width (°C²)")
    handles=[Line2D([],[],c=c,marker=m,ls="none") for c,m in zip(COLORS,MARKERS)]
    handles.append(Line2D([],[],c=new_color,marker="<",ls="none"))
    keys=["Random","Uniform","Gap (hindsight)","Loss leverage","Adaptive","Bias robust","Coupled","Prior-date gap"]
    ax[3].legend(handles,keys,loc="upper left",bbox_to_anchor=(0,-.31),ncol=3,borderaxespad=0,
                 columnspacing=.75,handlelength=.8)
    name(f,ax,["Archived equal-count replay","Four unresolved reference directions",
               "Separate OISST masking sites","Same-day OISST masking replay"])
    return f,ax,[list("ab")]


def physics():
    f,ax=four()
    x=data("physical_feasibility").query("radius=='max_plus_point25'")
    g=x.query("season=='all'")
    for i,(k,part) in enumerate(g.groupby("region",sort=False)):
        xx=np.arange(2)+i*2.8
        for a,num,den in [(ax[0],"violating_days","days"),(ax[1],"violating_edge_days","edge_days")]:
            for offset,value in enumerate(part[num]/part[den]):
                a.scatter(xx[offset],value,c=COLORS[offset],marker=MARKERS[offset],s=14)
        a=ax[2]
        for j,s in enumerate(("DJF","JJA")):
            z=x.query("region==@k and season==@s")
            a.scatter(np.arange(2)+i*2.8+(j-.5)*.24,1000*z.paired_mae_difference,
                      c=COLORS[j],marker=MARKERS[j],s=16)
    for a, ylabel in zip(ax[:3],["Days with any violating edge","Violated edge-days","MAE difference (m°C/day)"]):
        a.set(xticks=[.5,3.3,6.1],xticklabels=["Yellow–Bohai","Kuroshio Ext.","Central Med."],
              xlim=(-.6,7.2),ylabel=ylabel)
    percent(ax[0])
    percent(ax[1], decimals=2)
    ax[2].axhline(0,c=COLORS[5],ls=":",lw=.7)
    handles=[Line2D([],[],ls="none",c=COLORS[j],marker=MARKERS[j]) for j in (0,1)]
    ax[0].legend(handles,["2024","2025"],loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    handles=[Line2D([],[],ls="none",c=COLORS[j],marker=MARKERS[j]) for j in (0,1)]
    ax[2].legend(handles,["DJF","JJA"],loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    within=data("argo_profile_audit").query("within_shelf_bounds==True")
    r=within.loc[within.deep_minus_shallow_sigma0.notna()]
    for key, g1 in r.groupby("season"):
        i=0 if key=="JJA" else 1
        ax[3].scatter(g1.shallow_minus_deep_C,g1.deep_minus_shallow_sigma0,
                      c=COLORS[i],marker=MARKERS[i],label=f"{key} (n = {len(g1)})",s=14)
    ax[3].set(xlabel="Shallower minus deeper temperature (°C)",
              ylabel="Deeper minus shallower sigma-0 (kg/m³)")
    ax[3].legend(loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    note(f,"Gradient cap is edge-specific development maximum plus 0.25 °C. Companion Argo profiles are convenience samples.",y=6)
    name(f,ax,["Do all spatial constraints hold?","How many edges break per day?",
               "Diffusion step minus persistence","Public adjusted Argo profiles"])
    return f,ax,[list("ab"),list("cd")]


def operating():
    f,ax=four()
    x=data("stochastic_operating").query("effect_stratum=='all'")
    picks=[("adaptive_directional",4),("physical_directional",6),("loss_leverage",3)]
    for lim,g in enumerate(["nominal","shared_bias_outside"]):
        for kind,i in picks:
            d=x.query("law==@g and policy==@kind").sort_values("budget")
            ax[lim].plot(d.ever_wrong,d.correct,c=COLORS[i],marker=MARKERS[i],lw=.85)
            end=d.iloc[-1]
            if lim or kind=="adaptive_directional":
                xerr=np.maximum(0,[[end.ever_wrong-end.wrong_lo],[end.wrong_hi-end.ever_wrong]])
                yerr=np.maximum(0,[[end.correct-end.correct_lo],[end.correct_hi-end.correct]])
                ax[lim].errorbar(end.ever_wrong,end.correct,xerr=xerr,yerr=yerr,fmt="none",color=COLORS[i],lw=.68)
        ax[lim].set(xlabel="Ever wrong by given cost",ylabel="Correct declaration rate",xlim=(-.015,.28),ylim=(0,.74))
        ax[lim].axvline(.05,c=COLORS[5],ls=":",lw=.68)
        percent(ax[lim],"x"); percent(ax[lim])
    h=[Line2D([],[],c=COLORS[i],marker=MARKERS[i]) for _,i in picks]
    ax[0].legend(h,[NAMES[i] for _,i in picks],loc="upper left",bbox_to_anchor=(0,-.28),ncol=3,
                 borderaxespad=0,columnspacing=.67,handlelength=1.2)
    p=x.query("policy=='physical_directional' and budget==36").set_index("law").loc[LAWS]
    yy=np.arange(len(p))
    a=ax[2]
    left=np.zeros(len(p))
    for series,color in [("correct",COLORS[2]),("ever_wrong",COLORS[1]),("abstain","#c1c8ce")]:
        a.barh(yy,p[series],left=left,color=color,height=.58,label=series.replace("_"," "))
        left+=p[series]
    a.set(xlabel="Fraction of campaigns",yticks=yy,yticklabels=LAW_NAMES,ylim=(4.5,-.5),xlim=(0,1))
    percent(a,"x")
    a.legend(loc="upper left",bbox_to_anchor=(0,-.28),ncol=3,borderaxespad=0,columnspacing=.65,handlelength=1.15)
    p=data("power_horizon",P7/"results").query("variance_scale==1")
    for i,(v,r) in enumerate(p.groupby("effect")):
        if v==.6:
            continue
        ax[3].plot(r.days,r.power,c=COLORS[i],label=f"{v:.2f} °C²")
    ax[3].axvline(1095,c=COLORS[5],ls=":",lw=.7)
    ax[3].set(xlabel="Calendar days",ylabel="Normal-model planning power",ylim=(0,1))
    percent(ax[3]); ax[3].legend(loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    note(f,"1,000 known-truth campaigns per law, costs 4–36. Bars at final cost are Wilson 95% Monte Carlo intervals.",y=5)
    name(f,ax,["Nominal risk–power paths","Shared bias outside modeled set",
               "Coupled rule at cost 36","Archive-based planning model"])
    return f,ax,[list("ab"),list("cd")]


def regions():
    f,ax=four()
    ax[0].remove()
    ax[0]=coordinates(f,17,80,66,34,ccrs.EqualEarth(central_longitude=85))
    ax[0].set_global()
    ax[0].spines["geo"].set_linewidth(.55)
    ax[0].add_geometries(land("land_world_110m"),PC,facecolor="#dbd8d1",edgecolor="#878582",
                         linewidth=.19).set_rasterized(True)
    z=json.loads((P7/"configs/PROTOCOL.json").read_text())["regions"]["boxes_lon_lat"]
    for i,(key,n) in enumerate(zip(["yellow_bohai","kuroshio_extension","central_mediterranean"],REGIONS)):
        box=z[key]
        x0,x1,y0,y1=box
        ax[0].add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,linewidth=.85,
                         edgecolor=COLORS[i],transform=PC,zorder=3))
        ax[0].scatter((x0+x1)/2,(y0+y1)/2,c=COLORS[i],marker=MARKERS[i],s=11,transform=PC,zorder=4)
    handles=[Line2D([],[],c=COLORS[i],marker=MARKERS[i],ls="none") for i in range(3)]
    ax[0].legend(handles,["Yellow–Bohai","Kuroshio Ext.","Central Med."],loc="upper center",
                 bbox_to_anchor=(.5,-.10),ncol=3,borderaxespad=0,columnspacing=.6,handlelength=1.)
    r=data("regional_scores",P7/"results").query("mode=='direct'")
    a=ax[1]
    a.axvspan(-.1,.1,color="#e2e8ed",zorder=0)
    a.axvline(0,ls=":",c=COLORS[5],lw=.7)
    case_intervals(a,r,np.arange(len(r)),[0,0,1,1])
    a.set(xlabel="Ridge − ExtraTrees MSE (°C²)",yticks=range(4),
          yticklabels=["Kuroshio 2024","Kuroshio 2025","Med. 2024","Med. 2025"],ylim=(3.65,-.6),xlim=(-5.7,3.45))
    a=ax[2]
    a.set(xlim=(0,3.25),ylim=(3.5,-.5),xticks=[0,1,2,3],
          yticks=[0,1,2,3],yticklabels=["iQuam archive","Argo context","Cruise workbook","2027 cohort"])
    a.spines[["bottom","left"]].set_visible(False)
    a.tick_params(axis="both",length=0,labelbottom=False)
    for i,t in enumerate(["0 of 4 stable references","0 confirmed product exclusions",
                           "0 verified rows (HTTP 403)","0 formal forecasts"]):
        a.scatter(.12,i,s=15,facecolor="none",edgecolor=COLORS[1],lw=.8)
        a.text(.28,i,t,va="center",fontsize=6)
    cold=data("extreme_paired_replay",P7/"results").query("group=='cold' and method=='block_max'")
    if not len(cold):
        cold=data("extreme_paired_replay",P7/"results").query("group=='cold' and method.str.contains('max')",engine="python")
    assert len(cold)==2
    a=ax[3]
    a.axvline(0,ls=":",c=COLORS[5],lw=.7)
    a.axhline(0,ls=":",c=COLORS[5],lw=.7)
    for j,row in enumerate(cold.itertuples()):
        a.errorbar(100*row.coverage_change,row.daily_score_change,
          xerr=[[100*(row.coverage_change-row.coverage_lo)],[100*(row.coverage_hi-row.coverage_change)]],
          yerr=[[row.daily_score_change-row.daily_score_lo],[row.daily_score_hi-row.daily_score_change]],
          fmt=MARKERS[j],c=COLORS[j],label=str(row.year),lw=.7)
    a.set(xlabel="Cold coverage change (percentage points)",ylabel="Interval score change (°C)")
    a.legend(loc="upper left",bbox_to_anchor=(0,-.28),ncol=2,borderaxespad=0)
    name(f,ax,["Source shelf and evaluation boxes","Primary geographic transfer",
               "Eligibility gates checked","Cold-event trade-off"])
    return f,ax,[list("cd")]


PLOTS=[ocean_context,mathematical,budget,physics,operating,regions]


def output(fig,axs,rows,path,qa,label):
    require_matplotlib_panel_alignment(fig,axes=axs,panel_ids=list("abcd")[:len(axs)],
        row_groups=rows,require_panel_labels=True,strict=True,tolerance_pt=1.5,
        json_out=qa/f"{label}.alignment.json")
    for suffix in (".pdf",".svg",".png"):
        ext=suffix[1:]
        target=path/f"{label}{suffix}"
        fig.savefig(target,dpi=600,metadata={"Creator":"Phase 8A reproducible Python renderer"} if ext!="svg" else None)
        if ext=="svg":
            target.write_text("\n".join(line.rstrip() for line in target.read_text().splitlines())+"\n")
        if ext=="png":
            with Image.open(target) as source:
                rgb=source.convert("RGB")
            rgb.save(target,dpi=(600,600))
    report=audit_pdf(path/f"{label}.pdf")
    (qa/f"{label}.collision.json").write_text(json.dumps(report,indent=2)+"\n")
    t=text_points((path/f"{label}.pdf").read_bytes())
    (qa/f"{label}.text.json").write_text(json.dumps(t,indent=2)+"\n")
    assert t["auditable"] and t["below_minimum_count"]==0,t
    print(label,report["verdict"],report["summary"],flush=True)
    plt.close(fig)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--font-dir",type=Path,required=True)
    cli.add_argument("--figure",type=int,action="append")
    cli.add_argument("--output",type=Path,default=PHASE/"figures")
    cli.add_argument("--qa",type=Path,default=PHASE/"qa")
    args=cli.parse_args()
    style(args.font_dir)
    args.output.mkdir(parents=True,exist_ok=True)
    args.qa.mkdir(parents=True,exist_ok=True)
    for k in args.figure or range(1,7):
        output(*PLOTS[k-1](),args.output,args.qa,f"Figure_{k}")
