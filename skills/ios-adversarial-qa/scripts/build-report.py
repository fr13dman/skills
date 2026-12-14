#!/usr/bin/env python3
"""Build an interactive HTML review page from a dogfood report.json file."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path


SEVERITIES = ("critical", "high", "medium", "low")


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def evidence_href(path: str) -> str:
    cleaned = path.replace("\\", "/").lstrip("./")
    if cleaned.startswith("dogfood-output/"):
        cleaned = cleaned[len("dogfood-output/") :]
    return cleaned


def resolve_evidence(report_dir: Path, path: str) -> Path:
    href = evidence_href(path)
    candidate = (report_dir / href).resolve()
    if report_dir.resolve() not in candidate.parents and candidate != report_dir.resolve():
        raise SystemExit(f"Evidence path escapes the report directory: {path}")
    return candidate


def collect_missing(report: dict, report_dir: Path) -> list[str]:
    missing: list[str] = []
    groups = []
    for phase in report.get("phases", []):
        groups.append(phase.get("evidence", []))
    for finding in report.get("findings", []):
        groups.append(finding.get("evidence", []))
    for group in groups:
        for item in group:
            if not resolve_evidence(report_dir, item).is_file():
                missing.append(item)
    return missing


def media_kind(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
        return "image"
    if suffix in {".mp4", ".mov", ".webm"}:
        return "video"
    return "file"


def render_evidence(paths: list[str], group: str) -> str:
    if not paths:
        return "<p class=\"muted\">No evidence file was attached.</p>"
    items = []
    for index, path in enumerate(paths):
        href = evidence_href(path)
        kind = media_kind(path)
        label = esc(Path(href).name)
        if kind == "image":
            items.append(
                "<button type=\"button\" class=\"thumb\" data-group=\""
                + esc(group)
                + "\" data-index=\""
                + str(index)
                + "\" data-src=\""
                + esc(href)
                + "\">"
                + f"<img src=\"{esc(href)}\" alt=\"{label}\">"
                + f"<span>{label}</span></button>"
            )
        elif kind == "video":
            items.append(
                f"<figure class=\"video\"><video controls src=\"{esc(href)}\"></video>"
                f"<figcaption>{label}</figcaption></figure>"
            )
        else:
            items.append(f"<a class=\"file\" href=\"{esc(href)}\">{label}</a>")
    return "<div class=\"evidence\">" + "".join(items) + "</div>"


def counts(findings: list[dict]) -> dict[str, int]:
    result = {severity: 0 for severity in SEVERITIES}
    for finding in findings:
        severity = str(finding.get("severity", "")).lower()
        if severity in result:
            result[severity] += 1
    return result


def render(report: dict) -> str:
    meta = report.get("meta", {})
    findings = report.get("findings", [])
    phases = report.get("phases", [])
    actions = report.get("actions", [])
    coverage = report.get("coverage", [])
    risks = report.get("residualRisks", [])
    severity_counts = counts(findings)
    categories = sorted({str(item.get("category", "")).lower() for item in findings if item.get("category")})
    devices = meta.get("devices", [])

    device_items = "".join(
        "<li>"
        + esc(device.get("role", "device"))
        + ": "
        + esc(device.get("name", ""))
        + ", OS "
        + esc(device.get("os", ""))
        + ", UDID "
        + esc(device.get("udid", ""))
        + ", session "
        + esc(device.get("session", ""))
        + "</li>"
        for device in devices
    )

    summary_cards = "".join(
        f"<button type=\"button\" class=\"stat\" data-severity=\"{severity}\">"
        f"<strong>{severity_counts[severity]}</strong><span>{severity}</span></button>"
        for severity in SEVERITIES
    )

    phase_options = "".join(
        f"<option value=\"{esc(phase.get('id', ''))}\">{esc(phase.get('name', ''))}</option>"
        for phase in phases
    )
    category_options = "".join(
        f"<option value=\"{esc(category)}\">{esc(category)}</option>" for category in categories
    )

    phase_for_finding: dict[str, list[str]] = {}
    for phase in phases:
        for finding_id in phase.get("findingIds", []):
            phase_for_finding.setdefault(str(finding_id), []).append(str(phase.get("id", "")))

    finding_cards = []
    for finding in findings:
        finding_id = str(finding.get("id", ""))
        severity = str(finding.get("severity", "")).lower()
        category = str(finding.get("category", "")).lower()
        phase_ids = " ".join(phase_for_finding.get(finding_id, []))
        search = " ".join(
            str(finding.get(key, ""))
            for key in ("id", "title", "screen", "expected", "actual", "category", "severity")
        )
        finding_cards.append(
            f"<article class=\"card finding\" id=\"{esc(finding_id)}\" data-severity=\"{esc(severity)}\" "
            f"data-category=\"{esc(category)}\" data-phases=\"{esc(phase_ids)}\" data-search=\"{esc(search.lower())}\">"
            f"<header><span class=\"pill {esc(severity)}\">{esc(severity)}</span>"
            f"<span class=\"pill\">{esc(category)}</span>"
            f"<h3>{esc(finding_id)} · {esc(finding.get('title', ''))}</h3></header>"
            f"<p><strong>Screen.</strong> {esc(finding.get('screen', ''))}</p>"
            f"<p><strong>Expected.</strong> {esc(finding.get('expected', ''))}</p>"
            f"<p><strong>Actual.</strong> {esc(finding.get('actual', ''))}</p>"
            f"<pre>{esc(finding.get('repro', ''))}</pre>"
            + (f"<p>{esc(finding.get('notes'))}</p>" if finding.get("notes") else "")
            + render_evidence(list(finding.get("evidence", [])), finding_id)
            + "</article>"
        )

    phase_cards = []
    for phase in phases:
        ids = ", ".join(str(item) for item in phase.get("findingIds", [])) or "None"
        phase_cards.append(
            f"<article class=\"card\" id=\"{esc(phase.get('id', ''))}\">"
            f"<h3>{esc(phase.get('name', ''))}</h3>"
            f"<p><strong>Status.</strong> {esc(phase.get('status', ''))}</p>"
            f"<p>{esc(phase.get('tested', ''))}</p>"
            f"<p><strong>Findings.</strong> {esc(ids)}</p>"
            + render_evidence(list(phase.get("evidence", [])), str(phase.get("id", "")))
            + "</article>"
        )

    action_cards = []
    for action in actions:
        links = " ".join(
            f"<a href=\"#{esc(finding_id)}\">{esc(finding_id)}</a>"
            for finding_id in action.get("findingIds", [])
        )
        action_cards.append(
            f"<article class=\"card\" id=\"{esc(action.get('id', ''))}\">"
            f"<h3>{esc(action.get('id', ''))} · {esc(action.get('title', ''))}</h3>"
            f"<p><strong>Priority.</strong> {esc(action.get('priority', ''))} · {esc(action.get('severity', ''))}</p>"
            f"<p><strong>Findings.</strong> {links or 'None'}</p>"
            f"<p><strong>Observed.</strong> {esc(action.get('observed', ''))}</p>"
            f"<p><strong>Instructions.</strong> {esc(action.get('instructions', ''))}</p>"
            f"<p><strong>Verification.</strong> {esc(action.get('verification', ''))}</p>"
            "</article>"
        )

    coverage_rows = "".join(
        "<tr>"
        f"<td>{esc(item.get('surface', ''))}</td>"
        f"<td>{esc(item.get('status', ''))}</td>"
        f"<td>{esc(item.get('notes', ''))}</td>"
        "</tr>"
        for item in coverage
    )
    risk_items = "".join(f"<li>{esc(item)}</li>" for item in risks) or "<li>None recorded.</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta.get("title", "iOS QA report"))}</title>
<style>
:root {{
  --bg: #f6f3ee;
  --ink: #1c1917;
  --muted: #57534e;
  --card: #fffdf9;
  --line: #e7e0d6;
  --accent: #9a3412;
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font: 16px/1.5 ui-sans-serif, system-ui, sans-serif;
  color: var(--ink);
  background: var(--bg);
}}
header.hero, main, nav {{
  width: min(1100px, calc(100% - 32px));
  margin: 0 auto;
}}
header.hero {{ padding: 32px 0 8px; }}
h1, h2, h3 {{ line-height: 1.2; }}
.muted, .meta {{ color: var(--muted); }}
nav {{
  position: sticky;
  top: 0;
  background: color-mix(in srgb, var(--bg) 92%, white);
  padding: 10px 0;
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  z-index: 2;
}}
nav a {{ color: var(--accent); }}
.stats, .toolbar, .evidence {{ display: flex; gap: 10px; flex-wrap: wrap; }}
.stat, .toolbar button, .thumb {{
  border: 1px solid var(--line);
  background: var(--card);
  border-radius: 12px;
  padding: 10px 12px;
  cursor: pointer;
}}
.stat strong {{ display: block; font-size: 1.4rem; }}
.stat[aria-pressed="true"] {{ outline: 2px solid var(--accent); }}
.toolbar {{ margin: 16px 0; align-items: end; }}
label {{ display: grid; gap: 4px; font-size: 0.9rem; }}
input, select {{
  min-height: 40px;
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 6px 10px;
  background: white;
}}
.card {{
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 16px;
  padding: 16px;
  margin: 12px 0;
}}
.card header {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
.card h3 {{ margin: 0; flex: 1 1 240px; }}
.pill {{
  border-radius: 999px;
  padding: 2px 8px;
  background: #efeae3;
  font-size: 0.8rem;
  text-transform: capitalize;
}}
.pill.critical {{ background: #fecaca; }}
.pill.high {{ background: #fed7aa; }}
.pill.medium {{ background: #fde68a; }}
.pill.low {{ background: #e7e5e4; }}
pre {{
  white-space: pre-wrap;
  background: #1c1917;
  color: #fafaf9;
  padding: 12px;
  border-radius: 10px;
  overflow: auto;
}}
.thumb {{ width: 180px; text-align: left; }}
.thumb img, .video video {{ width: 100%; height: 120px; object-fit: cover; border-radius: 8px; background: #eee; }}
.thumb span, figcaption {{ display: block; margin-top: 6px; font-size: 0.8rem; color: var(--muted); }}
table {{ width: 100%; border-collapse: collapse; background: var(--card); }}
th, td {{ border-bottom: 1px solid var(--line); text-align: left; padding: 8px; vertical-align: top; }}
dialog {{
  border: 0;
  border-radius: 16px;
  padding: 16px;
  width: min(960px, calc(100% - 24px));
}}
dialog img {{ width: 100%; max-height: 75vh; object-fit: contain; background: #111; }}
.dialog-bar {{ display: flex; justify-content: space-between; gap: 8px; margin-top: 10px; }}
.hidden {{ display: none; }}
@media print {{
  nav, .toolbar, dialog {{ display: none !important; }}
  .finding.hidden {{ display: block !important; }}
}}
</style>
</head>
<body>
<header class="hero">
  <p class="muted">Interactive review</p>
  <h1>{esc(meta.get("title", "iOS QA report"))}</h1>
  <p class="meta">{esc(meta.get("bundleId", ""))} · {esc(meta.get("branch", ""))} · {esc(meta.get("commit", ""))} · {esc(meta.get("date", ""))}</p>
  <p>{esc(meta.get("scope", ""))}</p>
  <p class="meta">Tool version {esc(meta.get("toolVersion", ""))}</p>
  <ul>{device_items}</ul>
</header>
<nav>
  <a href="#summary">Summary</a>
  <a href="#findings">Findings</a>
  <a href="#actions">Actions</a>
  <a href="#phases">Phases</a>
  <a href="#coverage">Coverage</a>
  <a href="#risks">Residual risks</a>
</nav>
<main>
  <section id="summary">
    <h2>Summary</h2>
    <div class="stats">{summary_cards}</div>
    <p id="visible-count">{len(findings)} findings</p>
  </section>
  <section id="findings">
    <h2>Findings</h2>
    <div class="toolbar">
      <label>Search <input id="search" type="search" placeholder="Screen, title, or text"></label>
      <label>Severity
        <select id="severity">
          <option value="">All</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </label>
      <label>Category
        <select id="category">
          <option value="">All</option>
          {category_options}
        </select>
      </label>
      <label>Phase
        <select id="phase">
          <option value="">All</option>
          {phase_options}
        </select>
      </label>
      <button type="button" id="reset">Reset filters</button>
    </div>
    {''.join(finding_cards) or '<p>No findings were recorded.</p>'}
  </section>
  <section id="actions">
    <h2>Recommended actions</h2>
    {''.join(action_cards) or '<p>No actions were recorded.</p>'}
  </section>
  <section id="phases">
    <h2>Phases</h2>
    {''.join(phase_cards) or '<p>No phases were recorded.</p>'}
  </section>
  <section id="coverage">
    <h2>Coverage</h2>
    <table>
      <thead><tr><th>Surface</th><th>Status</th><th>Notes</th></tr></thead>
      <tbody>{coverage_rows}</tbody>
    </table>
  </section>
  <section id="risks">
    <h2>Residual risks</h2>
    <ul>{risk_items}</ul>
  </section>
</main>
<dialog id="viewer">
  <img alt="">
  <div class="dialog-bar">
    <button type="button" id="prev">Previous</button>
    <button type="button" id="close">Close</button>
    <button type="button" id="next">Next</button>
  </div>
</dialog>
<script>
const findings = [...document.querySelectorAll(".finding")];
const search = document.querySelector("#search");
const severity = document.querySelector("#severity");
const category = document.querySelector("#category");
const phase = document.querySelector("#phase");
const visibleCount = document.querySelector("#visible-count");
const stats = [...document.querySelectorAll(".stat")];

function applyFilters() {{
  const query = (search.value || "").trim().toLowerCase();
  let shown = 0;
  for (const card of findings) {{
    const matchesQuery = !query || card.dataset.search.includes(query);
    const matchesSeverity = !severity.value || card.dataset.severity === severity.value;
    const matchesCategory = !category.value || card.dataset.category === category.value;
    const matchesPhase = !phase.value || card.dataset.phases.split(" ").includes(phase.value);
    const visible = matchesQuery && matchesSeverity && matchesCategory && matchesPhase;
    card.classList.toggle("hidden", !visible);
    if (visible) shown += 1;
  }}
  visibleCount.textContent = shown + " of " + findings.length + " findings";
  for (const button of stats) {{
    button.setAttribute("aria-pressed", button.dataset.severity === severity.value ? "true" : "false");
  }}
}}

search.addEventListener("input", applyFilters);
severity.addEventListener("change", applyFilters);
category.addEventListener("change", applyFilters);
phase.addEventListener("change", applyFilters);
document.querySelector("#reset").addEventListener("click", () => {{
  search.value = "";
  severity.value = "";
  category.value = "";
  phase.value = "";
  applyFilters();
}});
for (const button of stats) {{
  button.addEventListener("click", () => {{
    severity.value = severity.value === button.dataset.severity ? "" : button.dataset.severity;
    applyFilters();
    document.querySelector("#findings").scrollIntoView();
  }});
}}

const viewer = document.querySelector("#viewer");
const viewerImage = viewer.querySelector("img");
let gallery = [];
let galleryIndex = 0;

function showImage(index) {{
  if (!gallery.length) return;
  galleryIndex = (index + gallery.length) % gallery.length;
  const item = gallery[galleryIndex];
  viewerImage.src = item.dataset.src;
  viewerImage.alt = item.querySelector("img").alt;
}}

for (const thumb of document.querySelectorAll(".thumb")) {{
  thumb.addEventListener("click", () => {{
    gallery = [...document.querySelectorAll('.thumb[data-group="' + thumb.dataset.group + '"]')];
    showImage(Number(thumb.dataset.index));
    viewer.showModal();
  }});
}}
document.querySelector("#prev").addEventListener("click", () => showImage(galleryIndex - 1));
document.querySelector("#next").addEventListener("click", () => showImage(galleryIndex + 1));
document.querySelector("#close").addEventListener("click", () => viewer.close());
viewer.addEventListener("keydown", (event) => {{
  if (event.key === "ArrowLeft") showImage(galleryIndex - 1);
  if (event.key === "ArrowRight") showImage(galleryIndex + 1);
}});
document.addEventListener("keydown", (event) => {{
  if (event.key === "/" && document.activeElement !== search) {{
    event.preventDefault();
    search.focus();
  }}
}});
applyFilters();
</script>
</body>
</html>
"""


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: build-report.py <report.json> <report.html>")
    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    report = json.loads(source.read_text())
    missing = collect_missing(report, source.parent)
    if missing:
        raise SystemExit("Missing evidence files: " + ", ".join(missing))
    destination.write_text(render(report))
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
