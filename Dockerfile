FROM ghcr.io/astral-sh/uv:0.13.6 AS uv

FROM python:3.14.11-slim

LABEL org.opencontainers.image.source=https://github.com/Hendersor/planetary-defense

ENV PYTHONUNBUFFERED=1 \
    UV_NO_CACHE=1 \
    PATH="/app/.venv/bin:$PATH" \
    SAVE_FOLDER=/saves

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev

COPY main.py ./
COPY planetary_defense/ planetary_defense/

RUN useradd --create-home player && mkdir /saves && chown player /saves
USER player

CMD ["python", "main.py"]
