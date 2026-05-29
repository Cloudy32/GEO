# AI-мониторинг инфоповодов и рекламных идей под GEO

MVP-сервис автоматизирует работу копирайтеров: собирает инфоповоды по GEO, дедуплицирует новости, классифицирует темы, генерирует рекламные углы, заголовки, оценку рисков и Markdown-отчёт для тимлида. Отчёты можно получать через API и Telegram-бота.

## Стек

Python, FastAPI, SQLite, SQLAlchemy 2.x async, Alembic, APScheduler, httpx, feedparser, Pydantic v2, pydantic-settings, Aiogram 3.x, pytest, pytest-asyncio, Docker Compose.

## Архитектура

API, сервисный слой, модели БД и Telegram worker разделены. Бизнес-логика pipeline находится в `app/services/pipeline_service.py`, генерация отчёта в `app/services/report_service.py`, LLM-абстракция в `app/services/llm_service.py`, сбор новостей в `app/services/news_collector.py`.

По умолчанию используется `MockLLMProvider` и `MockCollector`, поэтому MVP запускается без внешних API. RSS-источники поддерживаются через `httpx` и `feedparser`.

## Локальный запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

API будет доступен на `http://localhost:8000`.

Проверка:

```bash
curl http://localhost:8000/health
```

## Запуск через Docker

```bash
docker compose up --build
```

Compose запускает два сервиса:

- `api`: FastAPI на порту `8000`
- `bot`: отдельный Aiogram worker

Оба сервиса используют одну SQLite-базу `./data/app.db`.

## Alembic migrations

Применить миграции:

```bash
alembic upgrade head
```

Создать новую миграцию после изменения моделей:

```bash
alembic revision --autogenerate -m "describe change"
```

Откатить последнюю миграцию:

```bash
alembic downgrade -1
```

## Примеры API-запросов

Создать GEO:

```bash
curl -X POST http://localhost:8000/geos ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Romania\",\"country_code\":\"RO\",\"language\":\"ro\",\"is_active\":true}"
```

Добавить RSS source:

```bash
curl -X POST http://localhost:8000/geos/1/sources ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Local RSS\",\"url\":\"https://example.com/rss\",\"source_type\":\"rss\",\"is_active\":true}"
```

Запустить pipeline по одному GEO:

```bash
curl -X POST http://localhost:8000/geos/1/run
```

Запустить pipeline по всем активным GEO:

```bash
curl -X POST http://localhost:8000/run-all
```

Получить отчёт:

```bash
curl http://localhost:8000/reports/1
```

Получить последний отчёт по GEO:

```bash
curl http://localhost:8000/geos/1/latest-report
```

Сохранить feedback по идее:

```bash
curl -X POST http://localhost:8000/reports/1/feedback ^
  -H "Content-Type: application/json" ^
  -d "{\"angle_id\":1,\"status\":\"worked\",\"comment\":\"Хорошо сработала экономическая боль\",\"result_metric\":1.4}"
```

## Scheduler

В `.env`:

```env
ENABLE_SCHEDULER=true
SCHEDULER_INTERVAL_DAYS=3
```

Когда scheduler включён, API-процесс запускает мониторинг по всем активным GEO каждые N дней. Ошибка одного GEO не останавливает остальные.

## Telegram-бот

1. Создайте бота через BotFather.
2. Получите токен и положите его в `.env`:

```env
TELEGRAM_BOT_TOKEN=123456:token
```

3. Укажите основной чат:

```env
TELEGRAM_CHAT_ID=123456789
```

4. Добавьте админов через запятую:

```env
ADMIN_CHAT_IDS=123456789,987654321
```

Команды:

- `/start` — короткое описание
- `/help` — список команд
- `/latest` — последний отчёт
- `/run_all` — запустить мониторинг по всем активным GEO
- `/run_geo <geo_id>` — запустить мониторинг по конкретному GEO

Команды `/latest`, `/run_all`, `/run_geo` доступны только `TELEGRAM_CHAT_ID` или `ADMIN_CHAT_IDS`. Если Telegram ENV не заполнены, приложение и worker не падают.

Локальный запуск worker:

```bash
python -m app.bot.bot
```

## LLM provider

По умолчанию:

```env
LLM_PROVIDER=mock
```

Для будущей реальной интеграции:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
```

В MVP `OpenAILLMProvider` оставлен как каркас и безопасно использует mock fallback, чтобы бизнес-логика не зависела напрямую от OpenAI.

## Тесты

Перед запуском тестов установите зависимости и убедитесь, что команда выполняется из корня проекта:

```bash
pip install -r requirements.txt
pip install -e .
```

Запустить все тесты:

```bash
pytest
```

Запустить тесты с подробным выводом:

```bash
pytest -v
```

Запустить один файл с тестами:

```bash
pytest tests/test_pipeline.py
```

Запустить один конкретный тест:

```bash
pytest tests/test_pipeline.py::test_mock_pipeline_creates_report_and_entities
```

В VS Code тесты можно запустить через вкладку Testing. Если тесты не находятся, выберите интерпретатор `E:\Python\python.exe` через `Python: Select Interpreter` и перезагрузите окно.

Тесты используют отдельную SQLite in-memory базу, MockCollector, MockLLMProvider, выключенный scheduler и не обращаются к внешним API.

## Что улучшить после MVP

- Добавить PostgreSQL и production-пул соединений.
- Реализовать полноценный OpenAI provider со структурированными JSON-ответами.
- Добавить Google News API, Telegram-каналы, X/Twitter, TikTok и локальные сайты.
- Добавить Celery или отдельную очередь для долгих запусков pipeline.
- Добавить web UI для просмотра отчётов и feedback.
- Добавить метрики качества идей и аналитику по конверсиям.
