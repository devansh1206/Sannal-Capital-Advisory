FROM python:3.12-slim

WORKDIR /app

# Install system dependencies required for building some Python packages
RUN apt-get update && apt-get install -y \
    postgresql-client \
    build-essential \
    libpq-dev \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

ENV PORT=8080

# Collect static files
RUN python manage.py collectstatic --noinput || true

# Run migrations and start gunicorn (use PORT env var)
CMD /bin/bash -c "python manage.py migrate && gunicorn config.wsgi:application --bind 0.0.0.0:\$PORT --workers 4 --timeout 60 --access-logfile - --error-logfile -"
