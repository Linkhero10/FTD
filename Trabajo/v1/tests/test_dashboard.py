from __future__ import annotations

from ftd_core.dashboard import render_dashboard


def test_dashboard_exposes_provenance_uncertainty_and_core_views():
    html = render_dashboard(
        {
            "metrics": {"documents": 4, "coverage": 0.5, "trajectories": 2},
            "provenance": {"corpus_sha256": "abc123", "status": "exploratory"},
            "experiments": [{"run": "full", "coverage": 0.5}],
            "stability": [{"left": "a", "right": "b", "ari": 0.9, "nmi": 0.8}],
            "trajectories": [{"trajectory_id": "T0001", "documents": 2}],
            "links": [{"source_id": "a", "target_id": "b", "score": 0.8}],
        }
    )

    assert "FTD-Core" in html
    assert "Proveniencia" in html
    assert "Incertidumbre" in html
    assert "Matriz experimental" in html
    assert "Explorador de trayectorias" in html
    assert "abc123" in html
    assert 'id="trajectory-select"' in html


def test_dashboard_escapes_embedded_script_terminators():
    html = render_dashboard(
        {
            "metrics": {},
            "provenance": {},
            "experiments": [],
            "stability": [],
            "trajectories": [{"trajectory_id": "</script><script>alert(1)</script>"}],
            "links": [],
        }
    )

    assert "</script><script>alert(1)</script>" not in html
