FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh

ENV PATH="/root/.local/bin:$PATH"
RUN uv venv venv

# Устанавливаем зависимости
COPY requirements.txt .
RUN uv pip install --system -r requirements.txt

COPY . .

CMD [ "uvicorn", "--port", "8005", "--host", "0.0.0.0", "main:app" ]