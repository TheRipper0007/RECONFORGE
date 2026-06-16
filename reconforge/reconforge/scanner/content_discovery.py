import asyncio
import subprocess
import json
import logging

logger = logging.getLogger(__name__)

async def discover_content(hosts):
    if not hosts:
        return []
    all_urls = set()
    for host in hosts:
        for protocol in ['https', 'http']:
            url = f"{protocol}://{host}"
            try:
                cmd = f"katana -u {url} -silent -json -d 3 -c 50"
                proc = await asyncio.create_subprocess_shell(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                stdout, _ = await proc.communicate()
                for line in stdout.splitlines():
                    try:
                        data = json.loads(line.decode())
                        if 'url' in data:
                            all_urls.add(data['url'])
                    except:
                        continue
                break
            except Exception as e:
                logger.warning(f"Katana failed for {url}: {e}")
                continue
    logger.info(f"Content discovery found {len(all_urls)} URLs")
    return list(all_urls)