"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Cleans text copied from PDFs before it is sent to the TTS engine.
Conservative by design: it repairs layout artefacts, never rewrites wording.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class NormalizeOptions:
    dehyphenate: bool = True
    strip_page_numbers: bool = True
    remove_repeated_headers: bool = True


_INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\u2060\ufeff\u200e\u200f"), None)
_SINGLE_Q = "\u2018\u2019\u201a\u201b\u2032"
_DOUBLE_Q = "\u201c\u201d\u201e\u201f\u2033"
_QUOTES = {**{ord(c): "'" for c in _SINGLE_Q}, **{ord(c): '"' for c in _DOUBLE_Q}}
_HYPHENS = {ord("\u2010"): "-", ord("\u2011"): "-", ord("\u2212"): "-"}

_PAGE_NUM = re.compile(r"^\s*(?:page\s+)?\d{1,4}(?:\s*(?:of|/)\s*\d{1,4})?\s*$|^\s*[-\u2013\u2014]\s*\d{1,4}\s*[-\u2013\u2014]\s*$", re.I)
_DEHYPHEN = re.compile(r"(?<=[A-Za-z])-[ \t]*\n[ \t]*(?=[a-z])")
_TERMINAL = tuple(".,;:!?)\"'-")


def _drop_page_numbers(lines: list[str]) -> list[str]:
    if sum(1 for l in lines if l.strip()) < 2:
        return lines  # a lone number is real content, not a page number
    return [l for l in lines if not _PAGE_NUM.match(l)]


def _drop_repeated(lines: list[str]) -> list[str]:
    nonempty = [l.strip() for l in lines if l.strip()]
    if len(nonempty) < 8:
        return lines
    def key(l: str) -> str:
        return re.sub(r"\d+", "#", l.strip().lower())
    counts = Counter(key(l) for l in nonempty if 4 <= len(l) <= 80 and not l.endswith(_TERMINAL))
    repeated = {k for k, c in counts.items() if c >= 3}
    return [l for l in lines if not (l.strip() and key(l) in repeated)] if repeated else lines


def _join_paragraph(lines: list[str]) -> str:
    """Join hard-wrapped PDF lines; short title-like lines get a full stop (natural pause)."""
    out: list[str] = []
    for i, line in enumerate(lines):
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if (nxt and len(line) < 50 and not line.endswith(_TERMINAL)
                and line[:1].isupper() and nxt[:1].isupper()):
            line += "."
        out.append(line)
    return " ".join(out)


def normalize_text(text: str, opts: NormalizeOptions | None = None) -> str:
    """Return speech-ready text; paragraphs are separated by a blank line."""
    opts = opts or NormalizeOptions()
    if not text:
        return ""
    t = unicodedata.normalize("NFKC", text).translate(_INVISIBLE)
    t = t.translate(_QUOTES).translate(_HYPHENS)
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ").replace("\x0c", "\n\n")
    if opts.dehyphenate:
        t = _DEHYPHEN.sub("", t)
    lines = t.split("\n")
    if opts.strip_page_numbers:
        lines = _drop_page_numbers(lines)
    if opts.remove_repeated_headers:
        lines = _drop_repeated(lines)
    t = "\n".join(lines)
    t = re.sub(r"(\d)\s*\u2013\s*(\d)", r"\1 to \2", t)
    t = re.sub(r"\s*[\u2013\u2014]\s*", ", ", t)
    paragraphs: list[str] = []
    for block in re.split(r"\n\s*\n", t):
        ls = [re.sub(r"[ ]{2,}", " ", l).strip() for l in block.split("\n")]
        ls = [l for l in ls if l]
        if ls:
            p = _join_paragraph(ls)
            p = re.sub(r"\s+([,.;:!?])", r"\1", p)
            paragraphs.append(re.sub(r"\s{2,}", " ", p).strip())
    return "\n\n".join(paragraphs)
