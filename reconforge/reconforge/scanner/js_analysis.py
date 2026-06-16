import aiohttp
import re
import asyncio
import logging

logger = logging.getLogger(__name__)

SECRET_PATTERNS = {
    "AWS Key": r"AKIA[0-9A-Z]{16}",
    "JWT": r"eyJ[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*",
    "API Key": r"['\"]([a-f0-9]{32}|[A-Za-z0-9]{20,40})['\"]",
    "Slack Token": r"xox[baprs]-[0-9a-zA-Z]{10,48}",
    "GitHub Token": r"gh[psu]_[0-9a-zA-Z]{36}"
}

async def fetch_js(url, session):
    try:
        async with session.get(url, timeout=10, ssl=False) as resp:
            if resp.status == 200 and 'javascript' in resp.headers.get('Content-Type', ''):
                return await resp.text()
    except:
        pass
    return ""

async def analyze_js_files(urls):
    js_urls = [u for u in urls if u.endswith('.js') or '/js/' in u]
    secrets_found = []
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_js(js, session) for js in js_urls[:50]]
        js_contents = await asyncio.gather(*tasks)
        for url, content in zip(js_urls[:50], js_contents):
            for name, pattern in SECRET_PATTERNS.items():
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    secrets_found.append({
                        "url": url,
                        "type": name,
                        "matches": matches[:3]
                    })
    logger.info(f"JS analysis found {len(secrets_found)} secrets")
    return secrets_found