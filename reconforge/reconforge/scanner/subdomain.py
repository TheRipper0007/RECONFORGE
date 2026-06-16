import asyncio
import subprocess
import json
import logging

logger = logging.getLogger(__name__)

async def run_cmd(cmd):
    proc = await asyncio.create_subprocess_shell(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, _ = await proc.communicate()
    return stdout.decode(errors='ignore')

async def enumerate_subdomains(domain):
    subdomains = set()

    # Subfinder
    out = await run_cmd(f"subfinder -d {domain} -silent")
    for line in out.splitlines():
        subdomains.add(line.strip())

    # Assetfinder
    out = await run_cmd(f"assetfinder --subs-only {domain}")
    for line in out.splitlines():
        subdomains.add(line.strip())

    # Amass (passive)
    out = await run_cmd(f"amass enum -passive -d {domain} -silent")
    for line in out.splitlines():
        subdomains.add(line.strip())

    # crt.sh
    crt_out = await run_cmd(f"curl -s 'https://crt.sh/?q=%25.{domain}&output=json'")
    try:
        data = json.loads(crt_out)
        for entry in data:
            name = entry.get('name_value', '')
            if name.endswith(f".{domain}"):
                subdomains.add(name.strip())
    except:
        pass

    logger.info(f"Found {len(subdomains)} subdomains for {domain}")
    return list(subdomains)