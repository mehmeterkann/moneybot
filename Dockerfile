FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Katman 1: sadece bagimliliklar (nadiren degisir -> onbellekten gelir)
COPY pyproject.toml ./
RUN mkdir -p src/moneybot && touch src/moneybot/__init__.py \
    && pip install --no-cache-dir .

# Katman 2: gercek kod (sık degisir)
COPY src ./src
COPY alembic.ini ./
COPY alembic ./alembic
RUN pip install --no-cache-dir --force-reinstall --no-deps .

RUN useradd --create-home app
USER app

CMD ["python", "-m", "moneybot.data.live", "BTCUSDT", "1m"]