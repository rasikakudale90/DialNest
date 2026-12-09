FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY services/api/pyproject.toml /app/services/api/pyproject.toml
COPY services/api/README.md /app/services/api/README.md
COPY services/api/src /app/services/api/src
COPY services/worker/pyproject.toml /app/services/worker/pyproject.toml
COPY services/worker/README.md /app/services/worker/README.md
COPY services/worker/src /app/services/worker/src
COPY database /app/database

RUN pip install --no-cache-dir -e /app/services/api -e /app/services/worker

EXPOSE 8000
CMD ["uvicorn", "dialnest_api.main:app", "--app-dir", "services/api/src", "--host", "0.0.0.0", "--port", "8000"]
