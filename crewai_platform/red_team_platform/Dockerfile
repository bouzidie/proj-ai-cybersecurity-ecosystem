FROM python:3.11-slim

WORKDIR /app

# ═══════════════════════════════════════════════════════════════
# INSTALLATION DES OUTILS DE SÉCURITÉ (Binaires système)
# ═══════════════════════════════════════════════════════════════

RUN apt-get update && apt-get install -y \
    nmap \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Slither (Blockchain Analyzer)
RUN pip install --no-cache-dir slither-analyzer solc-select && \
    solc-select install 0.8.20 && \
    solc-select use 0.8.20

# ═══════════════════════════════════════════════════════════════
# INSTALLATION DES DÉPENDANCES PYTHON
# ═══════════════════════════════════════════════════════════════

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ═══════════════════════════════════════════════════════════════
# COPIE DU CODE
# ═══════════════════════════════════════════════════════════════

COPY . .

EXPOSE 9000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "9000"]
