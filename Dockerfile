FROM python:3.9-slim

# Build arguments
ARG VERSION=0.0.0
ARG BUILD_NUMBER=0

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_VERSION=${VERSION} \
    BUILD_NUMBER=${BUILD_NUMBER} \
    FLASK_ENV=production

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY config.py .
COPY templates/ templates/

# Create version file
RUN echo "Version: ${VERSION}" > version.txt && \
    echo "Build: ${BUILD_NUMBER}" >> version.txt

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')" || exit 1

# Run application
CMD ["python", "app.py"]
