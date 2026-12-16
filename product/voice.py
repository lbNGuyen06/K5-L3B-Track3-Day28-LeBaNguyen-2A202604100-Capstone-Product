"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}   # từ đệm hay gặp; "không" KHÔNG nằm ở đây vì nó là chữ số 0
_WRITTEN = re.compile(r"\bdh[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?]+")


def _read_spoken(transcript: str, start: int) -> tuple[str | None, int]:
    """Đọc đúng 3 chữ số bằng lời kể từ vị trí start. Thiếu chữ số -> (None, start)."""
    digits: list[str] = []
    for m in _TOKEN.finditer(transcript, start):
        tok = m.group(0).lower()
        if tok in WORD2DIGIT:
            digits.append(WORD2DIGIT[tok])
            if len(digits) == 3:
                return "".join(digits), m.end()
        elif tok not in FILLERS:
            break
    return None, start


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    # (vị trí bắt đầu, 3 chữ số hoặc None nếu đọc dở, vị trí kết thúc, độ tin cậy)
    mentions = [(m.start(), m.group(1), m.end(), 0.95) for m in _WRITTEN.finditer(transcript)]
    for m in _SPOKEN_PREFIX.finditer(transcript):
        digits, end = _read_spoken(transcript, m.end())
        mentions.append((m.start(), digits, end if digits else m.end(), 0.8))
    if not mentions:
        return out
    # Khách tự sửa mã trong cùng cuộc gọi: mã nói sau cùng thắng. Mã cuối đọc dở thì hỏi lại.
    start, digits, end, confidence = max(mentions, key=lambda x: x[0])
    if digits is None:
        return out
    out.update(order_id=f"DH-{digits}", confidence=confidence, evidence=transcript[start:end], ask_back=False)
    return out
