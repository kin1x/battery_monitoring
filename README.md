# Battery Monitoring System
**Система мониторинга аккумуляторных батарей** - *веб-приложение для управления устройствами и аккумуляторами.*

### Функциональность
- **Управление устройствами:** Полный CRUD для устройств мониторинга
- **Управление аккумуляторами:** Полный CRUD для АКБ с валидацией данных
- **Связывание:** Подключение АКБ к устройствам (максимум 5 АКБ на устройство)
- **Мониторинг:** Визуализация состояния аккумуляторов с прогресс-барами
- **Статистика:** Общая статистика системы в реальном времени
- **Web Interface:** Современный адаптивный веб-интерфейс
- **Валидация:** Проверка данных на стороне клиента и сервера
### Технологии
- **Backend:** FastAPI, Python 3.9+
- **Database:** PostgreSQL + SQLAlchemy 2.0
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Migrations:** Alembic
- **Containerization:** Docker, Docker Compose
- **Validation:** Pydantic v2

## Быстрый старт
### Локальная разработка
1. **Клонирование и настройка**
```bash
git clone <repository-url>
cd battery_monitoring

# Создание виртуального окружения
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Linux/Mac

# Установка зависимостей
pip install -r requirements.txt
```
2. **Запуск базы данных**
```bash
# Запуск PostgreSQL в Docker
docker-compose up db -d
```
3. **Запуск приложения**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Запуск через Docker
```bash
# Полный запуск всех сервисов
docker-compose up --build

# Или только база данных
docker-compose up db -d
```
### Доступ к приложению
После запуска откройте в браузере:
- **Веб-интерфейс:** http://localhost:8000
- **API документация:** http://localhost:8000/api/docs
- **Альтернативная документация:** http://localhost:8000/api/redoc
- **Health Check:** http://localhost:8000/health

## Структура проекта
```text
battery_monitoring/
├── app/                # Основное приложение
│   ├── main.py          # FastAPI приложение
│   ├── models.py        # SQLAlchemy модели
│   ├── schemas.py       # Pydantic схемы
│   ├── crud.py          # CRUD операции
│   ├── database.py      # Настройка БД
│   ├── config.py        # Конфигурация
│   ├── static/         # Статические файлы
│   └── templates/      # HTML шаблоны
├── migrations/         # Миграции Alembic
├── tests/              # Тесты
├── docker-compose.yml   # Docker конфигурация
└── requirements.txt     # Зависимости Python
```

## API Endpoints
1. **Устройства**
- `GET /api/devices/` - список всех устройств
- `POST /api/devices/` - создание нового устройства
- `GET /api/devices/{id}` - получение устройства по ID
- `PUT /api/devices/{id}` - обновление устройства
- `DELETE /api/devices/{id}` - удаление устройства
2. **Аккумуляторы**
- `GET /api/batteries/` - список всех АКБ
- `POST /api/batteries/` - создание новой АКБ
- `GET /api/batteries/{id}` - получение АКБ по ID
- `PUT /api/batteries/{id}` - обновление АКБ
- `DELETE /api/batteries/{id}` - удаление АКБ
3. **Связи**
- `POST /api/devices/{device_id}/batteries/{battery_id}` - подключение АКБ
- `DELETE /api/devices/{device_id}/batteries/{battery_id}` - отключение АКБ
- `GET /api/devices/{device_id}/batteries/` - АКБ устройства
4. **Статистика**
- `GET /api/stats/` - статистика системы

## База данных
1. **Таблицы**
- `devices` - устройства мониторинга
- `batteries` - аккумуляторные батареи
- `device_battery` - связь многие-ко-многим
2. **Бизнес-ограничения**
- Уникальное название устройства
- Максимум 5 АКБ на устройство
- Уникальная связь устройство-АКБ
- Валидация напряжения и емкости АКБ

## Тестирование
```bash
# Запуск всех тестов
pytest tests/

# Тестирование API
python test_app.py

# Тестирование CRUD операций
pytest tests/test_crud.py
```

## Миграции
```bash
# Создание миграции
alembic revision --autogenerate -m "Описание изменений"

# Применение миграций
alembic upgrade head

# Откат миграции
alembic downgrade -1

# Использование скрипта управления
python run_migrations.py create "Новое поле"
python run_migrations.py upgrade
```

## Конфигурация
Настройки в файле `.env`:
```ini
DATABASE_URL=postgresql://postgres:postgres@localhost/battery_monitoring
```
### Дополнительные скрипты
**Заполнение тестовыми данными**
```bash
python seed_data.py
```
**Проверка подключения к БД**
```bash
python test_postgresql.py
```
**Управление миграциями**
```bash
python run_migrations.py status    # Статус
python run_migrations.py history   # История
```

## Разработка
### Code Style
- **Форматирование:** Black
- **Линтинг:** Flake8
- **Тестирование:** Pytest
- **Типизация:** Python type hints
### Основные зависимости
- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy 2.0** - ORM для работы с БД
- **Pydantic v2** - валидация данных
- **Alembic** - управление миграциями
- **PostgreSQL** - основная база данных
### Мониторинг
- **Health Check:** `GET /health`
- **Логирование:** В консоль с детализацией
- **Обработка ошибок:** Глобальный обработчик с уведомлениями
- **Валидация:** На стороне клиента и сервера