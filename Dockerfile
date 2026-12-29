FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# curl faqat HEALTHCHECK uchun kerak.
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Requirements alohida qatlamda: kod o'zgarganda pip qayta ishlamaydi.
# psycopg2-binary requirements.txt da izohga olingan (lokalda sqlite ishlatiladi),
# konteyner esa PostgreSQL ga ulanadi — shuning uchun uni shu yerda o'rnatamiz.
COPY requirements.txt ./
RUN pip install --upgrade pip \
    && pip install -r requirements.txt psycopg2-binary==2.9.11

COPY alembic.ini ./
COPY alembic ./alembic
COPY app ./app
COPY bot ./bot

RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/health || exit 1

# Har ishga tushishda: bazani yangilash, V3 savollarini (yo'q bo'lsa) yuklash, keyin sayt.
# Railway portni $PORT orqali beradi; lokalda (docker compose) 8000 ishlatiladi.
# Bot alohida xizmat sifatida shu obrazdan ishga tushadi: `python -m app.bot`.
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed --variant V3 --language uz --yes && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers"]
