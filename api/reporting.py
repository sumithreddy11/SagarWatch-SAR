"""Reproducible Markdown and HTML scientific report generator."""

import html
from pathlib import Path

from api.store import AnalysisRunRecord


def generate_markdown_report(record: AnalysisRunRecord) -> str:
    """Render an analysis run record as a structured Markdown scientific report."""

    banner = (
        "> **NOTE**: Generated from a **synthetic software verification** scene. "
        "Do NOT cite these values as real satellite research accuracy.\n\n"
        if record.is_synthetic
        else ""
    )

    lines = [
        f"# SagarWatch-SAR Analysis Report — `{record.run_id}`",
        "",
    ]
    if banner:
        lines.extend([banner.rstrip(), ""])
    lines.extend(
        [
            f"- **Created (UTC)**: `{record.created_at}`",
            f"- **Mode**: `{record.mode}`",
            f"- **Synthetic verification data**: `{record.is_synthetic}`",
            "",
            "## Summary Measurements",
            "",
            "| Metric | Value |",
            "|---|---|",
        ]
    )
    for key, value in record.summary.items():
        lines.append(f"| `{key}` | `{value}` |")

    if record.metrics:
        lines.extend(
            [
                "",
                "## Evaluation Metrics",
                "",
                "| Metric | Value |",
                "|---|---|",
            ]
        )
        for key, value in record.metrics.items():
            lines.append(f"| `{key}` | `{value}` |")

    if record.artifacts:
        lines.extend(["", "## Generated Artifacts", ""])
        for artifact in record.artifacts:
            lines.append(f"- `{artifact}`")

    if record.limitations:
        lines.extend(["", "## Known Limitations", ""])
        for note in record.limitations:
            lines.append(f"- {note}")

    lines.append("")
    return "\n".join(lines)


def generate_html_report(
    record: AnalysisRunRecord,
    *,
    image_rel_paths: list[str] | None = None,
) -> str:
    """Render a clean, standalone HTML environmental dashboard report."""

    badge_color = "#b45309" if record.is_synthetic else "#0f766e"
    badge_text = (
        "SYNTHETIC SOFTWARE VERIFICATION"
        if record.is_synthetic
        else "ENVIRONMENTAL ANALYSIS RUN"
    )

    def _rows(mapping: dict) -> str:
        return "\n".join(
            f"<tr><td><code>{html.escape(str(k))}</code></td>"
            f"<td><code>{html.escape(str(v))}</code></td></tr>"
            for k, v in mapping.items()
        )

    images_html = ""
    if image_rel_paths:
        cards = "\n".join(
            f'<figure><img src="{html.escape(p)}" alt="{html.escape(p)}" />'
            f'<figcaption>{html.escape(p)}</figcaption></figure>'
            for p in image_rel_paths
        )
        images_html = f"<section><h2>Visualizations</h2><div class='grid'>{cards}</div></section>"

    limitations_html = "".join(
        f"<li>{html.escape(note)}</li>" for note in record.limitations
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SagarWatch-SAR — {html.escape(record.run_id)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 2rem auto; max-width: 1000px; padding: 0 1rem; color: #0f172a; background: #f8fafc; }}
    header {{ display: flex; justify-content: space-between; align-items: center; gap: 1rem; border-bottom: 2px solid #cbd5e1; padding-bottom: 1rem; }}
    .badge {{ background: {badge_color}; color: #fff; padding: 0.3rem 0.65rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; letter-spacing: 0.03em; }}
    section {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1.25rem; margin-top: 1.25rem; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; }}
    th, td {{ text-align: left; padding: 0.5rem 0.6rem; border-bottom: 1px solid #e2e8f0; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem; }}
    figure {{ margin: 0; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.5rem; background: #fff; }}
    img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
    figcaption {{ font-size: 0.8rem; color: #475569; margin-top: 0.4rem; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>SagarWatch-SAR Report</h1>
      <p>Run ID: <code>{html.escape(record.run_id)}</code> &middot; Created: <code>{html.escape(record.created_at)}</code></p>
    </div>
    <span class="badge">{badge_text}</span>
  </header>
  <section>
    <h2>Summary Measurements</h2>
    <table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>{_rows(record.summary)}</tbody></table>
  </section>
  <section>
    <h2>Evaluation Metrics</h2>
    <table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>{_rows(record.metrics)}</tbody></table>
  </section>
  {images_html}
  <section>
    <h2>Known Limitations</h2>
    <ul>{limitations_html}</ul>
  </section>
</body>
</html>
"""


def write_reports(
    record: AnalysisRunRecord,
    output_dir: str | Path,
    *,
    image_rel_paths: list[str] | None = None,
) -> tuple[Path, Path]:
    """Write Markdown and HTML scientific reports to output_dir."""

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    md_path = out / f"{record.run_id}_report.md"
    html_path = out / f"{record.run_id}_report.html"
    md_path.write_text(generate_markdown_report(record), encoding="utf-8")
    html_path.write_text(
        generate_html_report(record, image_rel_paths=image_rel_paths),
        encoding="utf-8",
    )
    return md_path, html_path
