"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Sentence segmentation and TTS chunking (no NLTK / no downloads).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_ABBR = {
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "fig", "figs", "eq", "eqs",
    "no", "nos", "vol", "pp", "al", "e.g", "i.e", "cf", "approx", "inc", "ltd", "co", "dept",
    "ed", "eds", "sec", "ch", "u.s", "u.k", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
    "sep", "sept", "oct", "nov", "dec", "est", "ca", "resp", "viz", "ph.d", "m.d",
}
_BOUNDARY = re.compile(r"""([.!?]+["')\]]*)(\s+)""")


@dataclass(frozen=True)
class Chunk:
    text: str
    pause_ms: int  # silence appended after this chunk


def split_sentences(paragraph: str) -> list[str]:
    out: list[str] = []
    start = 0
    for m in _BOUNDARY.finditer(paragraph):
        before = paragraph[start:m.start(1)].split()
        word = (before[-1] if before else "").lower().lstrip("(\"'[")
        nxt = paragraph[m.end():m.end() + 1]
        punct = m.group(1)
        if punct[0] == ".":
            if len(punct) == 1 and (word in _ABBR or (len(word) == 1 and word.isalpha())):
                continue
            if nxt.islower():
                continue
        elif nxt.islower():
            continue
        out.append(paragraph[start:m.end(1)].strip())
        start = m.end()
    tail = paragraph[start:].strip()
    if tail:
        out.append(tail)
    return out


def _split_long(sentence: str, limit: int) -> list[str]:
    """Split an over-long sentence at clause marks, then at word boundaries."""
    if len(sentence) <= limit:
        return [sentence]
    parts = re.split(r"(?<=[,;:])\s+", sentence)
    pieces: list[str] = []
    cur = ""
    for p in parts:
        if cur and len(cur) + 1 + len(p) > limit:
            pieces.append(cur); cur = p
        else:
            cur = f"{cur} {p}".strip()
    if cur:
        pieces.append(cur)
    final: list[str] = []
    for p in pieces:
        while len(p) > limit:
            cut = p.rfind(" ", 0, limit)
            cut = cut if cut > limit // 2 else limit
            final.append(p[:cut].strip()); p = p[cut:].strip()
        if p:
            final.append(p)
    return final


def make_chunks(text: str, max_chars: int = 320, first_max_chars: int = 160,
                sentence_pause_ms: int = 140, paragraph_pause_ms: int = 420) -> list[Chunk]:
    """Paragraph → sentences → packed chunks. The first chunk is small for low latency."""
    chunks: list[Chunk] = []
    for para in (p for p in text.split("\n\n") if p.strip()):
        cur = ""
        para_chunks: list[str] = []
        for sent in split_sentences(para):
            limit = first_max_chars if (not chunks and not para_chunks) else max_chars
            for piece in _split_long(sent, limit):
                limit = first_max_chars if (not chunks and not para_chunks) else max_chars
                if cur and len(cur) + 1 + len(piece) > limit:
                    para_chunks.append(cur); cur = piece
                else:
                    cur = f"{cur} {piece}".strip()
        if cur:
            para_chunks.append(cur)
        for i, c in enumerate(para_chunks):
            last = i == len(para_chunks) - 1
            chunks.append(Chunk(c, paragraph_pause_ms if last else sentence_pause_ms))
    return chunks
