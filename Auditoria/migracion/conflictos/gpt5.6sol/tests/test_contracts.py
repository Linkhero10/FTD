from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ftd_core.contracts import AlignmentError, validate_alignment


def _valid_inputs():
    corpus = pd.DataFrame({"id": ["a", "b"], "titulo": ["A", "B"]})
    embeddings = np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    families = pd.DataFrame(
        {"id": ["a", "b"], "benchmark_pos": [0, 1], "family_topic": [2, 3]}
    )
    return corpus, embeddings, families


def test_validate_alignment_accepts_equal_ordered_inputs():
    corpus, embeddings, families = _valid_inputs()

    audit = validate_alignment(corpus, embeddings, families)

    assert audit == {
        "rows": 2,
        "embedding_dimensions": 2,
        "unique_ids": 2,
        "family_rows": 2,
    }


def test_validate_alignment_rejects_duplicate_corpus_ids():
    corpus, embeddings, families = _valid_inputs()
    corpus.loc[1, "id"] = "a"

    with pytest.raises(AlignmentError, match="duplicate corpus IDs"):
        validate_alignment(corpus, embeddings, families)


def test_validate_alignment_rejects_embedding_row_mismatch():
    corpus, embeddings, families = _valid_inputs()

    with pytest.raises(AlignmentError, match="embedding rows"):
        validate_alignment(corpus, embeddings[:1], families)


def test_validate_alignment_rejects_family_order_mismatch():
    corpus, embeddings, families = _valid_inputs()
    families = families.iloc[::-1].reset_index(drop=True)
    families["benchmark_pos"] = [0, 1]

    with pytest.raises(AlignmentError, match="family ID order"):
        validate_alignment(corpus, embeddings, families)


def test_validate_alignment_rejects_noncontiguous_benchmark_positions():
    corpus, embeddings, families = _valid_inputs()
    families.loc[1, "benchmark_pos"] = 4

    with pytest.raises(AlignmentError, match="benchmark_pos"):
        validate_alignment(corpus, embeddings, families)
