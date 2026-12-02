"""Translation judge calibration (plan: runs/calib/PLAN.md). Mean over runs, bubble bootstrap on the 32 test bubbles."""
import json, random, itertools, statistics as st
from statistics import correlation  # stdlib Spearman via method="ranked" (average ties)
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json"))
test = json.load(open("runs/typeset_calib/split.json"))["test"]
H = {}
for n, v in raw.items():
    sec, b, L = n.split("|")
    if sec == "main": H.setdefault(b, {})[hk["main:" + b][L]] = v["score"]
S = ["S1", "S2", "S3"]
def load(p):
    j = json.load(open(p, encoding="utf-8")); return {b: {key[b][L]: j[b][L]["score"] for L in "ABC"} for b in test}
def rho(J, sm): return correlation([J[b][s] for b in sm for s in S], [H[b][s] for b in sm for s in S], method="ranked")
def pa(J, sm):
    a = n = 0
    for b in sm:
        for s, u in itertools.combinations(S, 2):
            h = H[b][s] - H[b][u]
            if h == 0: continue
            j = J[b][s] - J[b][u]; n += 1; a += (j * h > 0) + .5 * (j == 0)
    return a / n
def mean_of(f, runs, sm): return st.mean(f(J, sm) for J in runs)
def ci(g, n=2000):
    r = random.Random(0); v = []
    for _ in range(n):
        sm = [r.choice(test) for _ in test]
        try: v.append(g(sm))
        except st.StatisticsError: pass  # resample with constant scores: rho undefined
    v.sort(); return [round(v[int(len(v) * .025)], 3), round(v[int(len(v) * .975)], 3)]
out = {"n_test": len(test), "human_mean": round(st.mean(H[b][s] for b in test for s in S), 2),
       "human_share_5": round(st.mean(H[b][s] == 5 for b in test for s in S), 2)}
for m in ["sonnet", "opus"]:
    B = [load(f"runs/judge_{m}_text.json")] + [load(f"runs/rerun/judge_{m}_text_r{k}.json") for k in (1, 2, 3)]
    C = [load(f"runs/calib/judge_{m}_text_c{k}.json") for k in (1, 2)]
    d = {}
    for name, R in [("baseline_4runs", B), ("calibrated_2runs", C)]:
        d[name] = dict(spearman_runs=[round(rho(J, test), 3) for J in R], pairwise_runs=[round(pa(J, test), 3) for J in R],
                       mean=round(st.mean(J[b][s] for J in R for b in test for s in S), 2),
                       share_5=round(st.mean(J[b][s] == 5 for J in R for b in test for s in S), 2))
    d["diff_spearman"] = dict(mean=round(mean_of(rho, C, test) - mean_of(rho, B, test), 3),
                              ci=ci(lambda sm: mean_of(rho, C, sm) - mean_of(rho, B, sm)))
    d["diff_pairwise"] = dict(mean=round(mean_of(pa, C, test) - mean_of(pa, B, test), 3),
                              ci=ci(lambda sm: mean_of(pa, C, sm) - mean_of(pa, B, sm)))
    d["success"] = d["diff_spearman"]["ci"][0] > 0 and d["diff_spearman"]["mean"] > 0.10
    out[m] = d
json.dump(out, open("results/summary_calib_text.json", "w"), indent=1)
print(json.dumps(out, indent=1))
