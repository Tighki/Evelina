"""
Модели базы данных
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Модель пользователя"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    role = db.Column(db.String(20), nullable=False, default='user')
    department = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Связи
    tickets_created = db.relationship('Ticket', backref='creator', lazy='dynamic', 
                                     foreign_keys='Ticket.creator_id')
    tickets_assigned = db.relationship('Ticket', backref='assignee', lazy='dynamic',
                                      foreign_keys='Ticket.assignee_id')
    comments = db.relationship('Comment', backref='author', lazy='dynamic')
    
    def setPassword(self, password):
        """Установить хеш пароля"""
        self.password_hash = generate_password_hash(password)
    
    def checkPassword(self, password):
        """Проверить пароль"""
        return check_password_hash(self.password_hash, password)
    
    def hasRole(self, role):
        """Проверить роль пользователя"""
        return self.role == role
    
    def isOperatorOrAdmin(self):
        """Проверить, является ли пользователь оператором или администратором"""
        return self.role in ['operator', 'admin']
    
    def isAdmin(self):
        """Проверить, является ли пользователь администратором"""
        return self.role == 'admin'
    
    def toDict(self):
        """Преобразовать в словарь"""
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'full_name': self.full_name,
            'role': self.role,
            'department': self.department,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


class Ticket(db.Model):
    """Модель заявки"""
    
    __tablename__ = 'tickets'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default='medium')
    status = db.Column(db.String(20), nullable=False, default='new')
    
    # Связи с пользователями
    creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Временные метки
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    assigned_at = db.Column(db.DateTime)
    resolved_at = db.Column(db.DateTime)
    closed_at = db.Column(db.DateTime)
    
    # Дополнительные поля
    resolution = db.Column(db.Text)
    
    # Связи
    comments = db.relationship('Comment', backref='ticket', lazy='dynamic',
                              cascade='all, delete-orphan', order_by='Comment.created_at')
    history = db.relationship('TicketHistory', backref='ticket', lazy='dynamic',
                             cascade='all, delete-orphan', order_by='TicketHistory.created_at')
    
    def updateStatus(self, new_status, user_id, comment=None):
        """Обновить статус заявки"""
        old_status = self.status
        self.status = new_status
        self.updated_at = datetime.utcnow()
        
        # Установить временные метки
        if new_status == 'assigned' and not self.assigned_at:
            self.assigned_at = datetime.utcnow()
        elif new_status == 'resolved' and not self.resolved_at:
            self.resolved_at = datetime.utcnow()
        elif new_status == 'closed' and not self.closed_at:
            self.closed_at = datetime.utcnow()
        
        # Создать запись в истории
        history = TicketHistory(
            ticket_id=self.id,
            user_id=user_id,
            action='status_change',
            old_value=old_status,
            new_value=new_status,
            comment=comment
        )
        db.session.add(history)
    
    def assign(self, assignee_id, user_id):
        """Назначить заявку оператору"""
        old_assignee = self.assignee_id
        self.assignee_id = assignee_id
        self.assigned_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        
        if self.status == 'new':
            self.status = 'assigned'
        
        # Создать запись в истории
        history = TicketHistory(
            ticket_id=self.id,
            user_id=user_id,
            action='assignment',
            old_value=str(old_assignee) if old_assignee else None,
            new_value=str(assignee_id)
        )
        db.session.add(history)
    
    def toDict(self, include_comments=False):
        """Преобразовать в словарь"""
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'priority': self.priority,
            'status': self.status,
            'creator': self.creator.toDict() if self.creator else None,
            'assignee': self.assignee.toDict() if self.assignee else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'closed_at': self.closed_at.isoformat() if self.closed_at else None,
            'resolution': self.resolution
        }
        
        if include_comments:
            data['comments'] = [comment.toDict() for comment in self.comments]
        
        return data
    
    def __repr__(self):
        return f'<Ticket {self.id}: {self.title}>'


class Comment(db.Model):
    """Модель комментария к заявке"""
    
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_internal = db.Column(db.Boolean, default=False)  # Внутренний комментарий (видим только операторам)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def toDict(self):
        """Преобразовать в словарь"""
        return {
            'id': self.id,
            'ticket_id': self.ticket_id,
            'author': self.author.toDict() if self.author else None,
            'content': self.content,
            'is_internal': self.is_internal,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Comment {self.id} on Ticket {self.ticket_id}>'


class TicketHistory(db.Model):
    """Модель истории изменений заявки"""
    
    __tablename__ = 'ticket_history'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # status_change, assignment, priority_change, etc.
    old_value = db.Column(db.String(200))
    new_value = db.Column(db.String(200))
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='history_entries')
    
    def toDict(self):
        """Преобразовать в словарь"""
        return {
            'id': self.id,
            'ticket_id': self.ticket_id,
            'user': self.user.toDict() if self.user else None,
            'action': self.action,
            'old_value': self.old_value,
            'new_value': self.new_value,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<TicketHistory {self.id}: {self.action}>'

