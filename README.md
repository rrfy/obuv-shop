
# Обувь-Shop (Web-версия на FastAPI)

Информационная система для магазина обуви. Разработана в рамках демонстрационного экзамена.  
Реализован полный функционал согласно заданию: ролевая модель (гость, авторизованный клиент, менеджер, администратор), просмотр и управление товарами и заказами, фильтрация, сортировка, поиск, подсветка строк по условиям, загрузка изображений.

---

## Технологии

- **Python 3.10+**
- **FastAPI** – веб-фреймворк
- **SQLAlchemy** – ORM
- **Jinja2** – шаблонизатор
- **SQLite** (по умолчанию) / **PostgreSQL** – база данных
- **Pandas** – импорт данных из Excel
- **Pillow** – обработка изображений
- **python-jose** – JWT-аутентификация
- **passlib** – хеширование паролей
- **aiofiles** – асинхронная работа с файлами
- **pre-commit**, **isort**, **black**, **flake8** – линтеры и форматтеры

---

## Установка и запуск

### 1. Клонирование репозитория
```bash
git clone https://github.com/rrfy/obuv-shop.git
cd obuv-shop
```

### 2. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
Скопируйте файл `.env.example` в `.env` и отредактируйте при необходимости:
```bash
cp .env.example .env
```
Основные параметры:
```env
DATABASE_URL=sqlite:///./test.db   # или postgresql://user:pass@localhost/obuv_db
SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
```

### 5. Импорт данных из Excel
```bash
python -m app.utils.import_data
```
Эта команда создаст таблицы в БД и заполнит их данными из папки `data/`.

### 6. Запуск сервера
```bash
uvicorn app.main:app --reload
```
Приложение будет доступно по адресу [http://localhost:8000](http://localhost:8000)

---

## Учётные записи для тестирования

Данные взяты из файла `user_import.xlsx`:

| Роль                   | Логин                     | Пароль  |
|------------------------|---------------------------|---------|
| Администратор          | 94d5ous@gmail.com         | uzWC67  |
| Менеджер               | 1diph5e@tutanota.com      | 8ntwUp  |
| Авторизированный клиент| 5d4zbu@tutanota.com       | rwVDh9  |
| Гость                  | (войти как гость)         | –       |

---

## Линтеры и форматтеры

В проекте настроены инструменты для поддержания качества кода.

### Установленные инструменты
- **isort** – сортировка импортов
- **black** – автоматическое форматирование
- **flake8** – проверка стиля и поиск ошибок
- **pre-commit** – автоматический запуск линтеров перед каждым коммитом

### Запуск вручную
```bash
isort app/          # сортировка импортов
black app/          # форматирование кода
flake8 app/         # проверка стиля
```

### Автоматическая проверка перед коммитом
Pre-commit установлен и настроен. При попытке сделать коммит он автоматически запустит все линтеры.  
Если нужно временно отключить (например, при срочном коммите), используйте флаг `--no-verify`:
```bash
git commit -m "<сообщение>" --no-verify
```

Чтобы переустановить хуки pre-commit:
```bash
pre-commit uninstall
pre-commit install
```

---

## Структура проекта

```
obuv-shop/
├── .env.example               # шаблон переменных окружения
├── .flake8                    # конфигурация flake8
├── .gitignore
├── .pre-commit-config.yaml    # конфигурация pre-commit
├── pyproject.toml             # конфигурация isort и black
├── requirements.txt
├── README.md
├── app/                        # основной код приложения
│   ├── config.py
│   ├── database.py
│   ├── dependencies.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── routers/                # маршруты (auth, products, orders)
│   ├── utils/                   # утилиты (импорт, работа с изображениями)
│   └── static/uploads/          # загруженные изображения товаров
├── data/                        # исходные Excel-файлы для импорта
├── static/                      # статические файлы (CSS, иконки, изображения по умолчанию)
│   ├── css/style.css
│   └── uploads/                 # исходные картинки товаров (1.jpg … 10.jpg, picture.png)
└── templates/                   # HTML-шаблоны Jinja2
    ├── base.html
    ├── login.html
    ├── products.html
    ├── product_form.html
    ├── orders.html
    └── order_form.html
```
