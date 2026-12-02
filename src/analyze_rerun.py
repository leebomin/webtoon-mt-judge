"""Run-to-run variance of the text judges (plan: runs/rerun/PLAN.md). Run 0 = runs/judge_<m>_text.json."""
import json, itertools, statistics as st
from statistics import correlation  # stdlib Spearman (ranked, average ties); scipy not installed here
spearmanr = lambda x, y: type("R", (), {"correlation": correlation(x, y, method="ranked")})
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json"))
H = {}
for n, v in raw.items():
    sec, b, L = n.split("|")
    if sec == "main": H.setdefault(b, {})[hk["main:" + b][L]] = v["score"]
cells = [(b, s) for b in sorted(H) for s in sorted(H[b])]
def load(p):
    j = json.load(open(p, encoding="utf-8"))
    return {(b, key[b][L]): j[b][L]["score"] for b in j for L in "ABC"}
def pa(J):
    a = t = 0
    for b in H:
        for s, u in itertools.combinations(sorted(H[b]), 2):
            h = H[b][s] - H[b][u]
            if h == 0: continue
            j = J[(b, s)] - J[(b, u)]; t += 1; a += (j * h > 0) + .5 * (j == 0)
    return a / t
out = {}
for m in ["sonnet", "opus"]:
    runs = [load(f"runs/judge_{m}_text.json")] + [load(f"runs/rerun/judge_{m}_text_r{k}.json") for k in (1, 2, 3)]
    assert all(set(r) == set(cells) for r in runs), "missing cells"
    rho = [spearmanr([r[c] for c in cells], [H[b][s] for b, s in cells]).correlation for r in runs]
    pw = [pa(r) for r in runs]
    rr = [(spearmanr([x[c] for c in cells], [y[c] for c in cells]).correlation, sum(x[c] == y[c] for c in cells) / len(cells))
          for x, y in itertools.combinations(runs, 2)]
    out[m] = dict(spearman=[round(x, 3) for x in rho], spearman_range=round(max(rho) - min(rho), 3), spearman_sd=round(st.stdev(rho), 3),
                  pairwise=[round(x, 3) for x in pw], pairwise_range=round(max(pw) - min(pw), 3), pairwise_sd=round(st.stdev(pw), 3),
                  share_5=[round(sum(v == 5 for v in r.values()) / len(cells), 2) for r in runs],
                  run_vs_run_spearman=round(st.mean(x for x, _ in rr), 3), run_vs_run_exact=round(st.mean(y for _, y in rr), 3))
json.dump(out, open("results/summary_rerun.json", "w"), indent=1)
print(json.dumps(out, indent=1))
