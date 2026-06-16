import asyncio
import subprocess
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

async def scan_ports(hosts: List[str]) -> Dict[str, List[int]]:
    if not hosts:
        return {}
    results = {}
    for host in hosts:
        try:
            cmd = f"nmap -T4 -F {host} -oG -"
            proc = await asyncio.create_subprocess_shell(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            stdout, _ = await proc.communicate()
            output = stdout.decode(errors='ignore')
            open_ports = []
            for line in output.splitlines():
                if "/open/" in line:
                    parts = line.split("Ports:")[1].split(",")
                    for p in parts:
                        if "/open/" in p:
                            port = p.strip().split("/")[0]
                            open_ports.append(int(port))
            results[host] = open_ports
            logger.info(f"Port scan for {host}: {len(open_ports)} open ports")
        except Exception as e:
            logger.error(f"Port scan failed for {host}: {e}")
            results[host] = []
    return results