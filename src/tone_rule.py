"""Rule-based tone (반말/존댓말) check from sentence endings (plan: runs/tone_rule/PLAN.md).
Expected level from the Japanese source only; candidate level from Korean endings; flag when both known and different."""
import re
JA_POLITE = ("です", "でした", "ます", "ました", "まして", "でしょう", "ください", "ございます", "ません", "ましょう", "いえ")
JA_PLAIN_END = ("だ", "だよ", "だろ", "だぁ", "よ", "ぞ", "ぜ", "ね", "のか", "ろ", "れ", "た", "る", "いう")
KO_POLITE_END = ("요", "니다", "니까", "죠", "세요", "시오", "뇨")
KO_PLAIN_END = ("지", "다", "라", "군", "네", "자", "냐", "걸", "데", "래")
PLAIN_VOWELS = {0, 4, 1, 9, 14, 10, 15, 6, 2}  # ㅏ ㅓ ㅐ ㅘ ㅝ ㅙ ㅞ ㅕ ㅑ : open-syllable 해체 endings (해, 워, 봐, 돼...)

def ja_level(src):
    s = re.sub(r"[\s.。…・!?！？ッツ」』]+$", "", src)
    if any(m in src for m in JA_POLITE): return "polite"
    if s.endswith(JA_PLAIN_END): return "plain"
    return None

def ko_chunk(c):
    c = c.strip()
    if not c: return None
    if c.endswith(KO_POLITE_END): return "polite"
    if c.endswith(KO_PLAIN_END): return "plain"
    ch = ord(c[-1]) - 0xAC00
    if 0 <= ch < 11172 and ch % 28 == 0 and (ch // 28) % 21 in PLAIN_VOWELS and len(c.split()[-1]) > 1: return "plain"
    return None

def ko_level(ko):
    lv = {ko_chunk(c) for c in re.split(r"[.!?,~…。！？]+", ko)} - {None}
    return "polite" if "polite" in lv else ("plain" if lv else None)

def flag(src, ko):
    e, k = ja_level(src), ko_level(ko)
    return bool(e and k and e != k)

# self-check
assert ja_level("いっいえ!そういうわけでは...") == "polite" and ja_level("やめろ...") == "plain" and ja_level("ったく") is None
assert ja_level("今も亡霊のように悪党を撃って回ってるという...") == "plain" and ja_level("当たり前でしょ!") is None
assert ko_level("아, 아냐! 그런 건 아니고...") == "plain" and ko_level("아, 아뇨! 그런 건 아니고...") == "polite"
assert ko_level("......난 언제나 아름다워") == "plain" and ko_level("잘 먹겠습니다") == "polite" and ko_level("분명") is None
assert flag("いっいえ!そういうわけでは...", "아, 아냐! 그런 건 아니고...") and not flag("やめろ...", "그만둬...")
