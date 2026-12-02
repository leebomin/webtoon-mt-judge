"""Tone rule vs human and judge '말투' tags (plan: runs/tone_rule/PLAN.md)."""
import json, sys, statistics as st
sys.path.insert(0, "src"); from tone_rule import flag
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json", encoding="utf-8")); jin = json.load(open("runs/judge_input.json", encoding="utf-8"))
cells, R, HT, HS = [], {}, {}, {}
for n, v in raw.items():
    sec, b, L = n.split("|")
    if sec == "main": s = hk["main:" + b][L]; HT[(b, s)] = "말투" in v.get("tags", []); HS[(b, s)] = v["score"]
for p in jin.values():
    for b, d in p["bubbles"].items():
        for L in "ABC": c = (b, key[b][L]); cells.append(c); R[c] = flag(d["ja"], d[L])
judges = ["sonnet_text", "sonnet_image", "opus_text", "opus_image"]
JT = {c: 0 for c in cells}
for j in judges:
    jr = json.load(open(f"runs/judge_{j}.json", encoding="utf-8"))
    for b, d in jr.items():
        for L, v in d.items(): JT[(b, key[b][L])] += "말투" in v.get("tags", [])
JC = {c: JT[c] >= 3 for c in cells}
def pr(pred, gold):
    tp = sum(pred[c] and gold[c] for c in cells)
    return dict(flags=sum(pred.values()), gold=sum(gold.values()), tp=tp,
                precision=round(tp / max(1, sum(pred.values())), 2), recall=round(tp / max(1, sum(gold.values())), 2))
out = dict(rule_vs_judge_consensus=pr(R, JC), rule_vs_human=pr(R, HT), judge_consensus_vs_human=pr(JC, HT),
           flagged=[dict(bubble=b, system=s, judges_tagged=JT[(b, s)], human_tag=HT[(b, s)], human_score=HS[(b, s)]) for b, s in cells if R[(b, s)]],
           human_score_flagged=round(st.mean(HS[c] for c in cells if R[c]), 2) if any(R.values()) else None,
           human_score_unflagged=round(st.mean(HS[c] for c in cells if not R[c]), 2),
           judge_consensus_cells=[dict(bubble=b, system=s, judges_tagged=JT[(b, s)], human_tag=HT[(b, s)], rule=R[(b, s)]) for b, s in cells if JC[(b, s)]],
           human_tagged_cells=[dict(bubble=b, system=s, judges_tagged=JT[(b, s)], rule=R[(b, s)]) for b, s in cells if HT[(b, s)]])
r = out["rule_vs_judge_consensus"]; out["success"] = r["recall"] >= .5 and r["precision"] >= .5
json.dump(out, open("results/summary_tone_rule.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
