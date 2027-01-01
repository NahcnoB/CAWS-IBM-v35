"""Reproduce Fig. 8 and the three grid comparisons in Sec. 5.4 of revision 35.

Run from a fresh analysis working copy, after stats.py and tcheck.py.
Usage: python3.11 -B ../v35/reduce.py
Dependencies: Python 3.11, NumPy, and the extracted archives 01-03.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from numpy.linalg import norm

sys.path.insert(0, str(Path.cwd()))
from paired import summary26 as paired

out = Path("check35")
out.mkdir(exist_ok=True)
errors, _, _, _ = paired.load()
positions = paired.layout(paired.TEST)[0]
assert len(positions) == 8 and len(set(positions)) == 8
target = (7, 2, 1, 0.23)
assert target in positions

def save_csv(name, rows):
    with (out / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def extrapolate(coarse, fine, d=2):
    return (2**d * fine - coarse) / (2**d - 1)

def close(x, y):
    assert math.isclose(x, y, rel_tol=1.e-9, abs_tol=1.e-12), (x, y)

def mean(rows, key):
    return float(np.mean([float(r[key]) for r in rows]))

# E_P contains both Cartesian components at 201 times, scaled by ||J_ref||.
# The figure shows only the projection onto the unit normal.
stats, pairs, tex = {}, [], []
for method in ("S2", "CA"):
    batch = []
    for pos in positions:
        a, b, j, eta = pos
        x, y, z = [errors[paired.TEST, method, pos, p] for p in (160, 320, 640)]
        assert x.shape == y.shape == z.shape == (201, 2)
        q = math.log2(norm(y) / norm(z))
        R2 = norm(y-z) / (3*norm(z))
        cosine = np.vdot(y, z) / (norm(y)*norm(z))
        ext = extrapolate(y, z)
        retained = 100*norm(ext)/norm(z)
        close(9*R2**2, 1+4**q-2**(q+1)*cosine)
        close(9*(retained/100)**2, (2**q-4)**2+8*2**q*(1-cosine))
        row = dict(method=method, a=a, b=b, j=j, eta=eta, q_320_640=q,
                   R2=R2, cosphi=float(cosine), retained_pct=float(retained),
                   direct640_pct=float(100*norm(z)),
                   ext2_320_640_pct=float(100*norm(ext)),
                   ext2_160_320_pct=float(100*norm(extrapolate(x, y))))
        batch.append(row)
        if pos == target:
            normal = np.array([a, b])/math.hypot(a, b)
            # Convert from the norm over 201 times to the rms reference.
            scale = 1.e5*math.sqrt(201)
            data = np.column_stack([np.arange(201)/40, (y@normal)*scale/4,
                                    (z@normal)*scale])
            assert np.max(abs(data[:, 1:])) < 5
            np.savetxt(out / (method+".dat"), data,
                       header="time coarse_quarter fine", comments="")
            stats[method+"_cos"] = float(cosine)
            stats[method+"_excess"] = float(100*(R2-1))
            stats[method+"_retained"] = float(retained)
            name = "Control" if method == "S2" else "Method"
            tex.append(r"\def\%sCos{%.5f}" % (name, cosine))
            tex.append(r"\def\%sLeft{%.1f}" % (name, retained))
    pairs.extend(batch)
    stats[method+"_mincos"] = min(r["cosphi"] for r in batch)
    stats[method+"_maxcos"] = max(r["cosphi"] for r in batch)
    for key in ("direct640_pct", "ext2_320_640_pct", "ext2_160_320_pct"):
        stats[method+"_"+key] = mean(batch, key)
    if method == "CA":
        stats["n_better"] = sum(r["ext2_160_320_pct"] < r["direct640_pct"] for r in batch)
        assert stats["n_better"] == 8
stats["crossgrid"] = stats["CA_direct640_pct"]/stats["CA_ext2_160_320_pct"]
stats["same_pair"] = stats["S2_ext2_320_640_pct"]/stats["CA_ext2_320_640_pct"]
save_csv("directions.csv", pairs)
(out/"labels.tex").write_text("\n".join(tex)+"\n")

# Read the reductions that tcheck.py recomputes from the force histories.
with Path("results/t_pairs.csv").open(newline="") as f:
    table = [r for r in csv.DictReader(f) if r["group"]=="T" and r["P"]=="640"]
methods = {"E":"EVS", "J":"Ghost penalty", "K":"GEVS-K", "M":"GEVS-M", "CA":"CAWS-IBM"}
rows = []
for code, name in methods.items():
    block = [r for r in table if r["method"] == code]
    assert len(block) == 8
    assert {(int(r["a"]), int(r["b"]), int(r["j"]), float(r["eta"]))
            for r in block} == set(positions)
    d1, d2 = mean(block, "ext1"), mean(block, "ext2")
    rows.append(dict(method=name, d1_pct=d1, d2_pct=d2,
                     n_d1_smaller=sum(float(r["ext1"]) < float(r["ext2"]) for r in block)))
    if code == "CA":
        close(d2, stats["CA_ext2_320_640_pct"])
        close(mean(block, "pct"), stats["CA_direct640_pct"])
        assert d2 < d1
    else:
        assert d1 < d2
for d in ("d1","d2"):
    vals = [r[d+"_pct"] for r in rows[:-1]]
    stats[d+"_min"] = min(vals)
    stats[d+"_max"] = max(vals)
save_csv("exponents.csv",rows)
(out/"summary.json").write_text(json.dumps(stats,indent=2,sort_keys=True)+"\n")
print((out/"summary.json").read_text(),(out/"exponents.csv").read_text())
