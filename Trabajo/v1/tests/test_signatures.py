from __future__ import annotations

import pandas as pd

from ftd_core.signatures import (
    build_place_gazetteer,
    extract_literal_places,
    extract_named_phrases,
    normalize_text,
)


def test_normalize_text_removes_accents_and_preserves_words():
    assert normalize_text("  Quintero-Puchuncavi y Region de Atacama ") == (
        "quintero puchuncavi y region de atacama"
    )


def test_extract_named_phrases_retains_literal_evidence():
    text = "La Coalicion Chao Carbon solicito medidas a Guacolda Energia en Huasco."

    phrases = extract_named_phrases(text)

    assert {item["normalized"] for item in phrases} >= {
        "coalicion chao carbon",
        "guacolda energia",
        "huasco",
    }
    assert all(item["evidence"] in text for item in phrases)


def test_extract_named_phrases_excludes_generic_sentence_starters():
    phrases = extract_named_phrases("El Proyecto fue presentado. La Empresa respondio.")

    assert phrases == []


def test_place_gazetteer_uses_nonempty_geographic_columns():
    corpus = pd.DataFrame(
        {
            "geo_comuna": ["San Pedro de Atacama", None],
            "geo_region": ["Region de Antofagasta", "Region del Biobio"],
        }
    )

    gazetteer = build_place_gazetteer(corpus, ["geo_comuna", "geo_region"])

    assert "san pedro de atacama" in gazetteer
    assert "region del biobio" in gazetteer


def test_extract_literal_places_rejects_unmentioned_gazetteer_values():
    text = "Vecinos de Penco rechazaron el proyecto."
    gazetteer = {
        "penco": "Penco",
        "region del biobio": "Region del Biobio",
    }

    places = extract_literal_places(text, gazetteer)

    assert places == [{"normalized": "penco", "evidence": "Penco"}]
