from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from itertools import combinations


OBJECT_PATTERNS = (
    ("project", re.compile(r"\b(proyecto(?:\s+minero|\s+energ[eé]tico|\s+e[oó]lico)?\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]{2,}(?:\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]{2,}){0,2})")),
    ("salar", re.compile(r"\b(Salar\s+de\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]+(?:\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]+){0,2})")),
    ("installation", re.compile(r"\b((?:Central|Termoel[eé]ctrica|Fundici[oó]n|Planta|Mina|Minera|Parque\s+E[oó]lico|Embalse|Tranque)\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]{2,}(?:\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ-]{2,}){0,2})")),
    ("agreement", re.compile(r"\b(acuerdo\s+(?:entre\s+)?[A-ZÁÉÍÓÚÑ][\w.-]+(?:\s*(?:-|y)\s*[A-ZÁÉÍÓÚÑ][\w.-]+)+)", re.IGNORECASE)),
    ("consultation", re.compile(r"\b(consulta\s+ind[ií]gena(?:\s+(?:para|por|en)\s+[^.,;:\n]{3,80})?)", re.IGNORECASE)),
    ("docket", re.compile(r"\b((?:Rol|expediente|causa)\s+[A-Z]?-?\d{1,5}(?:-\d{2,4})?)", re.IGNORECASE)),
)


def normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value)
    ascii_text = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", ascii_text.lower()).strip(" .,:;")


def extract_strong_referents(text: str) -> list[dict[str, str]]:
    found: dict[tuple[str, str], dict[str, str]] = {}
    for kind, pattern in OBJECT_PATTERNS:
        for match in pattern.finditer(str(text)):
            evidence = match.group(1).strip()
            value = normalize(evidence)
            if value in {"litio", "mineria", "sma", "agua"}:
                continue
            found[(kind, value)] = {"type": kind, "value": value, "evidence": evidence}
    return sorted(found.values(), key=lambda item: (item["type"], item["value"]))


def build_reference_candidate_pairs(
    texts: list[str],
    *,
    max_group_size: int = 100,
) -> tuple[set[tuple[int, int]], dict]:
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    evidence: dict[tuple[str, str], str] = {}
    for index, text in enumerate(texts):
        for item in extract_strong_referents(text):
            key = (item["type"], item["value"])
            groups[key].append(index)
            evidence[key] = item["evidence"]

    pairs: set[tuple[int, int]] = set()
    accepted: list[dict] = []
    rejected: list[dict] = []
    for key, positions in sorted(groups.items()):
        unique = sorted(set(positions))
        record = {
            "type": key[0],
            "value": key[1],
            "evidence": evidence[key],
            "documents": len(unique),
        }
        if len(unique) < 2:
            continue
        if len(unique) > int(max_group_size):
            record["reason"] = "overbroad_group"
            rejected.append(record)
            continue
        accepted.append(record)
        pairs.update(tuple(pair) for pair in combinations(unique, 2))
    return pairs, {
        "accepted_referents": len(accepted),
        "rejected_overbroad_referents": len(rejected),
        "accepted": accepted,
        "rejected": rejected,
        "candidate_pairs": len(pairs),
        "max_group_size": int(max_group_size),
    }
