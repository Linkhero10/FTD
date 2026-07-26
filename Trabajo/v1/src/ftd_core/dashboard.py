from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    frame = pd.read_csv(path)
    return frame.where(pd.notna(frame), None).to_dict("records")


def load_dashboard_data(workspace: Path, project_root: Path) -> dict[str, Any]:
    selected = workspace / "outputs" / "selected"
    metrics = json.loads((selected / "metrics.json").read_text(encoding="utf-8"))
    manifest = json.loads((selected / "manifest.json").read_text(encoding="utf-8"))
    assignments = pd.read_csv(selected / "assignments.csv", dtype={"id": str})
    summaries = pd.read_csv(selected / "trajectory_summaries.csv")
    links = pd.read_csv(selected / "links.csv", dtype={"source_id": str, "target_id": str})
    corpus = pd.read_csv(
        project_root
        / "01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/06_base_actual_fusionada_3742_incluidas.csv",
        low_memory=False,
        dtype={"id": str},
    )
    document_columns = [column for column in ["id", "titulo", "fuente", "fecha_iso", "fecha_publicacion"] if column in corpus]
    documents = assignments.merge(corpus[document_columns], on="id", how="left")
    trajectory_docs: dict[str, list[dict[str, Any]]] = {}
    for trajectory_id, group in documents[documents["status"].eq("assigned")].groupby("trajectory_id"):
        ordered = group.sort_values(["fecha_iso", "fecha_publicacion"], na_position="last")
        trajectory_docs[str(trajectory_id)] = ordered.head(12).where(pd.notna(ordered), None).to_dict("records")

    summaries = summaries.where(pd.notna(summaries), None)
    trajectories = []
    for row in summaries.to_dict("records"):
        row["sample_documents"] = trajectory_docs.get(str(row["trajectory_id"]), [])
        trajectories.append(row)

    trajectory_by_id = assignments.set_index("id")["trajectory_id"].to_dict()
    links["trajectory_id"] = links["source_id"].map(trajectory_by_id)
    link_records = (
        links[links["trajectory_id"].notna()]
        .sort_values("score", ascending=False)
        .groupby("trajectory_id", group_keys=False)
        .head(12)
        .where(pd.notna(links), None)
        .to_dict("records")
    )
    input_files = manifest.get("input_audit", {}).get("files", {})
    experiment_rows = _records(workspace / "outputs" / "experiment_matrix.csv")
    experiment_rows.append(
        {
            "run": "selected_edge_0p58",
            "coverage": metrics.get("coverage"),
            "trajectories": metrics.get("trajectories"),
            "cohesion": metrics.get("cohesion"),
            "margin": metrics.get("margin"),
            "runtime_seconds": manifest.get("runtime_seconds"),
        }
    )
    edge_tag = str(manifest.get("config", {}).get("minimum_edge_score", 0.58)).replace(".", "p")
    return {
        "metrics": metrics,
        "provenance": {
            "status": manifest.get("evidence_status", "exploratory_ai_generated"),
            "corpus_sha256": input_files.get("corpus", {}).get("sha256", "not_recorded"),
            "embeddings_sha256": input_files.get("embeddings", {}).get("sha256", "not_recorded"),
            "runtime_seconds": manifest.get("runtime_seconds"),
            "model": manifest.get("model", "FTD-Core"),
        },
        "experiments": experiment_rows,
        "thresholds": _records(workspace / "outputs" / "threshold_sweep.csv"),
        "stability": _records(
            workspace / "outputs" / f"perturbations_edge_{edge_tag}" / "stability_pairs.csv"
        ),
        "trajectories": trajectories,
        "links": link_records,
    }


