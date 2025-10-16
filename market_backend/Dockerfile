# --- Étape 1 : image de base ---
FROM python:3.12-slim

# --- Étape 2 : variables d'environnement ---
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# --- Étape 3 : créer le répertoire de travail ---
WORKDIR /app

# --- Étape 4 : installer les dépendances système ---
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        gcc \
        libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# --- Étape 5 : copier les fichiers requirements ---
COPY requirements.txt .

# --- Étape 6 : installer les dépendances Python ---
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# --- Étape 7 : copier le code de l'application ---
COPY . .

# --- Étape 8 : exposer le port FastAPI ---
EXPOSE 8000

# --- Étape 9 : commande par défaut ---
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

