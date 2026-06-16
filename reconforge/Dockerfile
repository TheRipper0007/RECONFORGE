FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for Playwright, Nmap, and other tools
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    git \
    nmap \
    unzip \
    chromium \
    libglib2.0-0 \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libgbm1 \
    libasound2 \
    && rm -rf /var/lib/apt/lists/*

# Install Go (required for many OSS tools)
ENV GO_VERSION=1.21.5
RUN wget https://go.dev/dl/go${GO_VERSION}.linux-amd64.tar.gz && \
    tar -C /usr/local -xzf go${GO_VERSION}.linux-amd64.tar.gz && \
    rm go${GO_VERSION}.linux-amd64.tar.gz
ENV PATH=$PATH:/usr/local/go/bin

# Install OSS tools
COPY scripts/install_tools.sh /tmp/install_tools.sh
RUN chmod +x /tmp/install_tools.sh && /tmp/install_tools.sh

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    playwright install chromium

COPY . .

# Create directories for outputs
RUN mkdir -p /app/data /app/screenshots

ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "reconforge.main:app", "--host", "0.0.0.0", "--port", "8000"]