# Megano - Интернет-магазин

Дипломный проект интернет-магазина на Django.

## Технологии

- Python 3.12
- Django 6.0
- Django REST Framework
- Vue.js (фронтенд)
- SQLite
- Docker

## Установка и запуск

### Через Docker

1. Клонируйте репозиторий:
```bash
git clone https://gitlab.skillbox.ru/evgenii_skorik/python_django_diploma
cd python_django_diploma
```

2. Переименуйте файл .example_env в .env в корне проекта:
```
-DEBUG=True
-SECRET_KEY=your-secret-key-here - поставить свой!
-DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

3. Запустите Docker Compose:
```bash
docker compose up --build
```

### Без Docker
1. Клонируйте репозиторий и создайте виртуальное окружение:
```bash
uv venv
source .venv/bin/activate
uv sync
```
2. Переименуйте файл .example_env в .env в корне проекта:
```
-DEBUG=True
-SECRET_KEY=your-secret-key-here - поставить свой!
-DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```
3. Примените миграции и загрузите данные:
```bash
python manage.py migrate
python manage.py setup_all
```
4. Запустите сервер:
```bash
python manage.py runserver
```
### Тестовые пользователи
- Роль - Email - Пароль
- Админ - admin@test.com - 123456
- Покупатель - user1@test.com - 123456
- Покупатель - user2@test.com - 123456

### Админ панель для управления
```
url:http://127.0.0.1:8000/admin/
login:admin@test.com
pass:123456

```

### API Документация
- Swagger UI: http://127.0.0.1:8000/api/docs/

- Схема: http://127.0.0.1:8000/api/schema/

### Тесты
```bash
python manage.py test
```

### Линтеры
```bash
ruff check .
mypy .
```

### Структура проекта
```
├── backend/           # Django проект
│   ├── config/        # Настройки, middleware
│   ├── users/         # Пользователи
│   ├── products/      # Товары, категории, теги, картинки
│   ├── basket/        # Корзина
│   ├── orders/        # Заказы, оплата
│   └── fixtures/      # Тестовые данные
├── diploma-frontend/  # Vue.js фронтенд
├── docker-compose.yml
└── README.md
```