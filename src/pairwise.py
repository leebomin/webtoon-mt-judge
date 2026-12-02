"""Build the two-order pairwise prompts (plan: runs/pairwise/PLAN.md). Writes runs/pairwise/{prompt_o1,prompt_o2}.txt and pair_key.json."""
import json, random, itertools
jin = json.load(open("runs/judge_input.json", encoding="utf-8")); key = json.load(open("runs/blind_key.json"))
tmpl = open("prompts/judge_pairwise.md", encoding="utf-8").read()
r = random.Random(11); pk = {}; pages = {1: [], 2: []}
for p in jin.values():
    items = {1: {}, 2: {}}
    for b, d in p["bubbles"].items():
        txt = {key[b][L]: d[L] for L in "ABC"}
        for x, y in itertools.combinations(sorted(txt), 2):
            if r.random() < .5: x, y = y, x
            pid = f"p{len(pk):03d}"; pk[pid] = {"bubble": b, "first": x, "second": y}
            items[1][pid] = {"source": d["ja"], "A": txt[x], "B": txt[y]}
            items[2][pid] = {"source": d["ja"], "A": txt[y], "B": txt[x]}
    for o in (1, 2): pages[o].append({"context": p["context"], "items": items[o]})
assert len(pk) == 120
for o in (1, 2):
    open(f"runs/pairwise/prompt_o{o}.txt", "w", encoding="utf-8").write(tmpl + "\nItems (return ONE JSON object with all 120 item ids):\n" + json.dumps(pages[o], ensure_ascii=False, indent=1))
json.dump(pk, open("runs/pairwise/pair_key.json", "w"), indent=1)
print("ok", sum(v["first"] < v["second"] for v in pk.values()), "of 120 shown in S-order")
