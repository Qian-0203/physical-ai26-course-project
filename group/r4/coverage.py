"""Reproduce the 538-demo vs 150-layout local analysis. Run with Python 3.11+, numpy, pandas, scipy, matplotlib."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from matplotlib import use
use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

out = Path.cwd()
root = Path(__file__).resolve().parents[2]
figs = root / "group/report"
data = figs / "report_figures/data"
D = pd.read_csv(data/"demo_starts.csv").rename(columns=lambda c: c.removesuffix("_m"))
K = pd.read_csv(figs/"figs/dataset_episodes.csv")
xy = ["blue_x","blue_y","pink_x","pink_y"]
assert len(D)==len(K)==538 and D.episode_index.tolist()==K.episode.tolist()==list(range(538))
assert ("r"+D["round"].astype(str)).equals(K.source)
np.testing.assert_allclose(D[xy],K[xy],atol=1e-6,rtol=0)
np.testing.assert_allclose(D[["intensity","kelvin"]],K[["intensity","temp_k"]],atol=0.001,rtol=0)
D["frames"] = K.frames
records = []
for seed in [42,43,44]:
    def read_log(path):
        h,*rows = map(json.loads,path.read_text(encoding="utf8").splitlines())
        assert h["seed"]==seed and h["num_envs"]==4 and h["task"]=="Public-CupStacking-Eval-v0"
        assert h["eval_sha256"]=="5e9afa822474f600885af7c8a79fa6d0b5988bf34450e8aca6e582d06f6b83cf"
        assert [r["episode"] for r in rows]==list(range(50))
        assert all(r["status"] in ("succeeded","failed") for r in rows)
        return rows

    act = read_log(out/f"results/A-{seed}.jsonl")
    dp = read_log(data/f"rollouts/dp_r12ft__seed{seed}.jsonl")
    for a,b in zip(act,dp):
        def factors(row):
            f=row["factors"]
            pos=f["object_position"]
            return [*pos["blue_cup"][:2],*pos["pink_cup"][:2],*f["lighting"]["rect_light"]]
        np.testing.assert_allclose(factors(a), factors(b),atol=1e-5,rtol=0)
        assert a["instruction"]==b["instruction"]
        records.append([seed,a["episode"],a["status"],b["status"],*factors(a),a["instruction"]])
E=pd.DataFrame(records,columns=["seed","episode","act","dp_ft",*xy,"intensity","kelvin","instruction"])
for t in [D,E]:
    t["near"]=t.blue_y<6.50
    t["near_left"]=t.near & (t.blue_x<8.85)
    t["gap_cm"]=100*np.hypot(t.pink_x-t.blue_x,t.pink_y-t.blue_y)
    t["dy_cm"]=100*(t.pink_y-t.blue_y)
np.testing.assert_allclose(D.gap_cm,K.cup_dist*100,atol=1e-4,rtol=0)
limit=D.loc[D.near,"gap_cm"].max()
E["beyond_near"]=E.near & (E.gap_cm>limit)
E["failed"]=E.act=="failed"
assert len(E)==150 and E.failed.sum()==12
blue,pink=[100*cdist(E[cols],D[cols]) for cols in (xy[:2],xy[2:])]
joint=np.maximum(blue,pink)  # both xy offsets must fit the radius for the same demo
for name,m in [("blue",blue),("pink",pink),("joint",joint)]:
    E[name+"_nearest_cm"]=m.min(axis=1)
    E[name+"_nearest_demo"]=m.argmin(axis=1)
    for radius in [1,2,2.5,3,3.5,4]:
        E[f"{name}_within_{radius}cm"]=(m<=radius).sum(axis=1)
E.to_csv(out/"layouts.csv",index=False,float_format="%.6f",encoding="utf-8-sig")
E[E.failed].to_csv(out/"failures.csv",index=False,float_format="%.6f",encoding="utf-8-sig")
counts=[]
for sample in [D,E]:
    for area,mask in [("all",sample.index>=0),("near",sample.near),("near_left",sample.near_left),
                      ("near_other",sample.near & ~sample.near_left),("non_near",~sample.near)]:
        for group, idx in [("all",sample.index>=0),("within",sample.gap_cm<=limit),("long",sample.gap_cm>limit)]:
            r=sample[mask & idx]
            if sample is D:
                counts.append(["r123b",area,group,len(r),r.frames.sum(),None,None])
            else:
                counts.append(["evaluation",area,group,len(r),None,(r.act=="succeeded").sum(),(r.dp_ft=="succeeded").sum()])
pd.DataFrame(counts,columns=["source","region","gap_vs_near_demo_max","n","training_frames","act_success","dp_ft_success"]).to_csv(out/"counts.csv",index=False)
print("Near demo max in cm",limit,"share of frames",D[D.near_left].frames.sum()/D.frames.sum())
print(pd.crosstab(D.near_left,D["round"]))
print(E.groupby(["near","near_left","beyond_near"]).failed.agg(["size","sum"]))
print(E[E.near].groupby(["seed","beyond_near"]).failed.agg(["size","sum"]))
print(E[E.near_left].groupby("failed")[["blue_within_2cm","joint_nearest_cm","gap_cm"]].median())
print(E.groupby(E.joint_nearest_cm>3).failed.agg(["size","sum"]))
print(E[E.beyond_near].groupby("seed").dp_ft.value_counts())
print("Training gaps 30+ cm in near:",sum(D.near & (D.gap_cm>=30)))
print("Outside near: long dy bounds",E.loc[~E.near & (E.gap_cm>limit),"dy_cm"].agg(["min","max"]))
print("Near: long dy bounds",E.loc[E.beyond_near,"dy_cm"].agg(["min","max"]))
print(E[E.failed][["seed","episode","gap_cm","blue_within_2cm","joint_nearest_cm","dp_ft"]].round(2))
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42})
ink="#163348"
fig,axes=plt.subplots(1,2,figsize=(11.4,5.4),sharey=True)
fig.subplots_adjust(left=.08,right=.98,top=.76,bottom=.22,wspace=.08)
for ax in axes:
    ax.set_xlim(6.37,6.59)
    ax.set_ylim(9,40)
    ax.set_xticks([6.38,6.42,6.46,6.50,6.54,6.58])
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax.set_yticks(range(10,41,5))
    ax.tick_params(length=0,pad=6,colors=ink)
    ax.axvspan(6.37,6.50,ymin=(limit-9)/31,color="#fee8d3",linewidth=0)
    ax.hlines(limit,6.37,6.50,color="#bc5c21",ls="--")
    ax.axvline(6.50,ls=":",color="#526779")
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#e2e8ed",lw=.75)
    ax.spines[:].set_visible(False)
    ax.set_xlabel("Blue cup initial y (m)",labelpad=9,color=ink)
axes[0].set_ylabel("Initial distance between cups (cm)",labelpad=10,color=ink)
axes[0].scatter(D.blue_y,D.gap_cm,s=14,color="#375f86",alpha=.57,lw=0)
axes[0].text(6.435,36.4,"No near demonstrations\nabove 32.27 cm",ha="center",va="center",color="#883a14",weight="bold")
axes[0].set_title("Training   /   538 demonstrations",loc="left",color=ink,pad=10,weight="bold",size=12)
axes[1].set_title("Evaluation   /   138 successes, 12 failures",loc="left",color=ink,pad=10,weight="bold",size=12)
for fail,marker,col in [(False,"o","#008578"),(True,"x","#b42318")]:
    r=E[E.failed==fail]
    axes[1].scatter(r.blue_y,r.gap_cm,marker=marker,s=54 if fail else 23,color=col,alpha=1 if fail else .72,lw=2 if fail else 0)
fig.text(.04,.924,"ACT failures cluster at large cup separations in the near region",size=17,weight="bold",color=ink)
fig.text(.04,.853,"ACT 200k    /    TE 0.01    /    Seeds 42, 43, 44    /    Blue cup y < 6.50 m defines the near region",color="#466277",size=11)
fig.text(.04,.042,"Shaded area exceeds the near-region training maximum.    Green dots show successes and red crosses show failures.",color="#466277",size=10)
for ext in ("png","pdf"):
    fig.savefig(out/f"coverage.{ext}",dpi=180)
