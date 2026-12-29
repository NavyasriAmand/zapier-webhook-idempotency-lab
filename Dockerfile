FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml Makefile README.md ./
COPY src ./src
COPY tests ./tests
COPY tools ./tools
COPY sql ./sql
COPY docs ./docs
ENV PYTHONPATH=src
CMD ["python3", "-m", "zapier_webhook_idempotency_lab.cli", "--allow-faults"]
