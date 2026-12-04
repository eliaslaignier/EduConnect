FROM python:3.12-slim

RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir --upgrade pip==26.3
RUN python -m pip install --no-cache-dir -r requirements.txt

RUN groupadd --system educonnect \
    && useradd --system --gid educonnect educonnect

COPY --chown=educonnect:educonnect api/ ./api/

USER educonnect

EXPOSE 8000

CMD ["uvicorn", "api.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "2", \
     "--limit-concurrency", "40", \
     "--backlog", "128", \
     "--timeout-keep-alive", "5", \
     "--timeout-graceful-shutdown", "10", \
     "--no-server-header"] 
