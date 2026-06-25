FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
COPY diploma-frontend ./diploma-frontend

RUN uv venv && uv sync --frozen

COPY . .

WORKDIR /app/backend

EXPOSE 8000