import aiohttp
import asyncio
import logging

logger = logging.getLogger(__name__)

async def check_security_headers(url, session):
    headers_to_check = [
        "X-Frame-Options", "X-Content-Type-Options", "Strict-Transport-Security",
        "Content-Security-Policy", "Referrer-Policy"
    ]
    try:
        async with session.get(url, timeout=10, ssl=False) as resp:
            headers = resp.headers
            missing = [h for h in headers_to_check if h not in headers]
            if missing:
                return {
                    "url": url,
                    "name": "Missing Security Headers",
                    "severity": "low",
                    "description": f"Headers missing: {', '.join(missing)}",
                    "remediation": "Add appropriate security headers."
                }
    except:
        pass
    return None

async def check_cors_misconfig(url, session):
    try:
        async with session.options(url, headers={"Origin": "https://evil.com", "Access-Control-Request-Method": "GET"}, timeout=10, ssl=False) as resp:
            acao = resp.headers.get("Access-Control-Allow-Origin")
            if acao == "*" or acao == "https://evil.com":
                return {
                    "url": url,
                    "name": "CORS Misconfiguration",
                    "severity": "medium",
                    "description": f"Access-Control-Allow-Origin: {acao} allows arbitrary origins.",
                    "remediation": "Restrict allowed origins."
                }
    except:
        pass
    return None

async def check_open_redirect(url, session):
    test_payload = "https://evil.com"
    try:
        async with session.get(f"{url}?redirect={test_payload}", allow_redirects=False, timeout=10, ssl=False) as resp:
            if resp.status in [301, 302] and test_payload in resp.headers.get("Location", ""):
                return {
                    "url": url,
                    "name": "Open Redirect",
                    "severity": "medium",
                    "description": f"Parameter 'redirect' leads to {test_payload}",
                    "remediation": "Validate redirect targets."
                }
    except:
        pass
    return None

async def run_custom_checks(hosts):
    vulns = []
    async with aiohttp.ClientSession() as session:
        tasks = []
        for host in hosts:
            url = f"https://{host}"
            for check in [check_security_headers, check_cors_misconfig, check_open_redirect]:
                tasks.append(check(url, session))
        results = await asyncio.gather(*tasks)
        for res in results:
            if res:
                vulns.append(res)
    logger.info(f"Custom checks found {len(vulns)} vulnerabilities")
    return vulns