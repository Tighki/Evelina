"""
Конфигурация приложения
"""
import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Базовая конфигурация приложения"""
    
    # Секретный ключ для сессий и CSRF защиты
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # База данных
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI') or \
        f'sqlite:///{os.path.join(basedir, "helpdesk.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Сессии
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'False') == 'True'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Приложение
    TICKETS_PER_PAGE = 10
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB максимальный размер файла
    
    # Роли пользователей
    ROLES = {
        'user': 'Пользователь',
        'operator': 'Оператор',
        'admin': 'Администратор'
    }
    
    # Статусы заявок
    TICKET_STATUSES = {
        'new': 'Новая',
        'assigned': 'Назначена',
        'in_progress': 'В работе',
        'waiting': 'Ожидание',
        'resolved': 'Решена',
        'closed': 'Закрыта'
    }
    
    # Приоритеты заявок
    TICKET_PRIORITIES = {
        'low': 'Низкий',
        'medium': 'Средний',
        'high': 'Высокий',
        'critical': 'Критический'
    }
    
    # Категории заявок для автоматической маршрутизации
    TICKET_CATEGORIES = {
        'hardware': 'Оборудование',
        'software': 'Программное обеспечение',
        'network': 'Сеть',
        'access': 'Доступ',
        'other': 'Другое'
    }

