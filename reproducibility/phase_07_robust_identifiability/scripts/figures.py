"""Render the five new evidence plates with the Phase 6A production settings."""
import argparse
import importlib.util
import os
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm
from matplotlib.ticker import PercentFormatter

from moments import decision_threshold

PHASE=Path(__file__).resolve().parents[1]
BASE=PHASE.parent/"phase_06_scientific_breakthrough"
context=PHASE.parent/"phase_06a_figure_upgrade/scripts/plot_figures.py"
spec=importlib.util.spec_from_file_location("phase6a_figure_style", context)
style=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=style
spec.loader.exec_module(style)
plt=style.plt
BLUE,ORANGE,TEAL,GRAY,INK=style.BLUE,style.ORANGE,style.TEAL,style.GRAY,style.INK
COLORS=[BLUE,ORANGE,TEAL,style.PURPLE,INK,GRAY]


def table(name,folder="results"):
    return pd.read_csv(PHASE/folder/f"{name}.csv")


def atlas():
    f=style.plate(94)
    a=style.axis(f,17,20,68,60)
    b=style.axis(f,109,20,64,60)
    style.caption_at(f,6,86,"a","Observed calibration transport")
    style.caption_at(f,98,86,"b","Moment-class power guarantee")
    z=pd.read_csv(BASE/"results/anchor_holdouts.csv")
    types=[("Joint",z.fold.eq("original")),("Year",z.fold.str.startswith("year")),
           ("Season",z.fold.str.startswith("season")),("Latitude",z.fold.str.startswith("band")),
           ("Sensor type",z.fold.str.startswith("platform_type")),("Platform",z.fold.str.startswith("platform_fold"))]
    style.zero(a)
    for j,(name,mask) in enumerate(types):
        x=z.loc[mask,"excess"]
        y=np.linspace(-.16,.16,len(x))+j if len(x)>1 else [j]
        a.scatter(x,y,s=16 if j==0 else 11,marker="D" if j==0 else "o",color=ORANGE if j==0 else BLUE)
    a.set(yticks=range(6),yticklabels=[p[0] for p in types],ylim=(5.6,-.6),
          xlabel="Product RMS minus calibrated budget (°C)",xlim=(-2.35,.95))
    a.text(.63,.19,"+0.665",ha="right",va="top",color=ORANGE,size=6)
    cap=np.linspace(0,.30,151)
    eff=np.linspace(0,1.4,201)
    t=np.array([decision_threshold(.05,o,.16**2) for o in cap])
    margin=eff[:,None]-t[None,:]-cap[None,:]
    pos=np.maximum(margin,0)
    power=pos**2/(pos**2+.16**2)
    im=b.pcolormesh(cap,eff,power,cmap=style.cmocean.cm.tempo,vmin=0,vmax=1,
                     shading="nearest",rasterized=True)
    b.plot(cap,t+cap,c=INK,lw=.85,ls="--")
    b.text(.15,.22,"No positive guarantee",ha="center",size=6)
    cb=style.bar(f,im,114,9,54,"Sharp lower probability of a correct declaration",[0,.25,.5,.75,1])
    cb.ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    b.set(xlabel="Certified bias cap (°C²)",ylabel="True absolute effect (°C²)",
          xlim=(0,.30),ylim=(0,1.4))
    style.note(f,19,10,"Holdouts overlap. Points are diagnostics.")
    return f


def physical():
    f=style.plate(131)
    q=table("glorys_teos10_section","source_data")
    for left,label,(month,d) in zip([16,107],"ab",q.groupby("month")):
        a=style.axis(f,left,85,68,34)
        style.caption_at(f,left-10,125,label,("February" if month.endswith("02") else "August")+" 2024 · GLORYS12")
        t=d.pivot(index="depth_m",columns="lon",values="sigma0_kg_m3")
        im=a.pcolormesh(t.columns,t.index,t,cmap=style.cmocean.cm.dense,vmin=15,vmax=27,
                        shading="nearest",rasterized=True)
        a.axvline(123,ls=":",c="white",lw=.7)
        a.set(ylim=(95,0),facecolor=style.LAND,ylabel="Model depth (m)",xlabel="Longitude (°E)")
    style.bar(f,im,58,74,70,"Potential density anomaly sigma-0 (kg/m³)",[15,18,21,24,27])
    d=table("physical_monthly_diagnostics","source_data")
    d["year"]=pd.DatetimeIndex(d.month).year
    for left,letter,ttl,x,y,stat in [
        (19,"c","Raw monthly values","residual_proxy","mean_shift",.481),
        (111,"d","Month anomalies · leave-year-out climatology","residual_proxy_anomaly","mean_shift_anomaly",-.197),
    ]:
        a=style.axis(f,left,15,66,45)
        style.caption_at(f,left-13,65,letter,ttl)
        style.zero(a)
        style.zero(a,"horizontal")
        for year,marker,c in zip(d.year.unique(),["o","s","^"],COLORS):
            s=d.query("year==@year")
            a.scatter(s[x],s[y],s=14,marker=marker,c=c,label=str(year))
        a.set(xlabel="Unattributed tendency (°C/day)",ylabel="Product-switch contrast (°C²)")
        a.text(.96,.06,f"ρ = {stat:+.3f}  ·  n = 34",transform=a.transAxes,ha="right",va="bottom",size=6.2)
    style.key(f,[style.dotstyle(c,m) for c,m in zip(COLORS,["o","s","^"])],
              ["2023","2024","2025"],y=5,columns=3)
    return f


