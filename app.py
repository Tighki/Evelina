"""
Главный модуль приложения Flask
"""
import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.exceptions import HTTPException

from config import Config
from models import db, User, Ticket, Comment, TicketHistory
from auth import initAuth, loginRequired, operatorRequired, adminRequired
from routing_engine import RoutingEngine

# Создание приложения
app = Flask(__name__)
app.config.from_object(Config)

# Инициализация расширений
db.init_app(app)
initAuth(app)


# ============================================================================
# ОБРАБОТЧИКИ ОШИБОК
# ============================================================================

@app.errorhandler(404)
def notFound(error):
    """Обработчик ошибки 404"""
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Ресурс не найден'}), 404
    return render_template('404.html'), 404


@app.errorhandler(500)
def internalError(error):
    """Обработчик ошибки 500"""
    db.session.rollback()
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Внутренняя ошибка сервера'}), 500
    return render_template('500.html'), 500


@app.errorhandler(Exception)
def handleException(e):
    """Обработчик всех исключений"""
    if isinstance(e, HTTPException):
        return e
    
    db.session.rollback()
    app.logger.error(f'Необработанное исключение: {str(e)}')
    
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Произошла ошибка'}), 500
    return render_template('500.html'), 500


# ============================================================================
# МАРШРУТЫ АУТЕНТИФИКАЦИИ
# ============================================================================

@app.route('/')
def index():
    """Главная страница"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница входа"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.checkPassword(password):
            if not user.is_active:
                flash('Ваша учетная запись отключена', 'danger')
                return render_template('login.html')
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user, remember=remember)
            flash(f'Добро пожаловать, {user.full_name}!', 'success')
            
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        
        flash('Неверный email или пароль', 'danger')
    
    return render_template('login.html')


@app.route('/logout')
@loginRequired
def logout():
    """Выход из системы"""
    logout_user()
    flash('Вы успешно вышли из системы', 'info')
    return redirect(url_for('login'))


# ============================================================================
# ОСНОВНЫЕ МАРШРУТЫ
# ============================================================================

@app.route('/dashboard')
@loginRequired
def dashboard():
    """Главная панель"""
    # Статистика для текущего пользователя
    if current_user.isOperatorOrAdmin():
        # Для операторов и администраторов
        my_tickets = Ticket.query.filter_by(assignee_id=current_user.id).all()
        unassigned_tickets = Ticket.query.filter_by(assignee_id=None, status='new').all()
        
        stats = {
            'my_active': len([t for t in my_tickets if t.status in ['assigned', 'in_progress', 'waiting']]),
            'my_total': len(my_tickets),
            'unassigned': len(unassigned_tickets),
            'total_open': Ticket.query.filter(Ticket.status.in_(['new', 'assigned', 'in_progress', 'waiting'])).count()
        }
        
        recent_tickets = Ticket.query.order_by(Ticket.created_at.desc()).limit(10).all()
    else:
        # Для обычных пользователей
        my_tickets = Ticket.query.filter_by(creator_id=current_user.id).all()
        
        stats = {
            'total': len(my_tickets),
            'open': len([t for t in my_tickets if t.status not in ['resolved', 'closed']]),
            'resolved': len([t for t in my_tickets if t.status in ['resolved', 'closed']])
        }
        
        recent_tickets = my_tickets[:10]
    
    return render_template('dashboard.html', stats=stats, recent_tickets=recent_tickets)


@app.route('/tickets')
@loginRequired
def ticketList():
    """Список заявок"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    category = request.args.get('category', 'all')
    
    query = Ticket.query
    
    # Фильтрация для обычных пользователей
    if not current_user.isOperatorOrAdmin():
        query = query.filter_by(creator_id=current_user.id)
    
    # Фильтр по статусу
    if status != 'all':
        query = query.filter_by(status=status)
    
    # Фильтр по категории
    if category != 'all':
        query = query.filter_by(category=category)
    
    # Пагинация
    tickets = query.order_by(Ticket.created_at.desc()).paginate(
        page=page, 
        per_page=app.config['TICKETS_PER_PAGE'],
        error_out=False
    )
    
    return render_template('tickets.html', tickets=tickets, status=status, category=category)


