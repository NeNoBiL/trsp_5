# Установка зависимостей
pip install -r requirements.txt

# Запуск сервера с автоперезагрузкой
uvicorn app.main:app --reload

# Запуск тестов
pytest

# Запуск тестов с подробным выводом
pytest -v

# Сборка и запуск контейнеров
docker compose up --build