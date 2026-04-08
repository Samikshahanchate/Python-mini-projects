"""HTML report generator for TIE Analyzer."""

from jinja2 import Template
from datetime import datetime

HTML_TEMPLATE = Template("""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TIE Analyzer Report</title>
<style>
  :root { --primary: #0078d4; --danger: #d13438; --success: #107c10; --warn: #ffaa44; --bg: #f5f5f5; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: var(--bg); color: #333; padding: 2rem; }
  h1 { color: var(--primary); margin-bottom: 0.5rem; }
  .subtitle { color: #666; margin-bottom: 2rem; }
  .summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
  .card { background: #fff; border-radius: 8px; padding: 1.5rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
  .card .label { font-size: 0.85rem; color: #666; text-transform: uppercase; letter-spacing: 0.05em; }
  .card .value { font-size: 2rem; font-weight: 700; margin-top: 0.25rem; }
  .card .value.swe { color: var(--primary); }
  .card .value.support { color: var(--warn); }
  .card .value.total { color: var(--danger); }
  .bar-container { background: #e0e0e0; border-radius: 4px; height: 24px; display: flex; overflow: hidden; margin-bottom: 2rem; }
  .bar-swe { background: var(--primary); height: 100%; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 0.8rem; font-weight: 600; }
  .bar-support { background: var(--warn); height: 100%; display: flex; align-items: center; justify-content: center; color: #333; font-size: 0.8rem; font-weight: 600; }
  table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 2rem; }
  th { background: var(--primary); color: #fff; padding: 0.75rem 1rem; text-align: left; font-weight: 600; }
  td { padding: 0.75rem 1rem; border-bottom: 1px solid #eee; }
  tr:hover td { background: #f0f6ff; }
  .sev-1 { color: var(--danger); font-weight: 700; }
  .sev-2 { color: var(--warn); font-weight: 600; }
  .sev-3 { color: #666; }
  .status-active { color: var(--danger); }
  .status-mitigated { color: var(--warn); }
  .status-resolved { color: var(--success); }
  .footer { text-align: center; color: #999; font-size: 0.85rem; margin-top: 2rem; }
</style>
</head>
<body>
<h1>🔍 TIE Analyzer Report</h1>
<p class="subtitle">Top {{ summary.total_incidents }} High TIE Incidents — Teams {{ team_ids }} — Generated {{ generated_at }}</p>

<div class="summary-grid">
  <div class="card">
    <div class="label">Total Incidents</div>
    <div class="value total">{{ summary.total_incidents }}</div>
  </div>
  <div class="card">
    <div class="label">Total TIE</div>
    <div class="value total">{{ summary.total_tie_hours }} hrs</div>
  </div>
  <div class="card">
    <div class="label">SWE Time</div>
    <div class="value swe">{{ summary.total_swe_hours }} hrs ({{ summary.swe_pct }}%)</div>
  </div>
  <div class="card">
    <div class="label">Support Time</div>
    <div class="value support">{{ summary.total_support_hours }} hrs ({{ summary.support_pct }}%)</div>
  </div>
</div>

<div class="bar-container">
  <div class="bar-swe" style="width: {{ summary.swe_pct }}%">SWE {{ summary.swe_pct }}%</div>
  <div class="bar-support" style="width: {{ summary.support_pct }}%">Support {{ summary.support_pct }}%</div>
</div>

<h2 style="margin-bottom:1rem;">Incident Details</h2>
<table>
<thead>
  <tr>
    <th>ID</th>
    <th>Title</th>
    <th>Sev</th>
    <th>Service</th>
    <th>Status</th>
    <th>Total TIE</th>
    <th>SWE hrs</th>
    <th>Support hrs</th>
    <th>Entries</th>
  </tr>
</thead>
<tbody>
{% for inc in incidents %}
  <tr>
    <td>{{ inc.incident_id }}</td>
    <td>{{ inc.title }}</td>
    <td class="sev-{{ inc.severity }}">Sev {{ inc.severity }}</td>
    <td>{{ inc.service }}</td>
    <td class="status-{{ inc.status|lower }}">{{ inc.status }}</td>
    <td><strong>{{ inc.total_tie_hours }}</strong></td>
    <td>{{ inc.swe_hours }}</td>
    <td>{{ inc.support_hours }}</td>
    <td>{{ inc.entry_count }}</td>
  </tr>
{% endfor %}
</tbody>
</table>

<h2 style="margin-bottom:1rem;">Summary</h2>
<div class="card" style="margin-bottom:2rem;">
  <p>Across <strong>{{ summary.total_incidents }}</strong> high-TIE incidents, the total Time in Engineering was
     <strong>{{ summary.total_tie_hours }} hours</strong>.</p>
  <ul style="margin-top:0.75rem; padding-left:1.5rem;">
    <li><strong>SWE engineers</strong> spent {{ summary.total_swe_hours }} hours ({{ summary.swe_pct }}%) on investigation, root-cause analysis, and fixes.</li>
    <li><strong>Support engineers</strong> spent {{ summary.total_support_hours }} hours ({{ summary.support_pct }}%) on customer communication, log collection, and escalation.</li>
  </ul>
  <p style="margin-top:0.75rem; color:#666;">
    Discussion entries from automated systems (CN=) and gaustav were excluded from the analysis.
  </p>
</div>

<div class="footer">TIE Analyzer — agency-cli-project — {{ generated_at }}</div>
</body>
</html>
""")


def generate_html_report(analysis: dict, team_ids: list[int], output_path: str = "tie_report.html") -> str:
    """Render the HTML report and write it to disk."""
    html = HTML_TEMPLATE.render(
        summary=analysis["summary"],
        incidents=analysis["incidents"],
        team_ids=", ".join(str(t) for t in team_ids),
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path