def render_dashboard(data: dict[str, Any]) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" href="data:,">
  <title>FTD-Core | Auditoria de trayectorias</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f3f5f4;
      --surface: #ffffff;
      --ink: #17202a;
      --muted: #5f6b73;
      --border: #ccd3d0;
      --primary: #145a64;
      --accent: #b95632;
      --gold: #8a6a12;
      --error: #a33a3a;
      --focus: #1967a3;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; background: var(--bg); color: var(--ink); font-family: Inter, "Segoe UI", Arial, sans-serif; letter-spacing: 0; }}
    header {{ background: var(--surface); border-bottom: 1px solid var(--border); padding: 18px clamp(16px, 4vw, 48px); display: flex; gap: 24px; justify-content: space-between; align-items: end; flex-wrap: wrap; }}
    h1 {{ margin: 0; font: 700 30px/1.1 Georgia, serif; letter-spacing: 0; }}
    h2 {{ margin: 0 0 12px; font-size: 18px; letter-spacing: 0; }}
    h3 {{ margin: 0 0 8px; font-size: 15px; letter-spacing: 0; }}
    p {{ line-height: 1.5; }}
    .eyebrow {{ margin: 0 0 4px; color: var(--primary); font-size: 12px; font-weight: 700; text-transform: uppercase; }}
    .status {{ max-width: 620px; color: var(--muted); font-size: 13px; }}
    main {{ max-width: 1500px; margin: 0 auto; }}
    section {{ padding: 24px clamp(16px, 4vw, 48px); border-bottom: 1px solid var(--border); }}
    .metric-strip {{ display: grid; grid-template-columns: repeat(6, minmax(120px, 1fr)); background: var(--surface); }}
    .metric {{ padding: 18px; border-right: 1px solid var(--border); min-width: 0; }}
    .metric:last-child {{ border-right: 0; }}
    .metric strong {{ display: block; font-size: 24px; font-variant-numeric: tabular-nums; white-space: nowrap; }}
    .metric span {{ color: var(--muted); font-size: 12px; }}
    .grid {{ display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(320px, .75fr); gap: 24px; }}
    .grid > * {{ min-width: 0; }}
    .panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 16px; min-width: 0; }}
    .note {{ border-left: 4px solid var(--gold); padding: 10px 12px; background: #fffdf5; font-size: 13px; color: #59470f; }}
    .error {{ color: var(--error); }}
    .table-wrap {{ overflow: auto; max-width: 100%; border: 1px solid var(--border); background: var(--surface); }}
    table {{ width: 100%; border-collapse: collapse; font-size: 12px; font-variant-numeric: tabular-nums; }}
    th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: right; white-space: nowrap; }}
    th:first-child, td:first-child {{ text-align: left; position: sticky; left: 0; background: var(--surface); }}
    th {{ color: var(--muted); font-weight: 700; }}
    select {{ width: 100%; min-height: 42px; border: 1px solid var(--border); border-radius: 4px; background: var(--surface); color: var(--ink); padding: 8px; }}
    select:focus-visible, button:focus-visible, a:focus-visible {{ outline: 3px solid var(--focus); outline-offset: 2px; }}
    .trajectory-layout {{ display: grid; grid-template-columns: 300px minmax(0, 1fr); gap: 20px; }}
    .trajectory-meta {{ display: grid; grid-template-columns: repeat(4, minmax(100px, 1fr)); gap: 8px; margin: 14px 0; }}
    .trajectory-meta div {{ border-top: 3px solid var(--primary); padding-top: 8px; }}
    .trajectory-meta strong {{ display: block; font-size: 18px; font-variant-numeric: tabular-nums; }}
    .tokens {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 16px; }}
    .token {{ border: 1px solid var(--border); border-radius: 3px; padding: 4px 6px; font-size: 11px; background: #f8faf9; }}
    .timeline {{ border-left: 2px solid var(--primary); margin-left: 8px; padding-left: 16px; }}
    .doc {{ position: relative; padding: 0 0 14px; }}
    .doc::before {{ content: ""; position: absolute; width: 8px; height: 8px; border-radius: 50%; background: var(--accent); left: -21px; top: 5px; }}
    .doc time {{ color: var(--muted); font-size: 11px; }}
    .doc p {{ margin: 3px 0; font-size: 13px; }}
    .bar-row {{ display: grid; grid-template-columns: 145px minmax(100px, 1fr) 52px; gap: 8px; align-items: center; margin: 7px 0; font-size: 11px; }}
    .bar-track {{ height: 10px; background: #e4e9e7; }}
    .bar-fill {{ height: 100%; background: var(--primary); }}
    .provenance {{ overflow-wrap: anywhere; font-family: ui-monospace, Consolas, monospace; font-size: 11px; }}
    footer {{ padding: 18px clamp(16px, 4vw, 48px); color: var(--muted); font-size: 11px; }}
    @media (max-width: 900px) {{
      .metric-strip {{ grid-template-columns: repeat(2, 1fr); }}
      .grid, .trajectory-layout {{ grid-template-columns: 1fr; }}
      .trajectory-meta {{ grid-template-columns: repeat(2, 1fr); }}
    }}
  </style>
</head>
<body>
  <header>
    <div><p class="eyebrow">Instrumento de auditoria</p><h1>FTD-Core</h1></div>
    <div class="status"><strong>Estado exploratorio.</strong> Las trayectorias son agrupaciones candidatas, no conflictos socialmente validados. Cobertura, abstencion y errores deben leerse juntos.</div>
  </header>
  <main>
    <div class="metric-strip" id="metrics" aria-label="Metricas principales"></div>
    <section>
      <div class="grid">
        <div><h2>Matriz experimental</h2><p>Pregunta: que agrega cada canal bajo el mismo universo de 3.742 documentos.</p><div class="table-wrap" id="experiment-table"></div></div>
        <aside class="panel"><h2>Incertidumbre</h2><div class="note">La seleccion usa diagnosticos automaticos. Falta revision humana ciega de identidad, mezcla, fragmentacion y utilidad temporal.</div><div id="stability-bars"></div></aside>
      </div>
    </section>
    <section>
      <h2>Explorador de trayectorias</h2>
      <div class="trajectory-layout">
        <div class="panel"><label for="trajectory-select"><strong>Trayectoria candidata</strong></label><select id="trajectory-select"></select><div id="trajectory-summary"></div></div>
        <div class="panel" id="trajectory-detail" aria-live="polite"></div>
      </div>
    </section>
    <section>
      <div class="grid">
        <div><h2>Evidencia de enlace</h2><p>Componentes observables de los enlaces con mayor puntuacion en la trayectoria seleccionada.</p><div class="table-wrap" id="link-table"></div></div>
        <aside class="panel"><h2>Proveniencia</h2><div class="provenance" id="provenance"></div></aside>
      </div>
    </section>
  </main>
  <footer>FTD-Core | Salida aislada de competencia | Sin modificacion del Atlas canonico</footer>
  <script id="ftd-data" type="application/json">{payload}</script>
  <script>
    const data = JSON.parse(document.getElementById('ftd-data').textContent);
    const fmt = (value, digits=3) => value === null || value === undefined || Number.isNaN(Number(value)) ? 'NA' : Number(value).toFixed(digits);
    const pct = value => value === null || value === undefined ? 'NA' : `${{(Number(value)*100).toFixed(1)}}%`;
    const parseList = value => {{ if (Array.isArray(value)) return value; if (!value) return []; try {{ return JSON.parse(value); }} catch {{ return []; }} }};
    const metrics = data.metrics || {{}};
    const metricDefs = [
      ['Documentos', metrics.documents, 0], ['Cobertura', pct(metrics.coverage)], ['Abstencion', metrics.abstained, 0],
      ['Trayectorias', metrics.trajectories, 0], ['Cohesion', fmt(metrics.cohesion)], ['Margen', fmt(metrics.margin)]
    ];
    document.getElementById('metrics').innerHTML = metricDefs.map(([label,value,digits]) => `<div class="metric"><strong>${{typeof value === 'number' ? value.toFixed(digits ?? 3) : value}}</strong><span>${{label}}</span></div>`).join('');

    const experimentRows = data.experiments || [];
    document.getElementById('experiment-table').innerHTML = experimentRows.length ? `<table><thead><tr><th>Corrida</th><th>Cobertura</th><th>Trayectorias</th><th>Cohesion</th><th>Margen</th><th>Tiempo s</th></tr></thead><tbody>${{experimentRows.map(row => `<tr><td>${{row.run}}</td><td>${{pct(row.coverage)}}</td><td>${{row.trajectories}}</td><td>${{fmt(row.cohesion)}}</td><td>${{fmt(row.margin)}}</td><td>${{fmt(row.runtime_seconds,1)}}</td></tr>`).join('')}}</tbody></table>` : '<p class="error">Sin matriz experimental.</p>';

    const stability = data.stability || [];
    const ariValues = stability.map(row => Number(row.ari)).filter(Number.isFinite);
    const stabilityStats = ariValues.length ? [Math.min(...ariValues), ariValues.reduce((a,b)=>a+b,0)/ariValues.length, Math.max(...ariValues)] : [];
    document.getElementById('stability-bars').innerHTML = stabilityStats.length ? ['Min ARI','Media ARI','Max ARI'].map((label,index) => `<div class="bar-row"><span>${{label}}</span><div class="bar-track"><div class="bar-fill" style="width:${{Math.max(0,Math.min(100,stabilityStats[index]*100))}}%"></div></div><strong>${{fmt(stabilityStats[index])}}</strong></div>`).join('') : '<p>Sin perturbaciones.</p>';

    const trajectories = data.trajectories || [];
    const select = document.getElementById('trajectory-select');
    select.innerHTML = trajectories.map(row => `<option value="${{row.trajectory_id}}">${{row.trajectory_id}} | ${{row.documents}} docs</option>`).join('');
    const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, char => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[char]));
    function renderTrajectory() {{
      const current = trajectories.find(row => String(row.trajectory_id) === select.value);
      if (!current) {{ document.getElementById('trajectory-detail').innerHTML = '<p>Sin trayectorias evaluables.</p>'; return; }}
      const terms = parseList(current.top_terms), places = parseList(current.top_places), named = parseList(current.top_named_phrases);
      document.getElementById('trajectory-summary').innerHTML = `<div class="trajectory-meta"><div><strong>${{current.documents}}</strong><span>documentos</span></div><div><strong>${{current.sources}}</strong><span>fuentes</span></div></div><h3>Lugares</h3><div class="tokens">${{places.slice(0,8).map(x=>`<span class="token">${{escapeHtml(x)}}</span>`).join('')}}</div>`;
      const docs = current.sample_documents || [];
      document.getElementById('trajectory-detail').innerHTML = `<h3>${{escapeHtml(current.trajectory_id)}} | ${{escapeHtml(current.start_date)}} a ${{escapeHtml(current.end_date)}}</h3><div class="tokens">${{terms.slice(0,12).map(x=>`<span class="token">${{escapeHtml(x)}}</span>`).join('')}}</div><div class="timeline">${{docs.map(doc=>`<div class="doc"><time>${{escapeHtml(doc.fecha_iso || doc.fecha_publicacion || 'fecha no disponible')}}</time><p><strong>${{escapeHtml(doc.titulo || 'Sin titulo')}}</strong></p><time>${{escapeHtml(doc.fuente || 'fuente no disponible')}}</time></div>`).join('')}}</div>`;
      const selectedLinks = (data.links || []).filter(link => String(link.trajectory_id) === select.value);
      document.getElementById('link-table').innerHTML = selectedLinks.length ? `<table><thead><tr><th>Enlace</th><th>Score</th><th>Sem.</th><th>Entidad</th><th>Lugar</th><th>Lexico</th><th>Dias</th></tr></thead><tbody>${{selectedLinks.map(link=>`<tr><td>${{escapeHtml(link.source_id)}} -> ${{escapeHtml(link.target_id)}}</td><td>${{fmt(link.score)}}</td><td>${{fmt(link.semantic_similarity)}}</td><td>${{fmt(link.named_overlap)}}</td><td>${{fmt(link.place_overlap)}}</td><td>${{fmt(link.lexical_overlap)}}</td><td>${{link.gap_days}}</td></tr>`).join('')}}</tbody></table>` : '<p>Sin enlaces destacados para esta trayectoria.</p>';
    }}
    select.addEventListener('change', renderTrajectory);
    renderTrajectory();
    const provenance = data.provenance || {{}};
    document.getElementById('provenance').innerHTML = `<p><strong>Estado:</strong> ${{escapeHtml(provenance.status)}}</p><p><strong>Corpus SHA-256:</strong><br>${{escapeHtml(provenance.corpus_sha256)}}</p><p><strong>Embeddings SHA-256:</strong><br>${{escapeHtml(provenance.embeddings_sha256)}}</p><p><strong>Runtime:</strong> ${{fmt(provenance.runtime_seconds,1)}} s</p>`;
  </script>
</body>
</html>"""


def build_dashboard(workspace: Path, project_root: Path, output_path: Path) -> Path:
    data = load_dashboard_data(workspace, project_root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_dashboard(data), encoding="utf-8")
    return output_path
