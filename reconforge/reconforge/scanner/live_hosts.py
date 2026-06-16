import asyncio
import subprocess
import json
import logging

logger = logging.getLogger(__name__)

async def check_live_hosts(subdomains):
    if not subdomains:
        return []
    input_data = "\n".join(subdomains)
    proc = await asyncio.create_subprocess_shell(
        f"httpx -silent -status-code -title -json",
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    stdout, _ = await proc.communicate(input_data.encode())
    results = []
    for line in stdout.splitlines():
        try:
            data = json.loads(line.decode())
            results.append({
                "subdomain": data.get("host"),
                "status_code": data.get("status_code"),
                "title": data.get("title", "")
            })
        except:
            continue
    logger.info(f"Found {len(results)} alive hosts")
    return results