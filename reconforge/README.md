````markdown
# 🛡️ ReconForge – Attack Surface Management & Bug Bounty Automation

**ReconForge** is an open-source, containerised framework that automates the entire reconnaissance pipeline for bug bounty hunters and security professionals.
It discovers subdomains, identifies live hosts, scans ports, runs vulnerability checks (Nuclei + custom Python tests), captures screenshots, and generates professional reports – **all without using any paid APIs**.

---

## ✨ Features

| Module | Tools / Methods |
|----------|----------------|
| Subdomain enumeration | Subfinder, Amass, Assetfinder, crt.sh |
| Live host detection | httpx (status codes, titles) |
| Port scanning | Nmap (top 100 ports) |
| Vulnerability scanning | Nuclei + custom checks (headers, CORS, open redirects) |
| Content discovery | Katana, Gobuster |
| Historical URLs | Gau, Waybackurls |
| JavaScript analysis | Regex detection of API keys, JWTs, AWS secrets |
| Screenshots | Playwright (headless Chromium) |
| Reporting | HTML, PDF, CSV |
| Web dashboard | FastAPI + SQLite (responsive, hacker-styled) |
| REST API | Full API for automation |

All components are free and open-source – no subscription fees.

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Git** – to clone the repository.
- **Docker** (version 20.10 or higher) and **Docker Compose** (v2).
- A stable internet connection (first build downloads ~500 MB).
- At least **4 GB of RAM** and **10 GB of free disk space**.

> **For Windows users**: Use **WSL2** with Docker Desktop (enable WSL2 integration).
> **For macOS / Linux**: Docker Engine works natively.

---

## 🚀 Step-by-Step Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/reconforge.git
cd reconforge
````

> Replace `your-username` with your actual GitHub username after you push the repository.

---

### 2. Build and start the container

Run the following command. This will build the Docker image and start the container in the background.

```bash
docker compose up --build -d
```

**What happens during the build?**

* The base Python image is pulled.
* System dependencies (Nmap, Chromium, Go, etc.) are installed.
* All Go-based tools (Subfinder, httpx, Nuclei, Katana, etc.) are downloaded and compiled.
* Python packages (FastAPI, Playwright, WeasyPrint, etc.) are installed.
* The application code is copied into the container.
* The web server starts on port `8000`.

> ⏱️ The first build takes **15–30 minutes** – this is normal.
> Subsequent builds are cached and finish in seconds.

---

### 3. Access the ReconForge dashboard

Once the build finishes, open your web browser and navigate to:

👉 **http://localhost:8000**

You will see the hacker-styled dashboard with a clean interface.

---

## 🖥️ Using ReconForge

### Start a new scan

1. In the input field, type the domain you want to test (e.g., `example.com`).
2. Click the **⟫ INITIATE SCAN** button.
3. The scan will start; the status changes from `pending` → `running` → `completed`.
4. Refresh the page to see the progress.

### View scan results

Click on any scan card to expand it. You will see:

* **Subdomains** – all discovered subdomains with their HTTP status and page titles.
* **Vulnerabilities** – issues found by Nuclei and custom Python checks.
* **Screenshots** – full-page screenshots of each live host.
* **Reports** – download the results in HTML, PDF, or CSV format.

### Download reports

From the expanded card, click:

* HTML
* PDF
* CSV

---

## 🔌 REST API (for automation)

| Method | Endpoint                  | Description      |
| ------ | ------------------------- | ---------------- |
| POST   | `/api/scans`              | Start a new scan |
| GET    | `/api/scans/{id}`         | Get scan status  |
| GET    | `/api/scans/{id}/results` | Get scan results |
| GET    | `/reports/{id}/html`      | HTML report      |
| GET    | `/reports/{id}/pdf`       | PDF report       |
| GET    | `/reports/{id}/csv`       | CSV report       |

Example:

```bash
# Start a scan
curl -X POST http://localhost:8000/api/scans \
  -H "Content-Type: application/json" \
  -d '{"domain":"example.com"}'

# Check status
curl http://localhost:8000/api/scans/1

# Get results
curl http://localhost:8000/api/scans/1/results

# Download PDF
curl http://localhost:8000/reports/1/pdf > report.pdf
```

---

## ⚙️ Configuration (Optional)

### Changing the host port

Edit docker-compose.yml:

```yaml
ports:
  - "8080:8000"
```

Access using:

```text
http://localhost:8080
```

### Using PostgreSQL

```yaml
environment:
  - DATABASE_URL=postgresql+asyncpg://user:pass@db:5432/reconforge
```

### Disabling screenshots

Comment out Playwright installation in the Dockerfile.

---

## 🧹 Stopping and Cleaning Up

Stop container:

```bash
docker compose down
```

Stop and remove all data:

```bash
docker compose down -v
```

---

## 🔄 Updating to Latest Version

```bash
git pull
docker compose up --build -d
```

---

## ❓ Troubleshooting

### Build fails on Playwright

```bash
docker exec reconforge playwright install chromium
```

### PDF report returns 500

```bash
docker exec reconforge pip install --force-reinstall pydyf==0.10.0 weasyprint==59.0
docker compose restart
```

### Scan failed

```bash
docker logs reconforge --tail 50
```

### Port 8000 already in use

Modify:

```yaml
ports:
  - "8080:8000"
```

### Screenshots not working

```bash
docker exec reconforge playwright install chromium
```

### Follow logs

```bash
docker logs reconforge -f
```

---

## 📁 Project Structure

```text
reconforge/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── README.md
├── scripts/
│   └── install_tools.sh
├── reconforge/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── scanner/
│   │   ├── orchestrator.py
│   │   ├── subdomain.py
│   │   ├── live_hosts.py
│   │   ├── port_scan.py
│   │   ├── vuln_checks.py
│   │   ├── nuclei_wrapper.py
│   │   ├── content_discovery.py
│   │   ├── historical_urls.py
│   │   ├── js_analysis.py
│   │   └── screenshot.py
│   ├── reporting/
│   │   ├── html_report.py
│   │   ├── pdf_report.py
│   │   └── csv_export.py
│   └── templates/
│       └── index.html
├── data/
└── screenshots/
```

---

## 🤝 Contributing

```bash
git checkout -b feature/your-feature
git add .
git commit -m "Add new feature"
git push origin feature/your-feature
```

Open a Pull Request.

---

## 📄 License

Distributed under the MIT License.

---

## 🙏 Acknowledgements

* ProjectDiscovery (Subfinder, Httpx, Nuclei, Katana)
* OWASP Amass
* Tomnomnom (Assetfinder, Waybackurls)
* Gau
* Playwright
* FastAPI

---

**Happy Bug Hunting! 🕵️‍♂️**

```
```
