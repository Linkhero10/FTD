from __future__ import annotations

import pandas as pd
import pytest

from ftd_hebra_benchmark.containment import trajectory_to_macrohilo


def test_directional_containment_matches_hand_calculation():
    ftd = pd.DataFrame(
        {
            "document_id": ["1", "2", "3", "4", "5", "6"],
            "strict_unit_id": ["T1", "T1", "T1", "T2", "T2", None],
            "assignment_status": [
                "assigned",
                "assigned",
                "assigned",
                "assigned",
                "assigned",
                "unassigned",
            ],
        }
    )
    hebra = pd.DataFrame(
        {
            "document_id": ["1", "2", "3", "4", "5", "6"],
            "macrohilo_id": ["H1", "H1", "H2", "H2", "H2", "H3"],
        }
    )

    result = trajectory_to_macrohilo(ftd, hebra)

    assert result["eligible_documents"] == 5
    assert result["weighted_purity"] == pytest.approx(4 / 5)
    assert result["unweighted_mean_purity"] == pytest.approx((2 / 3 + 1) / 2)
    assert result["trajectories_spanning_multiple_macrohilos"] == 1
    assert result["minority_documents"] == 1
    assert result["trajectories"]["T1"]["dominant_macrohilo"] == "H1"
    assert result["trajectories"]["T1"]["represented_macrohilos"] == 2

