"""
Модуль аутентификации и авторизации
"""
from functools import wraps
from flask import redirect, url_for, flash, request
from flask_login import LoginManager, current_user

login_manager = LoginManager()


def initAuth(app):
    """Инициализировать систему аутентификации"""
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Пожалуйста, войдите в систему для доступа к этой странице'
    login_manager.login_message_category = 'info'


@login_manager.user_loader
def loadUser(user_id):
    """Загрузить пользователя по ID"""
    from models import User
    return User.query.get(int(user_id))


def loginRequired(f):
    """Декоратор для проверки авторизации"""
    @wraps(f)
    def decoratedFunction(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Требуется авторизация', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decoratedFunction


def roleRequired(*roles):
    """
    Декоратор для проверки роли пользователя
    
    Args:
        roles: Список разрешенных ролей
    """
    def decorator(f):
        @wraps(f)
        def decoratedFunction(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Требуется авторизация', 'warning')
                return redirect(url_for('login', next=request.url))
            
            if current_user.role not in roles:
                flash('У вас нет прав для доступа к этой странице', 'danger')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decoratedFunction
    return decorator


def operatorRequired(f):
    """Декоратор для проверки прав оператора или администратора"""
    @wraps(f)
    def decoratedFunction(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Требуется авторизация', 'warning')
            return redirect(url_for('login', next=request.url))
        
        if not current_user.isOperatorOrAdmin():
            flash('Доступ только для операторов', 'danger')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decoratedFunction


def adminRequired(f):
    """Декоратор для проверки прав администратора"""
    @wraps(f)
    def decoratedFunction(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Требуется авторизация', 'warning')
            return redirect(url_for('login', next=request.url))
        
        if not current_user.isAdmin():
            flash('Доступ только для администраторов', 'danger')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decoratedFunction

