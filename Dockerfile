FROM python:3.12-slim

WORKDIR /app

# TODO C1: copy requirements.txt and run `pip install --no-cache-dir -r requirements.txt` BEFORE copying src/

COPY pyproject.toml ./
COPY src/ src/
COPY data/ data/
RUN pip install --no-cache-dir --no-deps .

RUN useradd --create-home appuser && mkdir -p /data && chown appuser /data
USER appuser

ENV DATABASE_URL=sqlite:////data/assistant.db

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health').status == 200 else 1)"

# TODO C2: add CMD to start uvicorn with assistant_api.main:create_app --factory on 0.0.0.0:8000
