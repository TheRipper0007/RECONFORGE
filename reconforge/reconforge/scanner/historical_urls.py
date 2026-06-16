import asyncio
import subprocess
import json
import logging

logger = logging.getLogger(__name__)

async def get_historical_urls(domain):
    if not domain:
        return []
    urls = set()
    # gau
    try:
        cmd = f"gau --subs {domain} --json"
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
                    urls.add(data['url'])
            except:
                continue
    except Exception as e:
        logger.warning(f"gau failed: {e}")
    # waybackurls
    try:
        cmd = f"waybackurls {domain}"
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        for line in stdout.splitlines():
            url = line.decode().strip()
            if url:
                urls.add(url)
    except Exception as e:
        logger.warning(f"waybackurls failed: {e}")
    logger.info(f"Historical URLs found {len(urls)}")
    return list(urls)