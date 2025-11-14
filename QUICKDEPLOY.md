# ⚡ БЫСТРЫЙ ДЕПЛОЙ (5 минут)

## Самый простой способ - через Render.com

### Шаг 1: GitHub (2 минуты)

Если у вас НЕТ Git:
1. Скачайте [GitHub Desktop](https://desktop.github.com/)
2. Установите и войдите
3. File → Add Local Repository → выберите папку проекта
4. Publish repository (сделайте Public)

Если есть Git в командной строке:
```bash
git init
git add .
git commit -m "Deploy helpdesk"
git remote add origin https://github.com/ВАШ_USERNAME/helpdesk.git
git push -u origin main
```

### Шаг 2: Render.com (3 минуты)

1. **Регистрация**: [render.com](https://render.com) → Sign Up через GitHub
2. **Создание**: New + → Web Service → выберите репозиторий
3. **Настройка**:
   ```
   Build Command: chmod +x build.sh && ./build.sh
   Start Command: gunicorn app:app --bind 0.0.0.0:$PORT
   ```
4. **Environment Variables** (кнопка Advanced):
   ```
   SECRET_KEY = djfh84jf93jf84jf93jf84jf93jf84jf  (любая длинная строка)
   ```
5. **Create Web Service**

### Шаг 3: Готово! ✅

Через 5-10 минут получите ссылку:
```
https://ваш-проект.onrender.com
```

**Логин для демо:**
- Email: `admin@helpdesk.local`
- Пароль: `admin123`

---

## Альтернатива БЕЗ GitHub - PythonAnywhere

### Если не хотите возиться с Git:

1. **Регистрация**: [pythonanywhere.com](https://pythonanywhere.com) → Create Beginner account
2. **Загрузка**: Files → Upload → загрузите все файлы (кроме venv, __pycache__)
3. **Консоль**: Bash console →
   ```bash
   cd helpdesk
   python3.10 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python init_db.py
   ```
4. **Web App**: Web → Add new web app → Flask → Python 3.10
5. **WSGI файл** (откройте по ссылке):
   ```python
   import sys
   path = '/home/USERNAME/helpdesk'
   if path not in sys.path:
       sys.path.insert(0, path)
   
   from app import app as application
   ```
6. **Reload** → откройте `https://USERNAME.pythonanywhere.com`

---

## 🆘 Проблемы?

**"Application failed to respond"** → Подождите 5 минут, бесплатные сервера медленно стартуют

**"Internal Server Error"** → Проверьте логи в Render Dashboard → Logs

**"Database locked"** → Перезапустите сервис (Manual Deploy → Clear build cache)

---

## 🎯 Для курсовой достаточно:

1. ✅ Рабочая ссылка
2. ✅ Вход в систему (admin@helpdesk.local / admin123)
3. ✅ Создание заявки
4. ✅ Демо функционала

**Все это работает "из коробки"!**

