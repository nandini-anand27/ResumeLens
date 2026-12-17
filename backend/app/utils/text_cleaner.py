"""
Text cleaning and preprocessing utilities.

Pipeline
--------
raw text
  → unicode normalise
  → lowercase
  → remove control chars / excessive whitespace
  → remove stopwords
  → lemmatise (via spaCy)
  → return cleaned tokens + cleaned string
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from typing import NamedTuple

import spacy


class CleanResult(NamedTuple):
    cleaned_text: str          # single cleaned string (space-joined lemmas)
    tokens: list[str]          # individual lemmatised tokens
    sentences: list[str]       # original sentences (for context extraction)


@lru_cache(maxsize=1)
def _load_nlp() -> spacy.language.Language:
    """
    Load spaCy model once and cache it.

    The dependency parser is disabled for speed and replaced with the
    lightweight 'sentencizer' so sentence boundaries still exist for
    keyword-context extraction.  Falls back to a blank English pipeline
    with a sentencizer if the model is not installed.
    """
    try:
        nlp = spacy.load("en_core_web_sm", disable=["ner", "parser"])
        nlp.add_pipe("sentencizer")
        return nlp
    except OSError:
        nlp = spacy.blank("en")
        nlp.add_pipe("sentencizer")
        return nlp


# spaCy's default stop-word list covers common English; we add a few extras.
_EXTRA_STOPWORDS = {
    "experience", "work", "working", "years", "year", "ability",
    "strong", "excellent", "good", "great", "knowledge",
}


def _unicode_normalise(text: str) -> str:
    """Normalize to NFC and replace non-breaking spaces."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u00a0", " ").replace("\u2019", "'")
    return text


def _remove_control_chars(text: str) -> str:
    """Strip control characters but keep newlines and tabs."""
    return re.sub(r"[^\S\n\t ]+", " ", text)


def _collapse_whitespace(text: str) -> str:
    """Collapse multiple spaces/blank lines to one."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def clean_text(raw: str) -> CleanResult:
    """
    Full preprocessing pipeline.

    Parameters
    ----------
    raw : str
        Raw text from extraction (PDF/DOCX/paste).

    Returns
    -------
    CleanResult
        cleaned_text  – lemmatised, stopword-removed string
        tokens        – individual lemmas (for TF-IDF / skill matching)
        sentences     – original sentence strings (for keyword context)
    """
    # 1. Normalise unicode
    text = _unicode_normalise(raw)
    # 2. Remove control chars
    text = _remove_control_chars(text)
    # 3. Collapse whitespace
    text = _collapse_whitespace(text)

    nlp = _load_nlp()
    doc = nlp(text)

    # Collect original sentences for context extraction
    sentences: list[str] = [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    # Build cleaned token list: alphabetic, non-stop, lemmatised
    tokens: list[str] = []
    for token in doc:
        if (
            token.is_alpha
            and not token.is_stop
            and token.lemma_.lower() not in _EXTRA_STOPWORDS
            and len(token.lemma_) > 1
        ):
            tokens.append(token.lemma_.lower())

    cleaned_text = " ".join(tokens)
    return CleanResult(cleaned_text=cleaned_text, tokens=tokens, sentences=sentences)


def extract_ngrams(tokens: list[str], n: int = 2) -> list[str]:
    """
    Build n-grams from a token list.
    Bi-grams and tri-grams help match multi-word skills like 'machine learning'.
    """
    return [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]
