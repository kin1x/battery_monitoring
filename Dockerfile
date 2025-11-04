FROM python:3.9-alpine

WORKDIR /app

# Установка системных зависимостей (Alpine использует apk вместо apt)
RUN apk update && apk add --no-cache \
    postgresql-dev \
    gcc \
    musl-dev

# Копирование requirements и установка Python зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование приложения
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]