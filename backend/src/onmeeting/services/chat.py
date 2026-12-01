"""Helpers for chat answers: language guess, citation markers, local dates."""

import re
from typing import Any

NOT_ENOUGH = (
    "Bu savolga javob beradigan ma'lumot meeting'lar va hujjatlarda topilmadi. "
    "Tegishli yozuv yoki hujjat yuklasangiz, qayta so'rang."
)

_CITATION = re.compile(r"\s*\[(\d+(?:\s*,\s*\d+)*)\]")
_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_UZBEK_MARKS = re.compile(
    r"\b\w*[og]['ʻ‘’]\w*|\b(?:va|bu|uchun|bilan|qilish|kerak|emas|bor|yo'q)\b", re.IGNORECASE
)
_ENGLISH_WORDS = re.compile(r"\b(?:the|and|is|are|was|of|to|in|that|with)\b", re.IGNORECASE)


def guess_language(text: str) -> str:
    """The language to speak a text in: "ru", "en" or "uz" (the default)."""
    if len(_CYRILLIC.findall(text)) > len(text) // 4:
        return "ru"
    if len(_ENGLISH_WORDS.findall(text)) > len(_UZBEK_MARKS.findall(text)):
        return "en"
    return "uz"


def strip_markers(answer: str) -> tuple[str, set[int]]:
    """Remove citation markers like [1] or [1, 2] from the answer text and
    return the clean text with the numbers it cited."""
    cited = {int(n) for group in _CITATION.findall(answer) for n in re.findall(r"\d+", group)}
    clean = _CITATION.sub("", answer)
    clean = re.sub(r"[ \t]+([.,;:!?])", r"\1", clean)
    clean = re.sub(r"[ \t]{2,}", " ", clean)
    return clean.strip(), cited


def citation_from(source: dict[str, Any]) -> dict[str, Any]:
    """The public form of a numbered source, shown under the answer."""
    keys = (
        "n",
        "kind",
        "title",
        "quote",
        "meeting_id",
        "start_ms",
        "speaker",
        "document_id",
        "page",
        "date",
    )
    return {k: source[k] for k in keys if source.get(k) is not None}


def plain_text(markdown: str) -> str:
    """Markdown answer as text to read aloud: no **, #, ` or list markers."""
    text = re.sub(r"`{1,3}", "", markdown)
    text = re.sub(r"(\*\*|__|\*|_)(?=\S)(.+?)(?<=\S)\1", r"\2", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text.strip()
