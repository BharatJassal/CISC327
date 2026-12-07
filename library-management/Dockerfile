# CISC 327 A4 - Library Management System (Group 9)
# Build:  docker build -t cisc327-a4 .
# Run:    docker run --rm -p 5000:5000 cisc327-a4
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so this layer is cached between builds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Only the files the app needs to run (no tests, no .git, no venv)
COPY app/ ./app/
COPY run.py notification_service.py ./

EXPOSE 5000

# Bind to 0.0.0.0 so the app is reachable from outside the container
CMD ["flask", "--app", "run", "run", "--host=0.0.0.0", "--port=5000"]
