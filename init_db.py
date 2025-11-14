"""
Скрипт инициализации базы данных
"""
from app import app
from models import db, User, Ticket, Comment, TicketHistory
from datetime import datetime


def initDatabase():
    """Инициализировать базу данных и создать тестовые данные"""
    
    with app.app_context():
        # Удалить существующие таблицы и создать новые
        print("Создание таблиц базы данных...")
        db.drop_all()
        db.create_all()
        
        # Создать пользователей
        print("Создание пользователей...")
        
        # Администратор
        admin = User(
            email='admin@helpdesk.local',
            username='admin',
            full_name='Администратор Системы',
            role='admin',
            department='IT',
            is_active=True
        )
        admin.setPassword('admin123')
        db.session.add(admin)
        
        # Операторы
        operator1 = User(
            email='operator1@helpdesk.local',
            username='operator1',
            full_name='Иванов Иван Иванович',
            role='operator',
            department='IT Support',
            is_active=True
        )
        operator1.setPassword('operator123')
        db.session.add(operator1)
        
        operator2 = User(
            email='operator2@helpdesk.local',
            username='operator2',
            full_name='Петрова Мария Сергеевна',
            role='operator',
            department='IT Support',
            is_active=True
        )
        operator2.setPassword('operator123')
        db.session.add(operator2)
        
        # Обычные пользователи
        user1 = User(
            email='user1@helpdesk.local',
            username='user1',
            full_name='Сидоров Петр Александрович',
            role='user',
            department='Бухгалтерия',
            is_active=True
        )
        user1.setPassword('user123')
        db.session.add(user1)
        
        user2 = User(
            email='user2@helpdesk.local',
            username='user2',
            full_name='Смирнова Анна Викторовна',
            role='user',
            department='Отдел продаж',
            is_active=True
        )
        user2.setPassword('user123')
        db.session.add(user2)
        
        db.session.commit()
        print("Пользователи созданы успешно")
        
        # Создать тестовые заявки
        print("Создание тестовых заявок...")
        
        ticket1 = Ticket(
            title='Не работает принтер HP LaserJet',
            description='Принтер не печатает документы. Горит красная лампочка. Срочно нужна помощь!',
            category='hardware',
            priority='high',
            status='new',
            creator_id=user1.id,
            created_at=datetime.utcnow()
        )
        db.session.add(ticket1)
        
        ticket2 = Ticket(
            title='Требуется установка Microsoft Office',
            description='Нужно установить пакет Microsoft Office 2021 на новый компьютер',
            category='software',
            priority='medium',
            status='new',
            creator_id=user2.id,
            created_at=datetime.utcnow()
        )
        db.session.add(ticket2)
        
        ticket3 = Ticket(
            title='Нет доступа к сетевому диску',
            description='Не могу подключиться к сетевому диску \\\\server\\share. Выдает ошибку доступа.',
            category='network',
            priority='medium',
            status='assigned',
            creator_id=user1.id,
            assignee_id=operator1.id,
            created_at=datetime.utcnow()
        )
        db.session.add(ticket3)
        
        ticket4 = Ticket(
            title='Забыл пароль от учетной записи',
            description='Не могу войти в систему, забыл пароль. Помогите восстановить доступ.',
            category='access',
            priority='high',
            status='in_progress',
            creator_id=user2.id,
            assignee_id=operator2.id,
            created_at=datetime.utcnow()
        )
        db.session.add(ticket4)
        
        db.session.commit()
        print("Тестовые заявки созданы успешно")
        
        # Добавить комментарии
        print("Создание комментариев...")
        
        comment1 = Comment(
            ticket_id=ticket3.id,
            author_id=operator1.id,
            content='Проверяю права доступа на сервере',
            is_internal=False,
            created_at=datetime.utcnow()
        )
        db.session.add(comment1)
        
        comment2 = Comment(
            ticket_id=ticket4.id,
            author_id=operator2.id,
            content='Отправил письмо с инструкцией по восстановлению пароля',
            is_internal=False,
            created_at=datetime.utcnow()
        )
        db.session.add(comment2)
        
        db.session.commit()
        print("Комментарии созданы успешно")
        
        print("\n" + "="*50)
        print("База данных успешно инициализирована!")
        print("="*50)
        print("\nУчетные данные для входа:")
        print("\nАдминистратор:")
        print("  Email: admin@helpdesk.local")
        print("  Пароль: admin123")
        print("\nОператор:")
        print("  Email: operator1@helpdesk.local")
        print("  Пароль: operator123")
        print("\nПользователь:")
        print("  Email: user1@helpdesk.local")
        print("  Пароль: user123")
        print("="*50 + "\n")


if __name__ == '__main__':
    initDatabase()

