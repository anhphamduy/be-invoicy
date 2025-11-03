FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY uv.lock pyproject.toml ./

RUN pip install uv && \
    uv sync --frozen

COPY . .

RUN mkdir -p logs

EXPOSE 8000

CMD ["uv", "run", "python", "-m", "app"]

