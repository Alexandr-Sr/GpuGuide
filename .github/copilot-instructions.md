## Назначение
Краткие, практичные инструкции для AI-агента, который должен быстро стать продуктивным в этом репозитории.

**Быстрый старт**
- **Создать окружение**: `python -m venv .venv && source .venv/bin/activate`
- **Установить зависимости**: `pip install -r requirements.txt`
- **Переменные окружения**: проект использует `python-dotenv`. Создайте файл `.env` с переменными: `FLASK_SECRET`, `DATABASE_URL` (по умолчанию sqlite `sqlite:///gpu_service.db`), `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `OAUTH_REDIRECT_URI`, `JWT_SECRET`.
- **Запуск**: можно `python run.py` или `FLASK_APP=run.py flask run`.

**Быстрая команда для БД**
- Создать таблицы: `flask db_create` (реализовано в `run.py`, вызывает `init_db()` из `app/extensions.py`).

**Краткая архитектура и важные точки входа**
- Приложение создаётся в `run.py` через `create_app()` и регистрирует блюпринты: `main_bp` (`app/main.py`), `auth_bp` (`app/auth.py`), `admin_bp` (`app/admin.py`) и `api_bp` (`app/api.py`).
- Статические файлы: `app/static`. Шаблоны: `app/templates`.
- Конфигурация: `config.py` — все ключи (OAuth, JWT, DB, загрузки). Пример: `Config.UPLOAD_FOLDER` = `app/static/uploads`.

**ORM / DB**
- SQLAlchemy 2.0: корневой `Base` в `app/models.py`. Модели: `User`, `Guide`, `Comment`.
- Движок и сессии в `app/extensions.py`: `engine = create_engine(...)`, `SessionLocal = scoped_session(sessionmaker(..., expire_on_commit=False))`.
- Обязательная семантика:
  - Всегда получать сессию через `db = SessionLocal()` в обработчиках и вызывать `db.commit()` после изменений.
  - Глобальная очистка: `SessionLocal.remove()` делается в `run.py` в `teardown_appcontext` (не удаляй этот вызов).
  - `expire_on_commit=False` — объекты остаются доступными после `commit()`; тесты/клиенты должны учитывать это.

**Аутентификация и авторизация**
- Локальные учётные записи: регистрация/логин в `app/auth.py`. Пароли хэшируются с `bcrypt.hashpw(...).decode()` и проверяются через `bcrypt.checkpw`.
- Сессии Flask используются для веб-интерактивной аутентификации (`session['user_id']` и т.д.).
- JWT: конечная точка `GET /auth/token` возвращает JWT (подписан `Config.JWT_SECRET`) — используется API.
- Google OAuth: инициализация через `init_oauth(app)` в `app/auth.py`; маршруты `GET /auth/google` и `GET /auth/google/callback`.

**API**
- Префикс: `/api` (см. `app/api.py`).
- Авторизация API: ожидается заголовок `Authorization: Bearer <token>` с JWT, который декодируется `jwt.decode(..., Config.JWT_SECRET)` — реализация в `api.py` (`require_jwt`).
- Примеры:
  - `GET /api/guides` — возвращает последние 20 гайдов.
  - `POST /api/guides` — требует JWT, тело JSON с `title` и `description`.

**Кодовые соглашения и идиомы проекта**
- Использование `SessionLocal` вместо глобального `db.session`. Примеры: `db = SessionLocal()`; `db.add(...)`; `db.commit()`; иногда `db.close()` в `finally`.
- В моделях используются современные аннотации SQLAlchemy 2.0 (`DeclarativeBase`, `Mapped`, `mapped_column`). При изменениях моделей следи за `Base.metadata`.
- Пользовательские поля: email нормализуется к нижнему регистру (`.lower()`), username — `.strip()`.
- Обработка загрузок/картинок: `Config.MAX_CONTENT_LENGTH` и `UPLOAD_FOLDER` (см. `config.py`).

**Зависимости и интеграции**
- `authlib` — Google OAuth.
- `psycopg[binary]` — Postgres driver (опционально, если `DATABASE_URL` указывает на Postgres).
- `PyJWT` — работа с JWT.
- `python-dotenv` — чтение `.env`.

**Опасные места и советы при изменениях**
- Не создавай дополнительный `engine` или новую `SessionLocal` — используйте `app/extensions.py`.
- Не удаляй `SessionLocal.remove()` в `teardown_appcontext` — это предотвращает утечки сессий между запросами.
- При изменении полей моделей обновляй базу через миграции или `flask db_create` (для dev). В проде — используйте миграции (в проекте миграций нет).

**Что файл явно НЕ содержит**
- В репозитории нет тестов/CI-процессов; нет миграций Alembic. Если нужно — предложи добавить.

Если нужно, я могу:
- добавить пример `.env.example` с обязательными ключами;
- подготовить простую инструкцию для контейнеризации или добавления миграций Alembic;
- расширить документ конкретными примерами запроса/ответа API.

Пожалуйста, укажи, что ещё добавить или какие разделы расширить.
