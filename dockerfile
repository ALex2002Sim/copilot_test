FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всю структуру проекта
COPY . .

# Устанавливаем правильный PYTHONPATH
ENV PYTHONPATH=/app

# Используем прямое выполнение файла вместо модуля
CMD ["python", "backend/app/main.py"]