import csv
import tempfile
from sqlalchemy import select
from ..models import Subdomain, Vulnerability

async def export_to_csv(scan_id, db):
    sub_res = await db.execute(select(Subdomain).where(Subdomain.scan_id == scan_id))
    vuln_res = await db.execute(select(Vulnerability).where(Vulnerability.scan_id == scan_id))
    with tempfile.NamedTemporaryFile(mode='w', suffix=".csv", delete=False, newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Subdomains"])
        writer.writerow(["Subdomain", "Alive", "Status Code", "Title"])
        for s in sub_res.scalars():
            writer.writerow([s.subdomain, s.is_alive, s.status_code, s.title])
        writer.writerow([])
        writer.writerow(["Vulnerabilities"])
        writer.writerow(["URL", "Name", "Severity", "Description"])
        for v in vuln_res.scalars():
            writer.writerow([v.url, v.name, v.severity, v.description])
        return f.name