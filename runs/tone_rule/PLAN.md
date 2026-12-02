# Rule-based tone (말투) check: plan fixed before results (2026-12-02 KST)
Question: can a few regexes on sentence endings flag 반말/존댓말 errors as well as the LLM judges do?
Background: README finding 3 — on tone, the judges were more consistent than the human rater. In typesetting, one simple rule
(word-break count) matched the Opus judge. This asks the same for translation tone.

- Expected level per bubble, from the Japanese source only (no context sheet, no human input):
  polite markers (です, ます, でしょう, ください, ございます, ません, ましょう) -> 존댓말; plain sentence-final forms (だ, だろ, だよ, ぞ, ぜ, かよ, んだ, じゃねえ, etc.) -> 반말; otherwise unknown.
- Candidate level from Korean sentence endings: 요/니다/니까/세요/십시오 -> 존댓말; 해/야/어/아/지/냐/다/라/군/네/자 endings -> 반말; otherwise unknown.
- Rule flag = expected and candidate both known and different.
- The rule is written by reading only the source and candidate texts, never the tags or scores; it ships with an assert self-check.
- Compare on the 120 cells (40 bubbles x 3 systems) against: (a) human "말투" tag, (b) judge consensus = "말투" tag in >= 3 of the 4 main judges.
  Report flags, precision/recall vs each, and the mean human score of flagged vs unflagged cells.
- Success: recall >= 0.5 and precision >= 0.5 against the judge consensus. Human-tag agreement reported alongside.
- Limit noted up front: the same 40 bubbles are used to write and to test the rule (no held-out set at this size).
