# Dockerfile cho Monolithic Application
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy shared modules
COPY shared ./shared

# Copy application
COPY main.py .

# Copy model
COPY credit_risk_model.pkl ./credit_risk_model.pkl

EXPOSE 3000

CMD ["python", "main.py"]

