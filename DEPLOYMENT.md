# 🚀 Развертывание WhatsApp Automation API в продакшене

## 📋 Требования

### Системные требования:
- **Python 3.11+**
- **pip** для установки зависимостей
- **Git** для клонирования репозитория
- **Доступ к интернету** для API запросов

### Файлы конфигурации:
- ✅ `.env` - настройки окружения
- ✅ `credentials.json` - Google Sheets API ключи
- ✅ `requirements.txt` - Python зависимости

## 🔧 Установка на сервере

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd apiapi-order
```

### 2. Создание виртуального окружения
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка конфигурации
```bash
# Скопируйте .env файл
cp .env.example .env

# Отредактируйте настройки
nano .env
```

### 5. Загрузка Google Sheets credentials
```bash
# Поместите credentials.json в корневую папку проекта
# Убедитесь, что файл имеет правильные права доступа
chmod 600 credentials.json
```

## 🏃‍♂️ Запуск в продакшене

### Вариант 1: Прямой запуск
```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Запустите приложение
python3 main.py
```

### Вариант 2: Запуск в фоне (nohup)
```bash
# Запуск в фоне с логированием
nohup python3 main.py > app.log 2>&1 &

# Проверка процесса
ps aux | grep python3

# Просмотр логов
tail -f app.log
```

### Вариант 3: Systemd сервис (рекомендуется)
```bash
# Создайте файл сервиса
sudo nano /etc/systemd/system/whatsapp-automation.service
```

Содержимое файла сервиса:
```ini
[Unit]
Description=WhatsApp Automation API
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/apiapi-order
Environment=PATH=/path/to/apiapi-order/venv/bin
ExecStart=/path/to/apiapi-order/venv/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Запуск сервиса:
```bash
# Перезагрузите systemd
sudo systemctl daemon-reload

# Включите автозапуск
sudo systemctl enable whatsapp-automation

# Запустите сервис
sudo systemctl start whatsapp-automation

# Проверьте статус
sudo systemctl status whatsapp-automation
```

## 🔍 Мониторинг

### Проверка здоровья системы
```bash
curl http://localhost:8000/api/v1/health
```

### Просмотр логов
```bash
# Если используете systemd
sudo journalctl -u whatsapp-automation -f

# Если используете nohup
tail -f app.log
```

### Проверка API endpoints
```bash
# Статистика системы
curl http://localhost:8000/api/v1/stats

# Список клиентов
curl http://localhost:8000/api/v1/clients

# Тест Binotel API
curl http://localhost:8000/api/v1/binotel/test
```

## ⚙️ Настройка автоматических задач

### Cron для дополнительных задач
```bash
# Откройте crontab
crontab -e

# Добавьте задачи (примеры)
# Каждые 5 минут проверять здоровье системы
*/5 * * * * curl -f http://localhost:8000/api/v1/health || echo "API down" | mail -s "API Alert" admin@example.com

# Ежедневное резервное копирование Google Sheets
0 2 * * * /path/to/backup-script.sh
```

## 🔒 Безопасность

### Firewall настройки
```bash
# Откройте только необходимые порты
sudo ufw allow 8000/tcp  # API порт
sudo ufw enable
```

### SSL сертификат (опционально)
```bash
# Установите nginx как reverse proxy
sudo apt install nginx

# Настройте SSL с Let's Encrypt
sudo certbot --nginx -d your-domain.com
```

## 📊 Мониторинг производительности

### Проверка использования ресурсов
```bash
# Использование памяти
ps aux | grep python3

# Использование CPU
top -p $(pgrep python3)

# Логи в реальном времени
tail -f app.log | grep -E "(ERROR|WARNING|INFO)"
```

## 🚨 Устранение неполадок

### Частые проблемы:

1. **Ошибка подключения к Binotel API**
   ```bash
   # Проверьте IP в белом списке
   curl -X GET "http://localhost:8000/api/v1/binotel/test"
   ```

2. **Ошибка Google Sheets**
   ```bash
   # Проверьте credentials.json
   ls -la credentials.json
   
   # Проверьте права доступа к таблице
   python3 test_google_sheets.py
   ```

3. **Ошибка WhatsApp API**
   ```bash
   # Проверьте API ключ
   curl -X POST "http://localhost:8000/api/v1/whatsapp/send" \
     -H "Content-Type: application/json" \
     -d '{"phone_number": "77059788555", "message": "test"}'
   ```

### Перезапуск сервиса
```bash
# Если используете systemd
sudo systemctl restart whatsapp-automation

# Если используете nohup
pkill -f "python3 main.py"
nohup python3 main.py > app.log 2>&1 &
```

## 📈 Масштабирование

### Для высоких нагрузок:
1. **Используйте Gunicorn** вместо встроенного сервера
2. **Настройте nginx** как reverse proxy
3. **Добавьте мониторинг** (Prometheus + Grafana)
4. **Настройте логирование** в файлы

### Пример с Gunicorn:
```bash
pip install gunicorn

# Запуск с Gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

## ✅ Чек-лист развертывания

- [ ] Установлены все зависимости
- [ ] Настроен `.env` файл
- [ ] Загружен `credentials.json`
- [ ] Проверены API ключи
- [ ] Настроен firewall
- [ ] Запущен сервис
- [ ] Проверено здоровье системы
- [ ] Настроен мониторинг
- [ ] Протестированы workflows

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи: `tail -f app.log`
2. Проверьте статус: `curl http://localhost:8000/api/v1/health`
3. Проверьте конфигурацию: `cat .env`
4. Обратитесь к документации API

---

**Система готова к продакшену! 🎉** 