# Production Dockerfile for Render / Railway single-port deployment
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SHOPCART_SERVE_STATIC=1 \
    PORT=8000

WORKDIR /app

# Install Node.js (needed by Reflex frontend build) and curl
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates gnupg unzip \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Compile and export the Reflex React frontend into .web/build/client
RUN reflex init && reflex export --frontend-only --no-zip

EXPOSE 8000

CMD ["sh", "-c", "reflex run --env prod --backend-only --backend-host 0.0.0.0 --backend-port ${PORT:-8000}"]
