FROM python:3.11-slim

WORKDIR /app

# system deps
RUN apt-get update && apt-get install -y build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

# install python deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app
COPY . .

ENV PYTHONUNBUFFERED=1
ENV FLASK_ENV=production

EXPOSE 8080

# Use shell form so `$PORT` is expanded by the shell at container start.
CMD ["sh", "-c", "gunicorn run:app -w 4 -b 0.0.0.0:$PORT"]
