# Инструкция по запуску и деплою

## Локальный запуск

```bash
cd ambulance_project

# Активировать виртуальное окружение (если есть)
# venv\Scripts\activate  (Windows)
# source venv/bin/activate  (Linux)

# Запуск сервера
python3 manage.py runserver
```

Открыть: http://127.0.0.1:8000/

---

## Использование камеры телефона (IP Camera)

### Вариант 1: IP WebCam (Android)
1. Скачай приложение **IP WebCam** из Google Play
2. Запусти приложение
3. Прокрути вниз до "Настройки видео" - выбери разрешение 1280x720
4. Нажни "Запустить сервер"
5. Скопируй URL (например: http://192.168.1.100:8080)
6. Введи URL в поле на сайте и нажми "Connect IP Camera"

### Вариант 2: DroidCam (Android/iOS)
1. Скачай **DroidCam** на телефон
2. Установи DroidCam Client на компьютер
3. Подключи по WiFi - получишь URL вида http://192.168.1.X:4747/video

---

## Деплой на сервер (Linux)

### Требования:
- Ubuntu 20.04+ / Debian 10+
- Python 3.8+
- Nginx
- Git

### Шаг 1: Установка на сервере

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и зависимостей
sudo apt install python3 python3-pip python3-venv git nginx -y

# Клонирование проекта
git clone <твой-репозиторий> /var/www/ambulance_project
cd /var/www/ambulance_project

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### Шаг 2: Настройка переменных окружения

```bash
cp .env.example .env
nano .env
```

Измени:
```
DEBUG=False
SECRET_KEY=твой-секретный-ключ
ALLOWED_HOSTS=твой-домен.com,www.твой-домен.com
```

### Шаг 3: Настройка Gunic
pip install gunicornorn

```bash

# Тест запуска
gunicorn --bind 0.0.0.0:8000 ambulance_project.wsgi:application
```

### Шаг 4: Настройка systemd

```bash
sudo nano /etc/systemd/system/ambulance.service
```

Содержимое:
```ini
[Unit]
Description=Ambulance Detector
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/ambulance_project
Environment="PATH=/var/www/ambulance_project/venv/bin"
ExecStart=/var/www/ambulance_project/venv/bin/gunicorn --workers 3 --bind unix:/var/www/ambulance_project/ambulance.sock ambulance_project.wsgi:application

[Install]
WantedBy=multi-user.target
```

Запуск:
```bash
sudo systemctl enable ambulance
sudo systemctl start ambulance
```

### Шаг 5: Настройка Nginx

```bash
sudo nano /etc/nginx/sites-available/ambulance
```

Содержимое:
```nginx
server {
    listen 80;
    server_name твой-домен.com;

    location / {
        proxy_pass http://unix:/var/www/ambulance_project/ambulance.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static/ {
        alias /var/www/ambulance_project/static/;
    }

    location /media/ {
        alias /var/www/ambulance_project/media/;
    }
}
```

Активация:
```bash
sudo ln -s /etc/nginx/sites-available/ambulance /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Шаг 6: SSL (HTTPS) - Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d твой-домен.com
```

---

## Команды управления

```bash
# Перезапуск
sudo systemctl restart ambulance

# Логи
sudo journalctl -u ambulance -f

# Остановка
sudo systemctl stop ambulance
```

---

## Структура файлов на продакшене

```
/var/www/ambulance_project/
├── manage.py
├── requirements.txt
├── .env
├── ml_models/
│   └── ambulance_yolov8.pt
├── detector/
├── ambulance_project/
└── venv/
```

---

## Troubleshooting

### Камера не работает
- Проверь что камера не занята другим приложением
- Для IP камеры убедись что сервер и телефон в одной сети

### Модель не загружается
- Проверь что файл `ml_models/ambulance_yolov8.pt` существует
- Проверь логи: `sudo journalctl -u ambulance`

### Ошибка 502
- Проверь статус gunicorn: `sudo systemctl status ambulance`
- Проверь логи: `sudo journalctl -u ambulance -n 50`
