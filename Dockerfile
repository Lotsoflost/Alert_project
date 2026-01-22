FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# System deps (optional but useful)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
 && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md /app/
COPY src/ /app/src/
COPY tools/ /app/tools/

RUN pip install --no-cache-dir -U pip \
 && pip install --no-cache-dir -e .

# default command is overridden by docker-compose services
CMD ["python", "-m", "alerting.main"]
