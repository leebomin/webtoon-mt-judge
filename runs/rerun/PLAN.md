# Run-to-run variance of the translation judge: plan fixed before results (2026-12-02 KST)
Question: how much do the judge-human agreement numbers move when the *same* judge, prompt and input are run again?
The v3 and calibration comparisons each pit two different runs against each other, so their deltas mix the method effect with this noise.
- Input: runs/judge_input.json (character sheet, no image), prompt prompts/judge.md with the text-only clause, as in runs/judge_*_text.json.
- Judges: Sonnet, Opus. 3 new runs each (r1-r3), fresh agent per run, no access to other runs, human ratings or the blind key.
- Original runs/judge_<m>_text.json counts as run 0, so 4 runs per model.
- Report per model: Spearman and pairwise accuracy of each run vs human, their range (max - min) and SD;
  score agreement between runs (exact match share, Spearman run vs run).
- Reading rule: a past delta (v3 vs v2, calib vs base) is only called a method effect if it is larger than the run-to-run range of the same model.
