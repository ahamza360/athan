FROM python:3.11-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends mpg123 alsa-utils \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY app /app/app

ENV ATHAN_DATA_DIR=/app/data
ENV ATHAN_AUDIO_DIR=/app/audio

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
