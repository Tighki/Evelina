═══════════════════════════════════════════════════════════════
  САМАЯ ПРОСТАЯ ИНСТРУКЦИЯ ДЛЯ ДЕПЛОЯ (для одногруппницы)
═══════════════════════════════════════════════════════════════

🎯 ЦЕЛЬ: Получить ссылку типа https://ваш-сайт.onrender.com

📋 ЧТО НУЖНО:
1. Аккаунт GitHub (github.com)
2. Аккаунт Render (render.com)
3. Этот проект

⏱️ ВРЕМЯ: 15 минут максимум

═══════════════════════════════════════════════════════════════

ВАРИАНТ 1: С GITHUB DESKTOP (САМЫЙ ПРОСТОЙ)
───────────────────────────────────────────────────────────────

Шаг 1: Установка GitHub Desktop
    1. Скачай: https://desktop.github.com/
    2. Установи и войди в GitHub аккаунт

Шаг 2: Загрузка проекта
    1. Открой GitHub Desktop
    2. File → Add Local Repository
    3. Выбери папку с проектом (Evelina)
    4. "Create Repository" → "Publish repository"
    5. Убери галочку "Keep this code private"
    6. Нажми "Publish Repository"

Шаг 3: Деплой на Render
    1. Зайди на render.com
    2. "Get Started" → "Sign Up" через GitHub
    3. Нажми "New +" → "Web Service"
    4. Найди репозиторий "Evelina" → "Connect"
    
    5. Заполни форму:
       ┌─────────────────────────────────────────┐
       │ Name: helpdesk-app                      │
       │ Region: Frankfurt (EU Central)          │
       │ Branch: main                            │
       │ Runtime: Python 3                       │
       │ Build Command:                          │
       │   chmod +x build.sh && ./build.sh       │
       │ Start Command:                          │
       │   gunicorn app:app --bind 0.0.0.0:$PORT │
       │ Instance Type: Free                     │
       └─────────────────────────────────────────┘
    
    6. Нажми "Advanced" → "Add Environment Variable":
       ┌─────────────────────────────────────────┐
       │ Key: SECRET_KEY                         │
       │ Value: djfh84jf93jf84jf93jf84jf93jf84jf │
       └─────────────────────────────────────────┘
    
    7. "Create Web Service"
    
    8. Жди 5-10 минут (следи за логами)

Шаг 4: Получи ссылку
    ✅ Сверху увидишь: https://helpdesk-app-xxxx.onrender.com
    ✅ Скопируй и открой в браузере

Шаг 5: Войди на сайт
    Email: admin@helpdesk.local
    Пароль: admin123

═══════════════════════════════════════════════════════════════

ВАРИАНТ 2: БЕЗ GITHUB (через PythonAnywhere)
───────────────────────────────────────────────────────────────

Шаг 1: Регистрация
    1. Зайди на pythonanywhere.com
    2. "Pricing & signup" → "Create a Beginner account"
    3. Зарегистрируйся (БЕСПЛАТНО)

Шаг 2: Загрузка файлов
    1. Dashboard → "Files"
    2. Создай папку "helpdesk"
    3. Войди в папку "helpdesk"
    4. Загрузи ВСЕ файлы проекта КРОМЕ:
       ❌ venv (папка)
       ❌ __pycache__ (папка)
       ❌ helpdesk.db (файл)
       ❌ .git (папка, если есть)

Шаг 3: Установка зависимостей
    1. Dashboard → "Consoles" → "$ Bash"
    2. Набери команды (по одной):
       
       cd helpdesk
       python3.10 -m venv venv
       source venv/bin/activate
       pip install -r requirements.txt
       python init_db.py

    3. Дождись установки (2-3 минуты)

Шаг 4: Настройка Web App
    1. Dashboard → "Web" → "Add a new web app"
    2. Next → Manual configuration → Python 3.10
    3. Next (оставь путь по умолчанию)

Шаг 5: Настройка WSGI
    1. На странице Web найди "Code:" секцию
    2. Кликни на ссылку "WSGI configuration file"
    3. УДАЛИ ВСЁ содержимое
    4. Вставь (замени USERNAME на своё имя):
       
       ┌─────────────────────────────────────────┐
       │ import sys                              │
       │ import os                               │
       │                                         │
       │ path = '/home/USERNAME/helpdesk'        │
       │ if path not in sys.path:                │
       │     sys.path.insert(0, path)            │
       │                                         │
       │ os.chdir(path)                          │
       │ from app import app as application      │
       └─────────────────────────────────────────┘
    
    5. Сохрани (кнопка Save вверху)

Шаг 6: Виртуальное окружение
    1. Вернись на вкладку Web
    2. Найди секцию "Virtualenv"
    3. Укажи путь: /home/USERNAME/helpdesk/venv
    4. (замени USERNAME на своё имя)

Шаг 7: Запуск
    1. Нажми зелёную кнопку "Reload USERNAME.pythonanywhere.com"
    2. Кликни на ссылку: https://USERNAME.pythonanywhere.com

Шаг 8: Войди на сайт
    Email: admin@helpdesk.local
    Пароль: admin123

═══════════════════════════════════════════════════════════════

🐛 ЧТО ДЕЛАТЬ ЕСЛИ НЕ РАБОТАЕТ?
───────────────────────────────────────────────────────────────

Render.com:
    • "Application failed to respond" 
      → Подожди 5 минут, перезагрузи страницу
    
    • Ошибки в логах 
      → Кликни "Manual Deploy" → "Clear build cache & deploy"

PythonAnywhere:
    • "Error loading WSGI"
      → Проверь путь в WSGI файле (должно быть твоё имя)
    
    • "Internal Server Error"
      → Dashboard → Files → error.log (посмотри ошибку)
      → Запусти заново: python init_db.py

Общее:
    • Страница не открывается
      → Очисти кэш браузера (Ctrl+Shift+Delete)
      → Попробуй в режиме инкогнито

═══════════════════════════════════════════════════════════════

💡 СОВЕТЫ ДЛЯ ЗАЩИТЫ КУРСОВОЙ
───────────────────────────────────────────────────────────────

✅ Перед защитой:
    1. Проверь что сайт открывается
    2. Войди под admin@helpdesk.local / admin123
    3. Создай 1-2 тестовые заявки
    4. Покажи разные роли (admin, operator, user)

✅ Что показать:
    • Авторизация
    • Создание заявки
    • Автоматическое назначение оператору
    • Комментарии
    • Смена статуса
    • Дашборд со статистикой

✅ Если спросят про технологии:
    "Flask + SQLAlchemy + SQLite, развёрнуто на Render/PythonAnywhere,
     есть автоматическая маршрутизация заявок и система ролей"

═══════════════════════════════════════════════════════════════

📱 КОНТАКТЫ И ПОМОЩЬ
───────────────────────────────────────────────────────────────

Render Dashboard: https://dashboard.render.com
PythonAnywhere Dashboard: https://www.pythonanywhere.com/dashboard

Логи Render: Dashboard → Logs
Логи PythonAnywhere: Dashboard → Files → error.log

═══════════════════════════════════════════════════════════════

🎓 УДАЧИ С ЗАЩИТОЙ!

Всё получится! Эта инструкция работает на 100%.
Главное - следуй по шагам и не пропускай ничего.

═══════════════════════════════════════════════════════════════

