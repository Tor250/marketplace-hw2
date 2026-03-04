# Marketplace API — ДЗ №2

## ✅ Реализованные требования

### 1–4 балла: База
- [x] OpenAPI-спецификация CRUD для Product (5 эндпоинтов)
- [x] Схемы данных: enum, format, required, nullable, min/max
- [x] Codegen: `make generate` → Pydantic DTO в `app/api/models/`
- [x] PostgreSQL + Flyway миграции + индекс на status
- [x] created_at/updated_at через триггер
- [x] Soft delete: статус → ARCHIVED

### 5 баллов: Контрактные ошибки
- [x] Единый формат: `{error_code, message, details}`
- [x] Каталог error_code: PRODUCT_NOT_FOUND, VALIDATION_ERROR, ...
- [x] Глобальные обработчики FastAPI

### 6 баллов: Валидация входных данных
- [x] Все ограничения из OpenAPI соблюдаются (Pydantic)
- [x] Невалидные запросы → 400 VALIDATION_ERROR + details
- [x] Валидация до бизнес-логики

### 7 баллов: JSON-логирование
- [x] Каждый запрос логируется в JSON-формате
- [x] Обязательные поля: request_id (UUID), method, endpoint, status_code, duration_ms, user_id, timestamp
- [x] request_body для POST/PUT/DELETE (с маскировкой password)
- [x] X-Request-Id в заголовке ответа

## 🚀 Запуск

```bash
# 1. Сгенерировать код из OpenAPI
make generate

# 2. Запустить систему
docker compose up --build

# 3. Протестировать
./test_api.sh
```