@app.route('/tickets/<int:ticket_id>')
@loginRequired
def ticketDetail(ticket_id):
    """Детали заявки"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Проверка прав доступа
    if not current_user.isOperatorOrAdmin() and ticket.creator_id != current_user.id:
        flash('У вас нет доступа к этой заявке', 'danger')
        return redirect(url_for('ticketList'))
    
    # Получить комментарии
    if current_user.isOperatorOrAdmin():
        comments = ticket.comments.all()
    else:
        comments = ticket.comments.filter_by(is_internal=False).all()
    
    # Получить историю
    history = ticket.history.all()
    
    return render_template('ticket_detail.html', ticket=ticket, comments=comments, history=history)


@app.route('/tickets/new', methods=['GET', 'POST'])
@loginRequired
def createTicket():
    """Создание новой заявки"""
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category', 'other')
        priority = request.form.get('priority', 'medium')
        
        if not title or not description:
            flash('Заполните все обязательные поля', 'danger')
            return render_template('ticket_create.html')
        
        # Создать заявку
        ticket = Ticket(
            title=title,
            description=description,
            category=category,
            priority=priority,
            creator_id=current_user.id,
            status='new'
        )
        
        db.session.add(ticket)
        db.session.flush()
        
        # Автоматическая маршрутизация
        operator = RoutingEngine.autoRouteTicket(ticket, db.session)
        if operator:
            ticket.assign(operator.id, current_user.id)
            flash(f'Заявка создана и назначена оператору {operator.full_name}', 'success')
        else:
            flash('Заявка создана и ожидает назначения', 'success')
        
        db.session.commit()
        
        return redirect(url_for('ticketDetail', ticket_id=ticket.id))
    
    return render_template('ticket_create.html')


# ============================================================================
# API МАРШРУТЫ
# ============================================================================

@app.route('/api/tickets', methods=['GET'])
@loginRequired
def apiGetTickets():
    """API: Получить список заявок"""
    query = Ticket.query
    
    # Фильтрация для обычных пользователей
    if not current_user.isOperatorOrAdmin():
        query = query.filter_by(creator_id=current_user.id)
    
    # Фильтры
    status = request.args.get('status')
    if status:
        query = query.filter_by(status=status)
    
    category = request.args.get('category')
    if category:
        query = query.filter_by(category=category)
    
    assignee_id = request.args.get('assignee_id')
    if assignee_id and current_user.isOperatorOrAdmin():
        query = query.filter_by(assignee_id=assignee_id)
    
    tickets = query.order_by(Ticket.created_at.desc()).all()
    
    return jsonify({
        'tickets': [ticket.toDict() for ticket in tickets]
    })


@app.route('/api/tickets/<int:ticket_id>', methods=['GET'])
@loginRequired
def apiGetTicket(ticket_id):
    """API: Получить заявку по ID"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Проверка прав доступа
    if not current_user.isOperatorOrAdmin() and ticket.creator_id != current_user.id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    return jsonify(ticket.toDict(include_comments=True))


@app.route('/api/tickets/<int:ticket_id>/status', methods=['PUT'])
@loginRequired
def apiUpdateTicketStatus(ticket_id):
    """API: Обновить статус заявки"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Проверка прав
    if not current_user.isOperatorOrAdmin() and ticket.creator_id != current_user.id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    data = request.get_json()
    new_status = data.get('status')
    comment = data.get('comment')
    
    if new_status not in app.config['TICKET_STATUSES']:
        return jsonify({'error': 'Неверный статус'}), 400
    
    ticket.updateStatus(new_status, current_user.id, comment)
    db.session.commit()
    
    return jsonify({
        'message': 'Статус обновлен',
        'ticket': ticket.toDict()
    })


@app.route('/api/tickets/<int:ticket_id>/assign', methods=['POST'])
@operatorRequired
def apiAssignTicket(ticket_id):
    """API: Назначить заявку оператору"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    data = request.get_json()
    assignee_id = data.get('assignee_id')
    
    if not assignee_id:
        return jsonify({'error': 'Укажите ID оператора'}), 400
    
    operator = User.query.get(assignee_id)
    if not operator or not operator.isOperatorOrAdmin():
        return jsonify({'error': 'Неверный оператор'}), 400
    
    ticket.assign(assignee_id, current_user.id)
    db.session.commit()
    
    return jsonify({
        'message': 'Заявка назначена',
        'ticket': ticket.toDict()
    })


