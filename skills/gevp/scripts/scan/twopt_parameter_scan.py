#!/usr/bin/env python3
"""Two-stage, non-overwriting TWOPT parameter scanner.

Run from anywhere:
  twopt_parameter_scan.py /path/to/basis [--stage pilot|stage1|stage2|all]

Every variant is isolated.  If its out/ directory already exists, the TWOPT
run is skipped unconditionally and existing results are only analyzed.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any


T0S = list(range(8, 16))
T0_REFS = list(range(8, 13))


@dataclass
class Variant:
    name: str
    category: str
    overrides: dict[str, Any]
    stage: str


def variant(name, category, stage="stage1", **overrides):
    return Variant(name, category, overrides, stage)


BASE = {
    "fixed": False, "fixed_dt": 1, "gevp_type": "eigen",
    "ratio_cut": 1e-15, "nsigma_cut": None,
    "t0_ref": 10, "order_v2": True,
    "tmin": 2, "tmax": 30, "ntmin": 10,
    "nexp": 2, "explicit_paic": True,
    "chisq_cut": 5.0, "max_avg": 30, "prob_ratio": 0.001,
}


def pilot_variants():
    return [
        variant("baseline", "baseline", "pilot"),
        variant("ratio_1e-3", "gevp", "pilot", ratio_cut=1e-3),
    ]


def stage1_variants():
    v = [variant("baseline_ref10", "baseline")]
    v += [variant(f"t0ref_{r}", "reference", t0_ref=r) for r in T0_REFS if r != 10]
    v += [variant(f"fixed_dt{d}", "gevp", fixed=True, fixed_dt=d) for d in (1, 2, 3)]
    v += [variant("type_chol", "gevp", gevp_type="chol"),
          variant("type_auto", "gevp", gevp_type="auto")]
    v += [variant("ratio_" + str(x).replace(".", "p"), "gevp", ratio_cut=x)
          for x in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2)]
    v += [variant(f"nsigma_{n}", "gevp", nsigma_cut=n) for n in (3, 5)]
    v += [variant("ordering_v1_ref10", "reference", order_v2=False)]
    v += [variant(f"tmin_{x}", "window", tmin=x) for x in (5, 8, 10)]
    v += [variant(f"tmax_{x}", "window", tmax=x) for x in (20, 25)]
    v += [variant(f"Ntmin_{x}", "window", ntmin=x) for x in (6, 15)]
    v += [variant("default_PAIC_with_prior", "model", explicit_paic=False),
          variant("chisq_cut_2", "model", chisq_cut=2.0)]
    v += [variant(f"max_avg_{x}", "model", max_avg=x) for x in (10, 50)]
    v += [variant("prob_ratio_0", "model", prob_ratio=0.0),
          variant("prob_ratio_0p01", "model", prob_ratio=0.01)]
    return v


def merged(overrides):
    x = dict(BASE); x.update(overrides); return x


def child(parent, tag):
    node = parent.find(tag)
    if node is None: node = ET.SubElement(parent, tag)
    return node


def set_text(parent, tag, value):
    child(parent, tag).text = str(value).lower() if isinstance(value, bool) else str(value)


def absolutize_inputs(root, basis):
    corrs = root.find("corrs")
    if corrs is None: raise RuntimeError("missing <corrs>")
    for xpath in ("opsListFname", "dbFnames/elem", "opsXMLFiles/elem"):
        for n in corrs.findall(xpath):
            if n.text:
                p = Path(n.text.strip())
                if not p.is_absolute(): p = (basis / p).resolve()
                n.text = str(p)


def write_config(template, basis, output, overrides):
    tree = ET.parse(template); root = tree.getroot()
    absolutize_inputs(root, basis)
    cfg = merged(overrides)
    set_text(root, "output_dir", "out")
    prep = child(root, "prep"); rescale = child(prep, "rescale"); set_text(rescale, "t_ref", 6)
    fit = child(root, "fit_t0"); gevp = child(fit, "gevp")
    set_text(gevp, "type", cfg["gevp_type"])
    cuts = child(gevp, "eigen_cuts"); set_text(cuts, "ratio_cut", cfg["ratio_cut"])
    ns = cuts.find("nsigma_cut")
    if cfg["nsigma_cut"] is None:
        if ns is not None: cuts.remove(ns)
    else: set_text(cuts, "nsigma_cut", cfg["nsigma_cut"])
    set_text(gevp, "fixed_coeff", cfg["fixed"])
    set_text(gevp, "fixed_coeff_dt", cfg["fixed_dt"])

    for section_name in ("prin_corr_fitting", "z_fitting"):
        sec = child(fit, section_name)
        set_text(sec, "tmin", cfg["tmin"]); set_text(sec, "tmax", cfg["tmax"])
        set_text(sec, "Ntmin", cfg["ntmin"]); set_text(sec, "noise_cut", 0.12)
        set_text(sec, "correlated", True)
        if section_name == "prin_corr_fitting":
            set_text(sec, "ensem_model_avg", True); set_text(sec, "model_avg", False)
        else:
            # TWOPT explicitly rejects ensemble model averaging for Z fits.
            set_text(sec, "ensem_model_avg", False); set_text(sec, "model_avg", True)
        set_text(sec, "chisq_cut", cfg["chisq_cut"])
        set_text(sec, "max_num_avg_fits", cfg["max_avg"])
        set_text(sec, "prob_ratio", cfg["prob_ratio"])
        fq = sec.find("FitQuality")
        if cfg["explicit_paic"]:
            if fq is None: fq = ET.SubElement(sec, "FitQuality")
            set_text(fq, "name", "PAIC")
        elif fq is not None: sec.remove(fq)
        mc = child(sec, "MinuitControl")
        set_text(mc, "type", "MnMinimize"); set_text(mc, "strategy", 1); set_text(mc, "tol", 0.001)
    pc = child(fit, "prin_corr_fitting"); set_text(pc, "nexp_max", cfg["nexp"])

    tr = child(root, "t0_range")
    old_list = tr.find("t0s")
    if old_list is not None: tr.remove(old_list)
    set_text(tr, "t0_min", 8); set_text(tr, "t0_max", 15)
    set_text(tr, "t0_ref", cfg["t0_ref"]); set_text(tr, "t0_order_v2", cfg["order_v2"])
    ET.indent(tree, space="  ")
    tree.write(output, encoding="unicode")


def directory_size(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file()) if path.exists() else 0


def run_variant(basis, scan_root, twopt, v):
    d = scan_root / v.stage / v.name; d.mkdir(parents=True, exist_ok=True)
    xml = d / "twopt.ini.xml"; meta = d / "variant.json"; out = d / "out"
    if out.exists():
        saved = d / "run_status.json"
        if saved.exists():
            prior = json.loads(saved.read_text()); elapsed = prior.get("wall_seconds", 0.)
            code = prior.get("returncode")
        else:
            end = out / "fit_logs" / "matching.log"
            elapsed = max(0., end.stat().st_mtime - xml.stat().st_mtime) if end.exists() and xml.exists() else 0.
            code = 0 if end.exists() else None
        return {"stage": v.stage, "variant": v.name, "category": v.category,
                "status": "skipped_existing_out", "returncode": code, "wall_seconds": elapsed,
                "bytes": directory_size(out), "path": str(d)}
    # No out/ exists: regenerate config so failed pre-output attempts can be fixed and rerun.
    write_config(basis / "twopt.ini.xml", basis, xml, v.overrides)
    meta.write_text(json.dumps({**asdict(v), "effective": merged(v.overrides)}, indent=2) + "\n")
    status = "running"; start = time.monotonic()
    with (d / "log").open("w") as log:
        print(f"# started {time.ctime()} {twopt} twopt.ini.xml", file=log, flush=True)
        cp = subprocess.run([str(twopt), "twopt.ini.xml"], cwd=d, stdout=log,
                            stderr=subprocess.STDOUT, check=False)
        print(f"# finished {time.ctime()} exit_code={cp.returncode}", file=log)
    elapsed = time.monotonic() - start; code = cp.returncode
    status = "completed" if code == 0 else "failed"
    (d / "run_status.json").write_text(json.dumps({"status": status, "returncode": code,
                                                    "wall_seconds": elapsed}, indent=2) + "\n")
    return {"stage": v.stage, "variant": v.name, "category": v.category,
            "status": status, "returncode": code, "wall_seconds": elapsed,
            "bytes": directory_size(out), "path": str(d)}


def data_blocks(path):
    blocks, cur, blanks = [], [], 0
    for line in path.read_text(errors="replace").splitlines():
        if not line.strip():
            blanks += 1
            if blanks >= 2 and cur: blocks.append(cur); cur = []
        else:
            blanks = 0
            if not line.lstrip().startswith("#"):
                parts = line.split()
                try: cur.append(tuple(float(x) for x in parts[:3]))
                except ValueError: pass
    if cur: blocks.append(cur)
    return blocks


FIT_RE = re.compile(r"^\s*(\d+)\s*\*?\s*\|\s+unord(\d+)\s+\|\s+([\d.eE+-]+)\s+\+/-\s+([\d.eE+-]+)\s+\|\s+([^|]+)\|\s+([\d.eE+-]+)\s*/\s*\((\d+)\s*-\s*(\d+)\)")


def parse_fits(out):
    rows = []
    f = out / "fit_logs" / "m_ord0"
    if not f.exists(): return rows
    for line in f.read_text(errors="replace").splitlines():
        m = FIT_RE.match(line)
        if not m: continue
        t0, unord, mass, err, name, chi, ndat, npar = m.groups()
        ndof = int(ndat)-int(npar)
        rows.append({"t0": int(t0), "unord": int(unord), "mass": float(mass),
                     "mass_err": float(err), "fit_name": name.strip(), "chisq": float(chi),
                     "ndof": ndof, "chisq_dof": float(chi)/ndof if ndof > 0 else math.inf})
    return rows


def longest_plateau(active):
    good = []
    for t, y, e in active:
        good.append(abs(y-1.) <= max(2.*abs(e), .01) and y > 0)
    best = cur = 0; start = best_start = None
    for i, ok in enumerate(good):
        if ok:
            if cur == 0: start = int(active[i][0])
            cur += 1
            if cur > best: best, best_start = cur, start
        else: cur = 0
    return best, best_start


def summary_metrics(path):
    try: blocks = data_blocks(path)
    except OSError: return None
    if len(blocks) < 2 or len(blocks[1]) < 3: return None
    a = blocks[1]; plen, pstart = longest_plateau(a)
    curvature, spikes = [], []
    for i in range(1, len(a)-1):
        t0,y0,e0=a[i-1]; t,y,e=a[i]; t2,y2,e2=a[i+1]
        if int(t)-int(t0)==1 and int(t2)-int(t)==1:
            den=math.sqrt(e0*e0+4*e*e+e2*e2) or 1e-30
            curvature.append(abs(y0-2*y+y2)/den)
            med=statistics.median([abs(e0),abs(e2)]) or 1e-30
            spikes.append(abs(e)/med)
    xs=[x[0] for x in a]; ys=[x[1] for x in a]
    slope=0.
    if len(xs)>1:
        xm=statistics.mean(xs); ym=statistics.mean(ys)
        den=sum((x-xm)**2 for x in xs)
        slope=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/den if den else 0.
    return {"active_points":len(a), "plateau_length":plen, "plateau_start":pstart,
            "abs_slope":abs(slope), "cusp_curvature":max(curvature,default=0.),
            "error_spike":max(spikes,default=1.), "negative_points":sum(y<=0 for _,y,_ in a)}


def analyze_variant(vdir, variant_name, category, stage):
    out=vdir/"out"; fits=parse_fits(out); by_t={x["t0"]:x for x in fits}
    details=[]
    for t0 in T0S:
        fit=by_t.get(t0); sm=None
        if fit:
            candidates=[out/f"t0_{t0}/prin_corrs/ord0/SUMMARY_GNU_DATA",
                        out/f"t0_{t0}/prin_corrs/unord{fit['unord']}/SUMMARY_GNU_DATA"]
            sf=next((p for p in candidates if p.exists()),None)
            if sf: sm=summary_metrics(sf)
        details.append({"variant":variant_name,"category":category,"stage":stage,"t0":t0,
                        **(fit or {}),**(sm or {})})
    valid=[x for x in details if "mass" in x and math.isfinite(x["mass"]) and x["mass"]<1 and x["mass_err"]>0]
    masses=[x["mass"] for x in valid]; errs=[x["mass_err"] for x in valid]
    med=statistics.median(masses) if masses else math.nan
    mad=statistics.median(abs(x-med) for x in masses) if masses else math.inf
    agg={"variant":variant_name,"category":category,"stage":stage,"successes":len(valid),
         "failures":len(T0S)-len(valid),"mass_median":med,"mass_mad":mad,
         "median_rel_error":statistics.median(e/abs(m) for e,m in zip(errs,masses)) if masses else math.inf,
         "mapping_changes":sum(valid[i]["unord"]!=valid[i-1]["unord"] for i in range(1,len(valid))),
         "plateau_median":statistics.median([x.get("plateau_length",0) for x in valid]) if valid else 0,
         "cusp_max":max([x.get("cusp_curvature",math.inf) for x in valid],default=math.inf),
         "error_spike_max":max([x.get("error_spike",math.inf) for x in valid],default=math.inf),
         "slope_median":statistics.median([x.get("abs_slope",math.inf) for x in valid]) if valid else math.inf,
         "chisq_dof_median":statistics.median([x["chisq_dof"] for x in valid]) if valid else math.inf}
    agg["rank_key"]=(agg["failures"],agg["cusp_max"],-agg["plateau_median"],agg["mapping_changes"],
                     agg["median_rel_error"],agg["mass_mad"],agg["chisq_dof_median"])
    return agg,details


def write_csv(path, rows):
    rows=list(rows)
    if not rows: path.write_text(""); return
    keys=[]
    for r in rows:
        for k in r:
            if k not in keys and k!="rank_key": keys.append(k)
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore");w.writeheader();w.writerows(rows)


def analyze(scan_root, stages):
    aggs=[];details=[]
    for stage in stages:
        base=scan_root/stage
        if not base.exists(): continue
        for d in sorted(x for x in base.iterdir() if x.is_dir() and (x/"variant.json").exists()):
            meta=json.loads((d/"variant.json").read_text())
            a,dd=analyze_variant(d,meta["name"],meta["category"],stage);aggs.append(a);details+=dd
    aggs.sort(key=lambda x:x["rank_key"])
    for i,a in enumerate(aggs,1):a["rank"]=i
    return aggs,details


def category_top(aggs, category, n=2):
    x=[a for a in aggs if a["category"] in category and a["stage"]=="stage1"]
    return x[:n]


def load_overrides(scan_root, name):
    for d in (scan_root/"stage1").iterdir():
        if d.name==name:return json.loads((d/"variant.json").read_text())["overrides"]
    return {}


def stage2_variants(scan_root, aggs):
    refs=category_top(aggs,{"reference","baseline"}); gevps=category_top(aggs,{"gevp","baseline"})
    wins=category_top(aggs,{"window","baseline"}); models=category_top(aggs,{"model","baseline"})
    if not all((refs,gevps,wins,models)): return []
    out=[];bestref=load_overrides(scan_root,refs[0]["variant"])
    for g in gevps:
        for w in wins:
            for m in models:
                ov={};ov.update(bestref);ov.update(load_overrides(scan_root,g["variant"]));ov.update(load_overrides(scan_root,w["variant"]));ov.update(load_overrides(scan_root,m["variant"]))
                out.append(variant(f"combo_{len(out)+1:02d}","stage2","stage2",**ov))
    if len(refs)>1:
        ov={};ov.update(load_overrides(scan_root,refs[1]["variant"]));ov.update(load_overrides(scan_root,gevps[0]["variant"]));ov.update(load_overrides(scan_root,wins[0]["variant"]));ov.update(load_overrides(scan_root,models[0]["variant"]))
        out.append(variant("second_ref_best_combo","stage2","stage2",**ov))
    return out[:9]


def make_plots(scan_root, aggs, details):
    try:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    except Exception as e:
        (scan_root/"plots").mkdir(exist_ok=True);(scan_root/"plots/ERROR.txt").write_text(str(e));return
    p=scan_root/"plots";p.mkdir(exist_ok=True)
    top=aggs[:5]; fig,ax=plt.subplots(figsize=(8,5))
    for a in top:
        rr=[x for x in details if x["variant"]==a["variant"] and "mass" in x]
        ax.errorbar([x["t0"] for x in rr],[x["mass"] for x in rr],yerr=[x["mass_err"] for x in rr],marker="o",capsize=2,label=a["variant"])
    ax.set(xlabel="$t_0$",ylabel="level-0 mass",title="Top parameter variants: mass stability")
    ax.grid(axis="y",color="#ddd");ax.legend(fontsize=7,frameon=False);fig.tight_layout();fig.savefig(p/"top_mass_t0.pdf");fig.savefig(p/"top_mass_t0.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5));names=[a["variant"] for a in top][::-1]
    ax.barh(names,[a["cusp_max"] for a in top][::-1],color="#2166AC")
    ax.set(xlabel="maximum standardized second difference",title="Cusp metric (lower is better)");fig.tight_layout();fig.savefig(p/"top_cusp.pdf");fig.savefig(p/"top_cusp.png",dpi=160);plt.close(fig)


def make_report(scan_root, aggs, manifest):
    lines=["# TWOPT parameter scan report","",f"Variants analyzed: {len(aggs)}","",
           "Ranking priority: successful fits, low cusp, long plateau, stable ordering, small errors, cross-t0 mass consistency.","",
           "|Rank|Variant|Stage|Success|Cusp|Plateau|Mapping changes|Mass median|MAD|Median rel. error|","|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for a in aggs[:20]:
        lines.append(f"|{a['rank']}|{a['variant']}|{a['stage']}|{a['successes']}/8|{a['cusp_max']:.3g}|{a['plateau_median']:.2f}|{a['mapping_changes']}|{a['mass_median']:.7g}|{a['mass_mad']:.3g}|{a['median_rel_error']:.3g}|")
    lines += ["","See CSV files for all variants and per-t0 metrics."]
    (scan_root/"report.md").write_text("\n".join(lines)+"\n")


def timing_report(scan_root, manifest):
    p=[x for x in manifest if x["stage"]=="pilot"]
    measured=[x for x in p if x["wall_seconds"]>0]
    avg=statistics.mean(x["wall_seconds"] for x in measured) if measured else math.nan
    n=len(stage1_variants())
    text=f"# Timing estimate\n\nPilot variants: {len(p)}\n\n"
    for x in p:text+=f"- {x['variant']}: {x['status']}, {x['wall_seconds']:.2f} s, {x['bytes']/2**20:.1f} MiB\n"
    text+=f"\nMeasured mean: {avg:.2f} s/variant\n\nStage 1 variants: {n}\n\nEstimated Stage 1 wall time (serial): {avg*n:.1f} s\n"
    (scan_root/"timing_estimate.md").write_text(text)


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("basis",type=Path);ap.add_argument("--stage",choices=("pilot","stage1","stage2","all"),default="pilot")
    ap.add_argument("--twopt",type=Path,default=Path(os.environ["TWOPT"])/"twopt" if os.environ.get("TWOPT") else None)
    a=ap.parse_args();basis=a.basis.resolve()
    if not (basis/"twopt.ini.xml").exists():ap.error(f"missing {basis/'twopt.ini.xml'}")
    if not a.twopt:ap.error("set TWOPT or pass --twopt /path/to/twopt")
    a.twopt = a.twopt.resolve()
    if not a.twopt.is_file():ap.error(f"missing TWOPT executable {a.twopt}")
    root=basis/"twopt_parameter_scan";root.mkdir(exist_ok=True);manifest=[]
    stages=("pilot","stage1","stage2") if a.stage=="all" else (a.stage,)
    if "pilot" in stages:
        for v in pilot_variants():manifest.append(run_variant(basis,root,a.twopt,v))
        timing_report(root,manifest)
    if "stage1" in stages:
        for v in stage1_variants():manifest.append(run_variant(basis,root,a.twopt,v))
    aggs,details=analyze(root,("pilot","stage1","stage2"))
    if "stage2" in stages:
        for v in stage2_variants(root,aggs):manifest.append(run_variant(basis,root,a.twopt,v))
        aggs,details=analyze(root,("pilot","stage1","stage2"))
    write_csv(root/"manifest.csv",manifest);write_csv(root/"stage1_results.csv",[x for x in details if x["stage"]=="stage1"])
    write_csv(root/"t0_ref_comparison.csv",[x for x in details if x["category"] in ("reference","baseline")])
    write_csv(root/"plateau_cusp_metrics.csv",details);write_csv(root/"stage1_ranking.csv",[x for x in aggs if x["stage"]=="stage1"])
    write_csv(root/"stage2_results.csv",[x for x in details if x["stage"]=="stage2"]);write_csv(root/"final_ranking.csv",aggs)
    make_report(root,aggs,manifest);make_plots(root,aggs,details)
    print(f"Scan outputs: {root}");print(f"Report: {root/'report.md'}")


if __name__=="__main__":main()
