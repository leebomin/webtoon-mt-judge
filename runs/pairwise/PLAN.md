# Direct pairwise judge: plan fixed before results (2026-12-02 KST)
Question: is the judge closer to the human when it picks the better of two translations directly, instead of scoring each 1-5?
Background: score judges give 5 to 74-83% of candidates (human 48%), so many pairs come out tied and score-derived
pairwise accuracy sits at 0.55-0.63 (runs/rerun). A direct comparison cannot hide behind a shared 5.

- Pairs: every bubble x every system pair (40 x 3 = 120). Opaque pair ids; which system is shown first is seeded (seed 11).
- Position bias control: each pair is judged in both orders, by separate fresh agents (order 1, order 2). Same model, same prompt.
- Combined verdict: if the two orders pick the same system, that system wins; if they disagree (or either says "same"), the pair is a tie.
- Prompt: prompts/judge_pairwise.md, text-only, with the same character sheet. Judges: Sonnet, Opus. One run per order.
- Metric: pairwise accuracy on the human's non-tied pairs (76), tie = 0.5, as in analyze.py.
  Baseline: the same model's 4 score-based text runs (runs/judge_<m>_text.json + runs/rerun r1-r3) on the same pairs.
- Success (per model): accuracy above the best of its 4 baseline runs AND bubble-bootstrap 95% CI of (pairwise - baseline mean) above 0.
- Also reported: order consistency (share of pairs where both orders agree), position-1 win rate, accuracy on consistent pairs only.
- Results are reported as they come; no re-runs or prompt changes after seeing them.
