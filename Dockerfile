# Dockerfile for LatAm Truth Oracle - LIGHTWEIGHT (CPU-only)
# Image size: ~2GB (no CUDA/NVIDIA)

FROM python:3.11-slim

WORKDIR /app

# Install minimal system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    curl \
    bc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first
COPY requirements.txt .

# Install CPU-only PyTorch first (300MB vs 10GB with CUDA!)
RUN pip install --no-cache-dir \
    torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

ENV PYTHONPATH=/app

RUN mkdir -p logs dashboard && \
    chmod +x scripts/*.sh 2>/dev/null || true

EXPOSE 8090 8091 8501

CMD ["bash"]
