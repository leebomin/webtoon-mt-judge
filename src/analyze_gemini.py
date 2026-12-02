"""Gemini text judge vs the 8 Claude text runs (plan: runs/gemini/PLAN.md)."""
import json, itertools, statistics as st
from statistics import correlation  # stdlib Spearman (method="ranked")
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json"))
H = {}
for n, v in raw.items():
    sec, b, L = n.split("|")
    if sec == "main": H.setdefault(b, {})[hk["main:" + b][L]] = v["score"]
cells = [(b, s) for b in sorted(H) for s in sorted(H[b])]
def load(p): j = json.load(open(p, encoding="utf-8")); return {(b, key[b][L]): j[b][L]["score"] for b in j for L in "ABC"}
def rho(J): return correlation([J[c] for c in cells], [H[b][s] for b, s in cells], method="ranked")
def pa(J):
    a = t = 0
    for b in H:
        for s, u in itertools.combinations(sorted(H[b]), 2):
            h = H[b][s] - H[b][u]
            if h == 0: continue
            j = J[(b, s)] - J[(b, u)]; t += 1; a += (j * h > 0) + .5 * (j == 0)
    return a / t
def desc(J): return dict(spearman=round(rho(J), 3), pairwise=round(pa(J), 3), share_5=round(st.mean(v == 5 for v in J.values()), 2),
                         mean=round(st.mean(J.values()), 2), system_mean={s: round(st.mean(J[(b, s)] for b in H), 2) for s in ["S1", "S2", "S3"]})
claude = {f"{m}_r{k}": load(p) for m in ["sonnet", "opus"] for k, p in enumerate([f"runs/judge_{m}_text.json"] + [f"runs/rerun/judge_{m}_text_r{i}.json" for i in (1, 2, 3)])}
gem = {f"flash36_g{g}": load(f"runs/gemini/judge_flash36_text_g{g}.json") for g in (1, 2)}
C = {k: desc(v) for k, v in claude.items()}; G = {k: desc(v) for k, v in gem.items()}
rng = lambda f: [min(d[f] for d in C.values()), max(d[f] for d in C.values())]
out = dict(gemini=G, claude_range=dict(spearman=rng("spearman"), pairwise=rng("pairwise"), share_5=rng("share_5")),
           human=dict(share_5=round(st.mean(H[b][s] == 5 for b, s in cells), 2), system_mean={s: round(st.mean(H[b][s] for b in H), 2) for s in ["S1", "S2", "S3"]}),
           gemini_run_vs_run_exact=round(st.mean(gem["flash36_g1"][c] == gem["flash36_g2"][c] for c in cells), 3),
           gemini_vs_claude_mean_spearman=round(st.mean(correlation([g[c] for c in cells], [cl[c] for c in cells], method="ranked") for g in gem.values() for cl in claude.values()), 3))
lo, hi = out["claude_range"]["spearman"]; s5lo, s5hi = out["claude_range"]["share_5"]
out["outside_claude_range"] = dict(spearman=all(not lo <= g["spearman"] <= hi for g in G.values()), share_5=all(not s5lo <= g["share_5"] <= s5hi for g in G.values()))
json.dump(out, open("results/summary_gemini.json", "w"), indent=1)
print(json.dumps(out, indent=1))
