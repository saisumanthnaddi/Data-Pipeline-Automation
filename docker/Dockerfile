# Multi-stage build for Data Pipeline Automation
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Create app directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY setup.py pyproject.toml ./

# Install the package
RUN pip install -e .

# Create necessary directories
RUN mkdir -p data/raw data/processed data/sample logs reports

# Production stage
FROM python:3.11-slim as production

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Copy installed packages from base stage
COPY --from=base /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=base /usr/local/bin /usr/local/bin
COPY --from=base /app /app

# Create non-root user
RUN useradd -m -u 1000 pipeline && \
    chown -R pipeline:pipeline /app

USER pipeline

# Set default command
CMD ["python", "-m", "src.pipeline", "config/pipeline_config.yaml"]

# Development stage (with dev dependencies)
FROM base as development

# Install development dependencies
RUN pip install pytest pytest-cov black flake8 pylint

USER root
RUN useradd -m -u 1000 pipeline && \
    chown -R pipeline:pipeline /app

USER pipeline

CMD ["bash"]
