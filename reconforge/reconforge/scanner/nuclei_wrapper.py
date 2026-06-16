import asyncio
import subprocess
import json
import tempfile
import os
import logging

logger = logging.getLogger(__name__)

async def run_nuclei(hosts):
    if not hosts:
        return []
    vulnerabilities = []
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        for h in hosts:
            f.write(f"https://{h}\n")
            f.write(f"http://{h}\n")
        target_file = f.name
    try:
        cmd = f"nuclei -l {target_file} -json -silent -severity low,medium,high,critical"
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        for line in stdout.splitlines():
            try:
                data = json.loads(line.decode())
                vuln = {
                    "url": data.get("host", ""),
                    "name": data.get("info", {}).get("name", ""),
                    "severity": data.get("info", {}).get("severity", "unknown"),
                    "description": data.get("info", {}).get("description", ""),
                    "remediation": data.get("info", {}).get("remediation", "")
                }
                vulnerabilities.append(vuln)
            except:
                continue
        logger.info(f"Nuclei found {len(vulnerabilities)} vulnerabilities")
    except Exception as e:
        logger.error(f"Nuclei failed: {e}")
    finally:
        try:
            os.unlink(target_file)
        except:
            pass
    return vulnerabilities