def risk_power():
    f=style.plate(96)
    a=style.axis(f,17,25,58,55)
    b=style.axis(f,89,25,42,55)
    c=style.axis(f,147,25,30,55)
    p=table("decision_pareto")
    a.set(xlabel="Worst-case false-direction risk",ylabel="Correct declaration",xlim=(0,.72),ylim=(0,1))
    b.set(xlabel="Abstention",ylabel="Correct declaration",xlim=(0,1),ylim=(0,1))
    for left,label,ttl in [(6,"a","Risk and correct declarations"),(81,"b","Abstention cost"),(138,"c","Calendar-length power")]:
        style.caption_at(f,left,88,label,ttl)
    for i,(name,g) in enumerate(p.groupby("law")):
        ls=["-","--","-."][i]
        a.plot(g.worst_law_false_risk,g.empirical_correct,color=COLORS[i],ls=ls,label=name)
        b.plot(g.empirical_abstain,g.empirical_correct,color=COLORS[i],ls=ls)
    g=p.query("law=='gaussian'")
    a.plot(g.worst_law_false_risk,g.guaranteed_correct,c=INK,ls=":",label="Guaranteed")
    a.axvline(.05,c=GRAY,ls=":",lw=.8)
    c.axvline(1095,c=GRAY,ls=":",lw=.8)
    hz=table("power_horizon").query("effect==.10 and variance_scale in [1, .25, .0625]")
    for i,(scale,d) in enumerate(hz.groupby("variance_scale",sort=False)):
        c.plot(d.days,d.power,color=COLORS[i],ls=["-","--","-."][i],label=f"{scale:g} V")
    c.set(xlabel="Calendar days",ylabel="Power at 0.10 °C²",ylim=(0,1),xticks=[1000,2000,3000,4000])
    for ax in [a,b,c]:
        ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    a.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    b.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    a.legend(loc="upper right",handlelength=2)
    c.legend(loc="lower right",handlelength=2)
    style.note(f,18,10,"12,000 draws per law (a,b); variance-scaling scenarios (c)")
    return f


def network_tradeoff():
    f=style.plate(96)
    a,b,c=[style.axis(f,x,21,43,59) for x in [15,77,134]]
    for x,l,t in [(6,"a","Coverage under shift"),(67,"b","Useful decisions under shift"),
                  (125,"c","Nominal information gain")]:
        style.caption_at(f,x,87,l,t)
    data=table("network_operating")
    names=["random","uniform","field","directional","robust","state"]
    for i,name in enumerate(names):
        d=data.query("law=='correlated_shift' and method==@name").sort_values("cost")
        marker=["o","v","s","^","D","P"][i]
        arg=dict(color=COLORS[i],marker=marker,ms=4 if name=="uniform" else 3,ls=["-",":","--","-.", "-", ":"][i],
                 markerfacecolor="white" if name=="uniform" else COLORS[i],
                 zorder=4 if name=="uniform" else 3)
        a.plot(d.cost,d.coverage,**arg)
        b.plot(d.cost,d.correct,**arg)
        c.plot(d.cost,d.nominal_log_variance_gain,**arg)
    a.axhline(.95,ls=":",c=GRAY,lw=.7)
    for ax in [a,b,c]:
        ax.set(xlabel="Campaign cost (units)",xticks=[2,4,6,8,10])
    a.set(ylabel="Empirical interval coverage",ylim=(.65,1.02))
    b.set(ylabel="Correct declaration",ylim=(0,1))
    c.set(ylabel="Half log variance ratio")
    a.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    b.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    style.key(f,[style.dotstyle(col,m,ls) for col,m,ls in
                 zip(COLORS,["o","v","s","^","D","P"],["-",":","--","-.", "-", ":"])],
              ["Random","Uniform","Field","Directional","Moment robust","State"],y=8,columns=6)
    return f


def geography():
    f=style.plate(100)
    d=table("regional_scores")
    names=["kuroshio_extension","central_mediterranean"]
    a=style.axis(f,27,18,67,68)
    b=style.axis(f,118,18,56,68)
    style.caption_at(f,6,93,"a","Kuroshio Extension · 2,963 cells")
    style.caption_at(f,106,93,"b","Central Mediterranean · 1,547 cells")
    for ax,region in zip([a,b],names):
        z=d.query("region==@region")
        style.zero(ax)
        labels=[]
        for i,mode in enumerate(["direct","scaled","local_scaled"]):
            for j,year in enumerate([2024,2025]):
                q=z.query("mode==@mode and year==@year").iloc[0]
                key=i*2+j
                labels.append(f"{['Direct','Scaled','Local fit'][i]} {year}")
                style.interval(ax,q.estimate,key,q.lo,q.hi,[BLUE,ORANGE][j],["o","D"][j])
        ax.set(yticks=range(6),yticklabels=labels,ylim=(5.65,-.6),xlim=(-5.45,3.35),
               xlabel="Ridge minus ExtraTrees MSE (°C²)")
        ax.axvspan(-.1,.1,color="#e1e6eb",zorder=-1)
    style.note(f,34,7,"Pointwise 95% calendar-block intervals. The four primary direct tests used Holm adjustment.")
    return f


FIGURES={"Figure_A":atlas,"Figure_B":physical,"Figure_C":risk_power,"Figure_D":network_tradeoff,"Figure_E":geography}


def run(font_dir):
    style.setup(font_dir)
    os.environ.setdefault("SOURCE_DATE_EPOCH","1797465600")
    for name,draw in FIGURES.items():
        f=draw()
        for ext in ["pdf","svg","png"]:
            p=PHASE/"figures"/f"{name}.{ext}"
            f.savefig(p,dpi=500)
            if ext=="svg":
                p.write_text("\n".join(l.rstrip() for l in p.read_text().splitlines())+"\n")
        plt.close(f)
        print(name)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--font-dir",type=Path)
    run(cli.parse_args().font_dir)