@app.route('/api/tickets/<int:ticket_id>/comments', methods=['POST'])
@loginRequired
def apiAddComment(ticket_id):
    """API: Добавить комментарий к заявке"""
    ticket = Ticket.query.get_or_404(ticket_id)
    
    # Проверка прав доступа
    if not current_user.isOperatorOrAdmin() and ticket.creator_id != current_user.id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    data = request.get_json()
    content = data.get('content')
    is_internal = data.get('is_internal', False)
    
    if not content:
        return jsonify({'error': 'Содержание комментария не может быть пустым'}), 400
    
    # Только операторы могут создавать внутренние комментарии
    if is_internal and not current_user.isOperatorOrAdmin():
        is_internal = False
    
    comment = Comment(
        ticket_id=ticket_id,
        author_id=current_user.id,
        content=content,
        is_internal=is_internal
    )
    
    db.session.add(comment)
    db.session.commit()
    
    return jsonify({
        'message': 'Комментарий добавлен',
        'comment': comment.toDict()
    }), 201


@app.route('/api/statistics')
@operatorRequired
def apiStatistics():
    """API: Получить статистику"""
    from sqlalchemy import func
    
    # Общая статистика
    total_tickets = Ticket.query.count()
    open_tickets = Ticket.query.filter(Ticket.status.in_(['new', 'assigned', 'in_progress', 'waiting'])).count()
    resolved_tickets = Ticket.query.filter(Ticket.status.in_(['resolved', 'closed'])).count()
    
    # Статистика по категориям с названиями
    categories_data = db.session.query(
        Ticket.category,
        func.count(Ticket.id)
    ).group_by(Ticket.category).all()
    
    categories = {
        app.config['TICKET_CATEGORIES'].get(cat, cat): count 
        for cat, count in categories_data
    }
    
    # Статистика по приоритетам с названиями
    priorities_data = db.session.query(
        Ticket.priority,
        func.count(Ticket.id)
    ).group_by(Ticket.priority).all()
    
    priorities = {
        app.config['TICKET_PRIORITIES'].get(pri, pri): count 
        for pri, count in priorities_data
    }
    
    # Статистика по статусам
    statuses_data = db.session.query(
        Ticket.status,
        func.count(Ticket.id)
    ).group_by(Ticket.status).all()
    
    statuses = {
        app.config['TICKET_STATUSES'].get(status, status): count 
        for status, count in statuses_data
    }
    
    # Статистика операторов
    operator_stats = RoutingEngine.getRoutingStatistics(db.session)
    
    # Средн время решения
    avg_resolution_time = db.session.query(
        func.avg(func.julianday(Ticket.resolved_at) - func.julianday(Ticket.created_at))
    ).filter(Ticket.resolved_at.isnot(None)).scalar() or 0
    
    return jsonify({
        'summary': {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'resolved_tickets': resolved_tickets,
            'resolution_rate': round((resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0, 1),
            'avg_resolution_days': round(avg_resolution_time, 1)
        },
        'by_category': categories,
        'by_priority': priorities,
        'by_status': statuses,
        'operators': operator_stats
    })


@app.route('/api/users')
@adminRequired
def apiGetUsers():
    """API: Получить список пользователей"""
    users = User.query.all()
    return jsonify({
        'users': [user.toDict() for user in users]
    })


# ============================================================================
# АДМИНИСТРАТИВНЫЕ МАРШРУТЫ
# ============================================================================

@app.route('/admin')
@adminRequired
def adminPanel():
    """Административная панель"""
    users_count = User.query.count()
    tickets_count = Ticket.query.count()
    operators_count = User.query.filter(User.role.in_(['operator', 'admin'])).count()
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    
    return render_template('admin.html', 
                         users_count=users_count,
                         tickets_count=tickets_count,
                         operators_count=operators_count,
                         recent_users=recent_users)


@app.route('/admin/users')
@adminRequired
def adminUsers():
    """Управление пользователями"""
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin_users.html', users=users)


# ============================================================================
# КОНТЕКСТ ШАБЛОНОВ
# ============================================================================

@app.context_processor
def injectConfig():
    """Добавить конфигурацию в контекст шаблонов"""
    return {
        'TICKET_STATUSES': app.config['TICKET_STATUSES'],
        'TICKET_PRIORITIES': app.config['TICKET_PRIORITIES'],
        'TICKET_CATEGORIES': app.config['TICKET_CATEGORIES'],
        'ROLES': app.config['ROLES']
    }


# ============================================================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)

