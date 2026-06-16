import asyncio
import logging
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.sql import func
from ..models import ScanTask, Subdomain, Vulnerability
from .subdomain import enumerate_subdomains
from .live_hosts import check_live_hosts
from .port_scan import scan_ports
from .vuln_checks import run_custom_checks
from .nuclei_wrapper import run_nuclei
from .content_discovery import discover_content
from .historical_urls import get_historical_urls
from .js_analysis import analyze_js_files
from .screenshot import take_screenshots

logger = logging.getLogger(__name__)

async def run_full_scan(scan_id: int, domain: str, db: AsyncSession):
    try:
        task = await db.get(ScanTask, scan_id)
        task.status = "running"
        await db.commit()

        # 1. Subdomains
        subdomains = await enumerate_subdomains(domain)
        for sub in subdomains:
            db.add(Subdomain(scan_id=scan_id, subdomain=sub, is_alive=False))
        await db.commit()
        logger.info(f"Step 1 done: {len(subdomains)} subdomains")

        # 2. Live hosts
        alive_hosts = await check_live_hosts(subdomains)
        for host in alive_hosts:
            sub_record = await db.execute(select(Subdomain).where(Subdomain.scan_id==scan_id, Subdomain.subdomain==host["subdomain"]))
            sub = sub_record.scalar_one_or_none()
            if sub:
                sub.is_alive = True
                sub.status_code = host.get("status_code")
                sub.title = host.get("title", "")
        await db.commit()
        alive_domains = [h["subdomain"] for h in alive_hosts]
        logger.info(f"Step 2 done: {len(alive_domains)} alive hosts")

        # 3. Port scan
        try:
            open_ports = await scan_ports(alive_domains)
            task.results = task.results or {}
            task.results["port_scan"] = open_ports
        except Exception as e:
            logger.warning(f"Port scan failed: {e}")
            task.results = task.results or {}
            task.results["port_scan"] = {}
        await db.commit()

        # 4. Nuclei
        try:
            nuclei_vulns = await run_nuclei(alive_domains)
            for vuln in nuclei_vulns:
                db.add(Vulnerability(scan_id=scan_id, **vuln))
        except Exception as e:
            logger.warning(f"Nuclei failed: {e}")
        await db.commit()

        # 5. Custom checks
        try:
            custom_vulns = await run_custom_checks(alive_domains)
            for vuln in custom_vulns:
                db.add(Vulnerability(scan_id=scan_id, **vuln))
        except Exception as e:
            logger.warning(f"Custom checks failed: {e}")
        await db.commit()

        # 6. Content discovery
        try:
            discovered_urls = await discover_content(alive_domains)
            task.results["discovered_urls"] = discovered_urls[:1000]
        except Exception as e:
            logger.warning(f"Content discovery failed: {e}")
            task.results["discovered_urls"] = []
        await db.commit()

        # 7. Historical URLs
        try:
            historical = await get_historical_urls(domain)
            task.results["historical_urls"] = historical[:1000]
        except Exception as e:
            logger.warning(f"Historical URLs failed: {e}")
            task.results["historical_urls"] = []
        await db.commit()

        # 8. JS analysis
        try:
            all_urls = task.results.get("discovered_urls", []) + task.results.get("historical_urls", [])
            js_secrets = await analyze_js_files(all_urls)
            task.results["js_secrets"] = js_secrets
        except Exception as e:
            logger.warning(f"JS analysis failed: {e}")
            task.results["js_secrets"] = []
        await db.commit()

        # 9. Screenshots
        try:
            screenshot_results = await take_screenshots(alive_domains, scan_id)
            task.results["screenshots"] = screenshot_results
        except Exception as e:
            logger.warning(f"Screenshots failed: {e}")
            task.results["screenshots"] = []
        await db.commit()

        # Mark as completed
        task.status = "completed"
        task.completed_at = func.now()
        await db.commit()
        logger.info(f"Scan {scan_id} completed successfully")

    except Exception as e:
        logger.exception(f"Scan {scan_id} failed at orchestrator level")
        task = await db.get(ScanTask, scan_id)
        task.status = "failed"
        task.error_message = str(e)
        await db.commit()