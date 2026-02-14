# ============================================================
# LinkedIn Presentation Deployer — Cloud Run Container
# ============================================================
# Python 3.12 + Playwright (Chromium) + FFmpeg
# Handles: content generation -> HTML -> video recording -> LinkedIn post

FROM python:3.12-slim

# Install system dependencies: FFmpeg + Playwright's Chromium deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libasound2 \
    libpango-1.0-0 \
    libcairo2 \
    libxshmfence1 \
    libx11-xcb1 \
    fonts-liberation \
    fonts-noto \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright Chromium browser
RUN playwright install chromium

# Copy project files
COPY . .

# Create runtime directories
RUN mkdir -p output content processed

# Cloud Run uses PORT env variable (default 8080)
ENV PORT=8080

# Run the HTTP server
CMD exec gunicorn --bind :$PORT --workers 1 --threads 1 --timeout 600 server:app
