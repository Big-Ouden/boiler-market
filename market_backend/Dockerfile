# --- Étape 1 : image de base ---
FROM python:3.12-slim

# --- Étape 2 : variables d'environnement ---
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# --- Étape 3 : répertoire de travail ---
WORKDIR /app

# --- Étape 4 : dépendances système ---
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# --- Étape 5 : requirements ---
COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# --- Étape 6 : installer supervisord (utile pour la prod seulement) ---
RUN apt-get update && apt-get install -y supervisor

# --- Étape 7 : copier le code (sera écrasé par le volume en dev) ---
COPY . .

# --- Étape 8 : exposer le port FastAPI ---
EXPOSE 8000

# --- Étape 9 : commande par défaut (prod, peut être remplacée en dev) ---
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]

