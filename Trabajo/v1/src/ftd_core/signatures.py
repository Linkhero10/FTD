from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


WORD_RE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+(?:-[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+)*")
LEADING_ARTICLE_RE = re.compile(r"^(?:El|La|Los|Las)\s+", re.IGNORECASE)
NAME_CONNECTORS = {"de", "del", "la", "las", "los", "y", "e"}
GENERIC_NAMES = {
    "empresa",
    "proyecto",
    "gobierno",
    "ministerio",
    "municipalidad",
    "region",
    "comuna",
    "autoridad",
    "autoridades",
    "comunidad",
    "comunidades",
    "organizacion",
    "organizaciones",
}
SPANISH_STOPWORDS = {
    "ante",
    "como",
    "con",
    "contra",
    "del",
    "desde",
    "donde",
    "durante",
    "entre",
    "esta",
    "este",
    "estos",
    "para",
    "pero",
    "porque",
    "sobre",
    "tambien",
    "tras",
    "una",
    "uno",
    "unos",
    "que",
    "las",
    "los",
    "por",
    "sin",
    "sus",
}


def normalize_text(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = re.sub(r"[^A-Za-z0-9]+", " ", text).lower()
    return " ".join(text.split())


def extract_named_phrases(text: object) -> list[dict[str, str]]:
    raw = str(text or "")
    found: dict[str, str] = {}
    words = list(WORD_RE.finditer(raw))
    index = 0
    while index < len(words):
        token = words[index].group(0)
        if not token[0].isupper():
            index += 1
            continue
        end = index
        while end + 1 < len(words):
            candidate = words[end + 1].group(0)
            if candidate[0].isupper():
                end += 1
                continue
            if (
                candidate.lower() in NAME_CONNECTORS
                and end + 2 < len(words)
                and words[end + 2].group(0)[0].isupper()
            ):
                end += 2
                continue
            break
        evidence = raw[words[index].start() : words[end].end()]
        evidence = LEADING_ARTICLE_RE.sub("", evidence.strip()).strip()
        normalized = normalize_text(evidence)
        if (
            normalized
            and normalized not in GENERIC_NAMES
            and len(normalized) >= 4
            and not normalized.isdigit()
        ):
            found.setdefault(normalized, evidence)
        index = end + 1
    return [
        {"normalized": normalized, "evidence": evidence}
        for normalized, evidence in sorted(found.items())
    ]


def build_place_gazetteer(
    corpus: pd.DataFrame,
    columns: Iterable[str],
) -> dict[str, str]:
    gazetteer: dict[str, str] = {}
    for column in columns:
        if column not in corpus.columns:
            continue
        for value in corpus[column].dropna().astype(str):
            original = value.strip()
            normalized = normalize_text(original)
            if len(normalized) >= 4:
                gazetteer.setdefault(normalized, original)
    return gazetteer


def _literal_word_span(text: str, normalized_phrase: str) -> str | None:
    words = list(WORD_RE.finditer(text))
    target_size = len(normalized_phrase.split())
    for start in range(len(words) - target_size + 1):
        end = start + target_size - 1
        evidence = text[words[start].start() : words[end].end()]
        if normalize_text(evidence) == normalized_phrase:
            return evidence
    return None


def extract_literal_places(
    text: object,
    gazetteer: dict[str, str],
) -> list[dict[str, str]]:
    raw = str(text or "")
    normalized_words = normalize_text(raw).split()
    lengths = sorted({len(value.split()) for value in gazetteer})
    present: set[str] = set()
    for size in lengths:
        if size > len(normalized_words):
            continue
        for start in range(len(normalized_words) - size + 1):
            candidate = " ".join(normalized_words[start : start + size])
            if candidate in gazetteer:
                present.add(candidate)
    result: list[dict[str, str]] = []
    for normalized in sorted(present, key=lambda item: (-len(item.split()), item)):
        evidence = _literal_word_span(raw, normalized)
        if evidence is not None:
            result.append({"normalized": normalized, "evidence": evidence})
    result.sort(key=lambda item: item["normalized"])
    return result


def extract_salient_terms(
    texts: list[str],
    *,
    max_features: int,
    top_terms: int,
) -> list[list[str]]:
    if not texts:
        return []
    vectorizer = TfidfVectorizer(
        preprocessor=normalize_text,
        stop_words=sorted(SPANISH_STOPWORDS),
        ngram_range=(1, 2),
        min_df=1 if len(texts) < 20 else 2,
        max_df=0.98,
        max_features=max_features,
        sublinear_tf=True,
    )
    matrix = vectorizer.fit_transform(texts)
    terms = vectorizer.get_feature_names_out()
    result: list[list[str]] = []
    for row_index in range(matrix.shape[0]):
        row = matrix.getrow(row_index)
        if not row.nnz:
            result.append([])
            continue
        order = sorted(
            zip(row.indices.tolist(), row.data.tolist()),
            key=lambda pair: (-pair[1], terms[pair[0]]),
        )[:top_terms]
        result.append([str(terms[index]) for index, _ in order])
    return result
