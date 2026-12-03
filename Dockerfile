
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source and policy documents
COPY app/ ./app/
COPY src/ ./src/
COPY data/ ./data/

# Create the storage directory inside the container
RUN mkdir -p /app/storage

# Expose the FastAPI port
EXPOSE 8000

# Check whether the API is healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)" || exit 1

# Initialize the vector database before starting the API
CMD ["sh", "-c", "python -m src.initialize_db && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
