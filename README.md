# 🚀 WhatsApp Automation API - Полная система

Полнофункциональная система автоматизации WhatsApp сообщений с React TypeScript фронтендом и FastAPI бэкендом.

## 📋 Описание проекта

Система автоматически отправляет WhatsApp сообщения клиентам на основе входящих звонков из Binotel. Включает два основных workflow:

### 🔄 Workflow 1: Захват звонков
- Проверяет новые звонки каждые 5 минут
- Отправляет первое сообщение новым клиентам
- Сохраняет данные в Google Sheets

### 🔄 Workflow 2: Повторные сообщения
- Ежедневно в 10:00 проверяет клиентов
- Отправляет второе сообщение через 15 дней
- Отправляет третье сообщение через 30 дней

## 🏗 Архитектура

```
apiapi-order/
├── app/                    # FastAPI бэкенд
│   ├── api/               # API endpoints
│   ├── services/          # Бизнес-логика
│   ├── workflows/         # Автоматические процессы
│   ├── models.py          # Pydantic модели
│   └── config.py          # Конфигурация
├── frontend/              # React TypeScript фронтенд
│   ├── src/
│   │   ├── components/    # React компоненты
│   │   ├── services/      # API сервисы
│   │   └── types/         # TypeScript типы
│   └── public/            # Статические файлы
├── .env                   # Переменные окружения
├── requirements.txt       # Python зависимости
└── README.md             # Документация
```

## 🚀 Быстрый старт

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd apiapi-order
```

### 2. Настройка бэкенда
```bash
# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows

# Установка зависимостей
pip install -r requirements.txt

# Настройка .env файла
cp .env.example .env
# Отредактируйте .env с вашими API ключами

# Запуск бэкенда
python3 main.py
```

### 3. Настройка фронтенда
```bash
# Переход в папку фронтенда
cd frontend

# Установка зависимостей
npm install

# Запуск фронтенда
npm start
```

### 4. Доступ к системе
- **Бэкенд API**: http://localhost:8000
- **Фронтенд**: http://localhost:3000
- **API документация**: http://localhost:8000/docs

## 🔧 Конфигурация

### Переменные окружения (.env)
```env
# Binotel API
BINOTEL_API_KEY=your_api_key
BINOTEL_SECRET=your_secret
BINOTEL_COMPANY_ID=your_company_id
BINOTEL_IP=your_ip_address
BINOTEL_BASE_URL=https://api.binotel.com/api/4.0

# WhatsApp API
WHATSAPP_API_KEY=your_whatsapp_api_key
WHATSAPP_PHONE_NUMBER=your_phone_number

# Google Sheets
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id

# Приложение
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=False
```

### Google Sheets настройка
1. Создайте проект в Google Cloud Console
2. Включите Google Sheets API
3. Создайте Service Account
4. Скачайте `credentials.json`
5. Поместите файл в корень проекта
6. Предоставьте доступ к таблице для service account email

## 📊 Возможности системы

### 🔌 API Endpoints
- `GET /api/v1/health` - Проверка здоровья системы
- `GET /api/v1/stats` - Статистика системы
- `GET /api/v1/clients` - Управление клиентами
- `POST /api/v1/whatsapp/send` - Отправка сообщений
- `POST /api/v1/workflow1/run` - Запуск Workflow 1
- `POST /api/v1/workflow2/run` - Запуск Workflow 2

### 🎨 Фронтенд возможности
- **Dashboard** - Мониторинг системы в реальном времени
- **Клиенты** - Управление базой клиентов
- **WhatsApp** - Отправка сообщений с шаблонами
- **Workflows** - Ручное управление автоматическими процессами

### 🔄 Автоматические процессы
- **Workflow 1**: Каждые 5 минут проверяет новые звонки
- **Workflow 2**: Ежедневно в 10:00 отправляет повторные сообщения
- **Логирование**: Все действия записываются в логи
- **Обработка ошибок**: Graceful handling ошибок

## 🛠 Технологический стек

### Бэкенд
- **FastAPI** - Современный Python веб-фреймворк
- **Pydantic** - Валидация данных
- **httpx** - Асинхронный HTTP клиент
- **gspread** - Google Sheets API
- **schedule** - Планировщик задач
- **websockets** - WebSocket поддержка

### Фронтенд
- **React 18** - UI библиотека
- **TypeScript** - Типизированный JavaScript
- **Tailwind CSS** - Utility-first CSS
- **React Router** - Навигация
- **Axios** - HTTP клиент
- **Lucide React** - Иконки

### Интеграции
- **Binotel API 4.0** - CRM и звонки
- **360dialog WhatsApp API** - Отправка сообщений
- **Google Sheets API** - База данных
- **WebSocket** - Реальное время

## 📈 Мониторинг и логирование

### Логи
- Все API запросы логируются
- Ошибки записываются с деталями
- Workflow выполнение отслеживается
- WhatsApp отправки логируются

### Метрики
- Количество обработанных звонков
- Количество отправленных сообщений
- Статус всех сервисов
- Время выполнения workflows

## 🔒 Безопасность

### API Безопасность
- CORS настройки
- Валидация входных данных
- Обработка ошибок
- Rate limiting (готово к добавлению)

### Данные
- Безопасное хранение API ключей
- Шифрование чувствительных данных
- Логирование доступа
- Резервное копирование Google Sheets

## 🚀 Развертывание

### Локальное развертывание
```bash
# Бэкенд
python3 main.py

# Фронтенд
cd frontend && npm start
```

### Продакшен развертывание
```bash
# Используйте systemd для бэкенда
sudo systemctl start whatsapp-automation

# Фронтенд на nginx
npm run build
# Загрузите build/ на сервер
```

### Docker развертывание
```dockerfile
# Бэкенд
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python3", "main.py"]

# Фронтенд
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

## 📞 Поддержка

### Устранение неполадок
1. **API не отвечает**: Проверьте логи бэкенда
2. **WhatsApp не отправляет**: Проверьте API ключ
3. **Google Sheets ошибки**: Проверьте credentials.json
4. **Binotel 403**: Проверьте IP whitelist

### Полезные команды
```bash
# Проверка здоровья системы
curl http://localhost:8000/api/v1/health

# Тест WhatsApp
curl -X POST http://localhost:8000/api/v1/whatsapp/send \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "77059788555", "message": "test"}'

# Запуск workflow вручную
curl -X POST http://localhost:8000/api/v1/workflow1/run
```

## 📚 Документация

- [DEPLOYMENT.md](DEPLOYMENT.md) - Инструкции по развертыванию
- [PRODUCTION_STATUS.md](PRODUCTION_STATUS.md) - Статус системы
- [frontend/README.md](frontend/README.md) - Документация фронтенда

## 🤝 Разработка

### Добавление новых функций
1. Создайте API endpoint в `app/api/routes.py`
2. Добавьте сервис в `app/services/`
3. Создайте React компонент в `frontend/src/components/`
4. Добавьте типы в `frontend/src/types/`
5. Обновите навигацию

### Тестирование
```bash
# Бэкенд тесты
python -m pytest

# Фронтенд тесты
cd frontend && npm test
```

## 📄 Лицензия

MIT License - см. файл LICENSE для деталей.

---

# 🎉 **СИСТЕМА ГОТОВА К ПРОДАКШЕНУ!**

**Все компоненты протестированы и работают с реальными данными.**
**Автоматические workflows настроены и функционируют.**
**Современный React фронтенд готов к использованию.**

**Можно запускать в продакшене! 🚀** 