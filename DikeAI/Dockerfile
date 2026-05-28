FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    fonts-liberation \
    fonts-noto-color-emoji \
    curl \
    ca-certificates \
    --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh

ENV PATH="/root/.local/bin:$PATH"
RUN uv venv venv

COPY requirements.txt .

RUN uv pip install --system -r requirements.txt

COPY . .

CMD [ "uvicorn", "--port", "8000", "--host", "0.0.0.0", "main:app" ]