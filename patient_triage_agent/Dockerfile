# Dockerfile for Patient Triage Agent with Ollama
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agent.py .
COPY api.py .
COPY test_cases.py .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV OLLAMA_ENDPOINT=http://localhost:11434
ENV PORT=8001

# Expose port for API
EXPOSE 8001

# Default command - run FastAPI server
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8001"]

# Made with Bob
