# Non-Claude judge (Gemini 4 Hydrogen): plan fixed before results (2026-12-02 KST)
Question: does a judge from another model family agree with the human differently from the Claude judges?
Background: all 3 translation systems and all judges so far are Claude models. If the Claude judges' leniency (5 to 74-83%)
or their weak agreement (rho 0.24-0.36 over 8 runs) is a Claude trait, a Gemini judge should land outside that range.

- Judge: gemini-4-hydrogen via src/run_api.py (API, temperature 0), text-only, prompts/judge.md, same runs/judge_input.json.
  Called once per page (7 calls), as run_api.py does. 2 runs (g1, g2) to see its own run-to-run spread.
- Compare with the 8 Claude text runs (Sonnet x4, Opus x4): Spearman, pairwise accuracy, share of 5s, system ranking.
- Reading rule: Gemini differs from Claude only if both of its runs fall outside the Claude range (rho 0.24-0.36; share of 5s 74-83%).
- Limit: translations are all Claude, so this cannot test self-preference directly (no non-Claude translation to prefer or not).

Change before any result (17:36 KST): gemini-4-hydrogen kept returning 503 (overloaded) and gemini-4-carbon/neon/argon returned 429
(free-tier quota), so the judge is gemini-3.8-flash, the newest model that answered a test call. Output files: judge_flash38_text_g{1,2}.json.
The first hydrogen attempt also hit a client bug in run_api.py (temporary genai.Client closed mid-request), fixed before this run.
Second change before any result (18:15 KST): gemini-3.8-flash then also returned 503 on every retry for the first page (run aborted, no output).
A real page call on gemini-3.6-flash succeeded (57 s), so the judge is gemini-3.6-flash. Output files: judge_flash36_text_g{1,2}.json.
