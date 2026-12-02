"""Build the calibrated text-judge prompt (plan: runs/calib/PLAN.md). Same anchors as the typesetting calibration."""
import json
jin = json.load(open("runs/judge_input.json", encoding="utf-8"))
anchors = set(json.load(open("runs/typeset_calib/split.json"))["anchors"])
key = json.load(open("runs/blind_key.json")); hk = json.load(open("runs/human_key.json"))
raw = json.load(open("results/human_ratings.json", encoding="utf-8"))
sys2human = {b: {s: L for L, s in hk["main:" + b].items()} for b in anchors}  # system -> human-sheet letter
tmpl = open("prompts/judge.md", encoding="utf-8").read().replace("{IMAGE_CLAUSE}", "You do NOT see the page image; judge from the text only.")
ex, pages = [], []
for p in jin.values():
    todo = {b: d for b, d in p["bubbles"].items() if b not in anchors}
    for b, d in p["bubbles"].items():
        if b not in anchors: continue
        rate = []
        for L in "ABC":  # judge letter -> system -> human rating
            r = raw[f"main|{b}|{sys2human[b][key[b][L]]}"]
            rate.append(f"{L} = {r['score']}" + (f" ({', '.join(r['tags'])})" if r.get("tags") else ""))
        ex.append(f"- {b} | context: {p['context']}\n  source: {d['ja']} | A: {d['A']} | B: {d['B']} | C: {d['C']}\n  human: {'; '.join(rate)}")
    pages.append({"context": p["context"], "bubbles": todo})
assert len(ex) == 8 and sum(len(p["bubbles"]) for p in pages) == 32
block = ("\n\n## Examples from the human rater (calibration)\nThese 8 bubbles were scored by the human rater whose judgments you must match. "
         "They show how strict this rater is and which problems they care about. Use the same standard. Do not judge these example ids again.\n" + "\n".join(ex))
open("runs/calib/judge_text_calib_prompt.txt", "w", encoding="utf-8").write(
    tmpl + block + "\n\nPages to judge (return ONE JSON object with all 32 bubble ids):\n" + json.dumps(pages, ensure_ascii=False, indent=1))
print("ok")
