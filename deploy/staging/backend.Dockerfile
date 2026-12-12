FROM python:3.13-slim-bookworm
WORKDIR /app/backend
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHON_DOTENV_DISABLED=1
COPY backend/requirements.txt backend/requirements-langfuse.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-langfuse.txt
COPY backend/app app
COPY backend/scripts/langfuse_smoke.py scripts/
COPY backend/scripts/workflow_readback.py scripts/
COPY domains/short-film /app/domains/short-film
USER 10001:10001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
