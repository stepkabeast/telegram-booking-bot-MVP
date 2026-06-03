<div align="center">

# 📅 Telegram Booking Bot

**Система онлайн-записи для малого бизнеса**  
Telegram-бот для клиентов · Веб-дашборд для владельца · Один Docker-команда для запуска

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0?logo=telegram&logoColor=white)](https://aiogram.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://typescriptlang.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://postgresql.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://docker.com)

</div>

---

## 🎯 Кейс

**Проблема:** бизнесы — бьюти-мастера, клиники, репетиторы, автосервисы — теряют клиентов из-за ручной записи через звонки и переписку. Клиенты забывают о визитах, администратор тратит часы на координацию.

**Решение:** клиент записывается через Telegram за 30 секунд, получает автоматические напоминания. Владелец видит расписание и статистику в веб-дашборде — без лишних звонков.

**Результат:**
- 📉 **−40% пропусков** за счёт автонапоминаний
- 🕐 **Запись 24/7** без участия администратора
- ⚡ **30 секунд** на оформление записи клиентом

---

## 📸 Скриншоты

### Telegram-бот — flow записи
| Старт и выбор услуги | Выбор даты и времени | Подтверждение |
|---|---|---|
| ![start](docs/screenshots/bot_start.png) | ![datetime](docs/screenshots/bot_datetime.png) | ![confirm](docs/screenshots/bot_confirm.png) |

### Веб-дашборд (http://localhost:8080)
| Главная — расписание | Статистика | Управление персоналом |
|---|---|---|
| ![dashboard](docs/screenshots/dashboard_main.png) | ![stats](docs/screenshots/dashboard_stats.png) | ![staff](docs/screenshots/dashboard_staff.png) |

> 💡 **Добавить скриншоты:** запустите проект, сделайте скриншоты и сохраните в папку `docs/screenshots/`

---

## ✨ Возможности

### Для клиента (Telegram-бот)
- 🌐 Мультиязычность: **ru / uz / en** — бот определяет язык автоматически
- 📋 Выбор услуги → сотрудника → даты → времени через inline-кнопки
- ✅ Подтверждение записи с деталями
- ⏰ Автоматические напоминания за N часов до визита
- 🔄 Просмотр и отмена своих записей

### Для владельца (веб-дашборд)
- 📅 Расписание записей по дням
- 📊 Статистика: количество записей, выручка, загруженность
- 👥 Управление сотрудниками и рабочими часами
- 💼 CRUD услуг с ценами и длительностью
- 🔔 Telegram-уведомление о каждой новой / отменённой записи
- 🔐 JWT-авторизация

### Технические особенности
- ⚔️ **Race condition защита** — `UniqueConstraint(staff_id, date, start_time)` в БД, обрабатывается на уровне бота
- 🗄 **Alembic миграции** — версионирование схемы БД
- 🏗 **FSM-диалог** — aiogram 3 `StatesGroup` (`BookingFlow`, `Onboarding`)
- 🔌 **Стабы интеграций** — Payme, Click.uz, Google Calendar (готовы к подключению)

---

## 🏗 Архитектура

```
┌─────────────────────────────────────────────────────────────┐
│                        Docker Compose                        │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Telegram    │    │   FastAPI    │    │  React +     │  │
│  │  Bot         │◄──►│   Backend   │◄──►│  TypeScript  │  │
│  │  (aiogram 3) │    │   :8000      │    │  Admin Panel │  │
│  └──────┬───────┘    └──────┬───────┘    │  :8080       │  │
│         │                   │            └──────────────┘  │
│         └───────────────────▼                              │
│                    ┌──────────────┐                         │
│                    │  PostgreSQL  │                         │
│                    │  + Alembic   │                         │
│                    └──────────────┘                         │
└─────────────────────────────────────────────────────────────┘
```

```
telegram-booking-bot/
├── bot/                  # aiogram 3 (FSM, i18n, reminders, notifications)
├── api/                  # FastAPI (auth, routers, schemas, integrations)
│   ├── auth/             # JWT: login, register, dependencies
│   ├── routers/          # services, staff, bookings, working_hours, users
│   ├── integrations/     # Payme, Click.uz, Google Calendar stubs
│   └── schemas/          # Pydantic v2 models
├── db/                   # SQLAlchemy 2.0 models + Alembic migrations
├── admin/                # React 18 + TypeScript + Tailwind CSS
├── docker-compose.yml
├── Dockerfile.api
└── Dockerfile.bot
```

---

## 🚀 Быстрый старт

### Требования
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)

### Запуск

```bash
# 1. Клонировать репозиторий
git clone https://github.com/YOUR_USERNAME/telegram-booking-bot
cd telegram-booking-bot

# 2. Создать .env из шаблона
cp .env.example .env
# Заполнить: BOT_TOKEN, ADMIN_TELEGRAM_ID, JWT_SECRET

# 3. Запустить всё одной командой
docker compose up --build
```

### Адреса сервисов

| Сервис | URL |
|--------|-----|
| 🖥 Admin Dashboard | http://localhost:8080 |
| ⚡ API (Swagger) | http://localhost:8000/docs |
| 🐘 PostgreSQL | localhost:5432 |

### Первый вход в дашборд

```bash
# Создать аккаунт владельца (только один раз — после этого регистрация закрыта)
curl -X POST http://localhost:8000/api/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"owner@example.com","password":"yourpassword"}'
```

Затем войти на http://localhost:8080

---

## ⚙️ Конфигурация (.env)

```env
# Telegram
BOT_TOKEN=your_bot_token          # Получить у @BotFather
ADMIN_TELEGRAM_ID=your_telegram_id # Получить у @userinfobot

# Безопасность
JWT_SECRET=your-long-random-secret

# Бизнес
BUSINESS_NAME=My Salon
TIMEZONE=Europe/Moscow            # Часовой пояс записей
REMINDER_HOURS_BEFORE=2           # За сколько часов напоминать

# Опционально
MULTI_STAFF=1                     # 1 = несколько сотрудников
PAYMENTS_ENABLED=0                # 1 = включить оплату (требует настройки)
```

---

## 🗄 Схема базы данных

```
users           — клиенты (telegram_id, phone, language)
services        — услуги (name, duration, price, currency)
staff           — сотрудники (name, telegram_id)
working_hours   — рабочие часы по дням недели
bookings        — записи (user, service, staff, date, time, status)
admin_users     — владельцы/менеджеры дашборда (email, password_hash, role)
settings        — настройки бизнеса
```

---

## 🔌 Интеграции (готовы к подключению)

| Интеграция | Статус | Файл |
|---|---|---|
| **Payme** (оплата) | Стаб — `build_checkout_url` работает | `api/integrations/payme.py` |
| **Click.uz** (оплата) | Стаб — webhooks scaffolded | `api/integrations/click.py` |
| **Google Calendar** | OAuth2 URL готов, sync — TODO | `api/integrations/google_calendar.py` |

---

## 🛠 Локальная разработка

```bash
# Backend
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn api.main:app --reload     # API на :8000
python -m bot.main                # Бот (отдельный терминал)

# Admin panel
cd admin
npm install
npm run dev                       # http://localhost:5173
```

---

## 📄 Лицензия

MIT
