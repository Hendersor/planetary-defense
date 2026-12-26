FROM python:3.14.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY server.py feed.json ./

RUN useradd --create-home nasa
USER nasa

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=2s --start-period=20s --start-interval=1s \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/feed')"]

CMD ["python", "server.py"]
