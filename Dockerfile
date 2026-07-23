FROM python:3.13-slim

WORKDIR /app

# Зависимостей нет — только стандартная библиотека Python.
COPY app.py ./
COPY static/ ./static/

# Внутри контейнера слушаем на всех интерфейсах, иначе порт не пробросить.
ENV FLIGHTSEARCH_HOST=0.0.0.0 \
    FLIGHTSEARCH_PORT=8000 \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# Токен передаётся при запуске, а не зашивается в образ:
#   docker run -p 8000:8000 -e TRAVELPAYOUTS_TOKEN=... flightsearch
CMD ["python", "app.py"]
