# Translation judge calibration: plan fixed before results (2026-12-02 KST)
Question: does showing the text judge 8 of the human rater's ratings as examples bring its scores closer to the human's?
Background: in typesetting, 8 examples raised Opus rho 0.35 -> 0.73. The translation judges sit at rho ~0.32 and give 5 to 74-83% of candidates (human 48%).
Run-to-run noise is now known (runs/rerun): rho moves 0.07 (Sonnet) - 0.10 (Opus) across identical runs.

- Anchors: the same 8 bubbles as the typesetting study (runs/typeset_calib/split.json, seed 7). Test: the other 32.
- Prompt: prompts/judge.md (text-only clause) + an example block with each anchor's source, A/B/C, page context and the human score + tags,
  mapped to the judge's A/B/C letters (src/calib_text.py). Anchors are removed from the bubbles to judge.
- Judges: Sonnet, Opus, text-only. 2 runs each (c1, c2), fresh agent per run, no access to other files.
- Baseline: the 4 existing text runs per model (runs/judge_<m>_text.json + runs/rerun r1-r3), scored on the same 32 bubbles.
- Primary metric per model: mean Spearman over its calibrated runs minus mean Spearman over its 4 baseline runs, on the 32 test bubbles.
  95% CI by bubble bootstrap (each resample recomputes every run's rho).
- Success (per model): diff CI above 0 AND diff > 0.10 (the larger run-to-run range). Pairwise accuracy, share of 5s, mean score reported alongside.
- Results are reported as they come. No changing anchors, example format or number of runs after seeing results.
