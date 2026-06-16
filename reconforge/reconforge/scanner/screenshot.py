import asyncio
import os
import logging
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)
SCREENSHOT_DIR = os.getenv("SCREENSHOT_DIR", "/app/screenshots")

async def take_screenshots(hosts, scan_id):
    if not hosts:
        return []
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    results = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
        )
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        for host in hosts:
            for protocol in ['https', 'http']:
                url = f"{protocol}://{host}"
                try:
                    page = await context.new_page()
                    await page.goto(url, timeout=15000, wait_until='networkidle')
                    await asyncio.sleep(1)
                    safe_host = host.replace('.', '_')
                    filename = f"scan_{scan_id}_{safe_host}.png"
                    filepath = os.path.join(SCREENSHOT_DIR, filename)
                    await page.screenshot(path=filepath, full_page=True)
                    await page.close()
                    results.append({
                        'host': host,
                        'url': url,
                        'screenshot_path': filepath,
                        'relative_path': f"/screenshots/{filename}"
                    })
                    logger.info(f"Screenshot saved: {filepath}")
                    break
                except Exception as e:
                    logger.warning(f"Screenshot failed for {url}: {e}")
                    continue
        await browser.close()
    return results