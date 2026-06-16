from jinja2 import Template
from sqlalchemy import select
from ..models import ScanTask, Subdomain, Vulnerability

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>ReconForge Report - Scan {{ scan_id }}</title>
    <style>
        body { font-family: 'Courier New', monospace; background: #0a0a0a; color: #00ff00; }
        .container { max-width: 1200px; margin: 20px auto; padding: 20px; border: 1px solid #00ff00; }
        h1, h2 { color: #00ff00; border-bottom: 1px solid #00ff00; }
        .vuln-critical { color: #ff0000; }
        .vuln-high { color: #ff4500; }
        .vuln-medium { color: #ffa500; }
        .vuln-low { color: #ffff00; }
        .subdomain { padding: 5px; margin: 5px 0; background: #1a1a1a; }
        .alive { color: #00ff00; }
        .dead { color: #ff0000; }
        .secret { background: #2a2a2a; padding: 5px; border-left: 3px solid #00ff00; }
    </style>
</head>
<body>
<div class="container">
    <h1>ReconForge Scan Report</h1>
    <p><strong>Target:</strong> {{ target }}</p>
    <p><strong>Date:</strong> {{ date }}</p>
    <h2>Subdomains ({{ subdomains|length }})</h2>
    {% for s in subdomains %}
    <div class="subdomain">
        <span class="{% if s.is_alive %}alive{% else %}dead{% endif %}">
            {{ s.subdomain }}
        </span>
        {% if s.is_alive %}
            [{{ s.status_code }}] - {{ s.title }}
        {% endif %}
    </div>
    {% endfor %}
    <h2>Vulnerabilities</h2>
    {% for v in vulns %}
    <div class="vuln-{{ v.severity }}">
        <strong>{{ v.name }}</strong> ({{ v.severity }})<br>
        URL: {{ v.url }}<br>
        {{ v.description }}<br>
        {% if v.remediation %}Remediation: {{ v.remediation }}{% endif %}
        <hr>
    </div>
    {% endfor %}
</div>
</body>
</html>
"""

async def generate_html_report(scan_id, db):
    scan = await db.get(ScanTask, scan_id)
    sub_res = await db.execute(select(Subdomain).where(Subdomain.scan_id == scan_id))
    vuln_res = await db.execute(select(Vulnerability).where(Vulnerability.scan_id == scan_id))
    template = Template(HTML_TEMPLATE)
    return template.render(
        scan_id=scan_id,
        target=scan.target_domain,
        date=scan.created_at,
        subdomains=sub_res.scalars().all(),
        vulns=vuln_res.scalars().all()
    )