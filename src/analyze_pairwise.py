"""Direct pairwise judge vs score-derived pairwise (plan: runs/pairwise/PLAN.md)."""
import json, random, statistics as st
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json")); pk = json.load(open("runs/pairwise/pair_key.json"))
H = {}
for n, v in raw.items():
    sec, b, L = n.split("|")
    if sec == "main": H.setdefault(b, {})[hk["main:" + b][L]] = v["score"]
pairs = [(pid, v) for pid, v in pk.items() if H[v["bubble"]][v["first"]] != H[v["bubble"]][v["second"]]]  # human non-ties
bids = sorted({v["bubble"] for _, v in pairs})
def human_winner(v): return v["first"] if H[v["bubble"]][v["first"]] > H[v["bubble"]][v["second"]] else v["second"]
def verdicts(m):
    o1 = json.load(open(f"runs/pairwise/judge_{m}_o1.json", encoding="utf-8")); o2 = json.load(open(f"runs/pairwise/judge_{m}_o2.json", encoding="utf-8"))
    assert set(o1) == set(o2) == set(pk), "missing items"
    out = {}
    for pid, v in pk.items():
        w1 = {"A": v["first"], "B": v["second"]}.get(o1[pid])   # order 1: A = first
        w2 = {"A": v["second"], "B": v["first"]}.get(o2[pid])   # order 2: A = second
        out[pid] = dict(win=w1 if w1 and w1 == w2 else None, consistent=(w1 == w2), o1=o1[pid], o2=o2[pid])
    return out
def acc_direct(V, sm):
    c = [b for b in sm]; s = n = 0
    for b in c:
        for pid, v in by_bubble[b]:
            n += 1; w = V[pid]["win"]; s += .5 if w is None else (w == human_winner(v))
    return s / n
def acc_score(J, sm):
    s = n = 0
    for b in sm:
        for pid, v in by_bubble[b]:
            d = J[b][v["first"]] - J[b][v["second"]]; h = H[b][v["first"]] - H[b][v["second"]]
            n += 1; s += .5 if d == 0 else (d * h > 0)
    return s / n
by_bubble = {}
for pid, v in pairs: by_bubble.setdefault(v["bubble"], []).append((pid, v))
def load(p): j = json.load(open(p, encoding="utf-8")); return {b: {key[b][L]: j[b][L]["score"] for L in "ABC"} for b in j}
out = {"n_pairs": len(pairs)}
for m in ["sonnet", "opus"]:
    V = verdicts(m)
    B = [load(f"runs/judge_{m}_text.json")] + [load(f"runs/rerun/judge_{m}_text_r{k}.json") for k in (1, 2, 3)]
    base = [acc_score(J, bids) for J in B]
    r = random.Random(0); diffs = []
    for _ in range(2000):
        sm = [r.choice(bids) for _ in bids]; diffs.append(acc_direct(V, sm) - st.mean(acc_score(J, sm) for J in B))
    diffs.sort()
    cons = [pid for pid, _ in pairs if V[pid]["consistent"] and V[pid]["win"]]
    pos1 = [x for pid in pk for x in (V[pid]["o1"], V[pid]["o2"]) if x in ("A", "B")]
    d = dict(direct=round(acc_direct(V, bids), 3), baseline_runs=[round(x, 3) for x in base],
             diff_vs_baseline_mean=round(acc_direct(V, bids) - st.mean(base), 3), diff_ci=[round(diffs[50], 3), round(diffs[1949], 3)],
             order_consistency_all120=round(st.mean(V[pid]["consistent"] for pid in pk), 3),
             position_A_win_rate=round(st.mean(x == "A" for x in pos1), 3),
             same_answers=sum(x == "same" for pid in pk for x in (V[pid]["o1"], V[pid]["o2"])),
             acc_on_consistent=round(st.mean(V[pid]["win"] == human_winner(pk[pid]) for pid in cons), 3), n_consistent=len(cons))
    d["success"] = d["direct"] > max(base) and d["diff_ci"][0] > 0
    out[m] = d
json.dump(out, open("results/summary_pairwise.json", "w"), indent=1)
print(json.dumps(out, indent=1))
