# ReconForge – Free Bug Bounty Automation Framework

**ReconForge** is a modular, open‑source attack surface management and vulnerability scanning tool. It automates the entire reconnaissance pipeline for bug bounty hunters and security professionals – all using free tools and **no paid APIs**.

![Dashboard Preview](https://via.placeholder.com/800x400?text=ReconForge+Dashboard)

## Features

- ✅ **Subdomain Enumeration** – Subfinder, Amass, Assetfinder, crt.sh  
- ✅ **Live Host Detection** – httpx (status codes, page titles)  
- ✅ **Port Scanning** – Nmap  
- ✅ **Vulnerability Scanning** – Nuclei (community templates) + custom Python checks (security headers, CORS, open redirects)  
- ✅ **Content Discovery** – Katana, Gobuster  
- ✅ **Historical URLs** – Waybackurls, gau  
- ✅ **JavaScript Analysis** – Detect API keys, JWTs, AWS secrets, hidden endpoints  
- ✅ **Screenshots** – Playwright (headless Chromium)  
- ✅ **Reporting** – HTML, PDF, CSV  
- ✅ **Web Dashboard** – FastAPI + SQLite  

## Quick Start

### Prerequisites
- Docker & Docker Compose installed

### 1. Clone the repository
```bash
git clone https://github.com/TheRipper0007/reconforge.git
cd reconforge