"""
Движок автоматической маршрутизации заявок
"""
from models import User, Ticket
from sqlalchemy import func


class RoutingEngine:
    """
    Движок для автоматической маршрутизации заявок операторам
    на основе категории, загрузки операторов и специализации
    """
    
    # Ключевые слова для определения категории
    CATEGORY_KEYWORDS = {
        'hardware': ['компьютер', 'монитор', 'клавиатура', 'мышь', 'принтер', 
                     'сканер', 'железо', 'оборудование', 'устройство'],
        'software': ['программа', 'приложение', 'софт', 'установка', 'обновление',
                    'лицензия', 'windows', 'office', '1с', 'по'],
        'network': ['сеть', 'интернет', 'wifi', 'wi-fi', 'подключение', 'vpn',
                   'доступ в интернет', 'не работает интернет'],
        'access': ['доступ', 'пароль', 'логин', 'учетная запись', 'права',
                  'авторизация', 'не могу войти', 'забыл пароль']
    }
    
    # Приоритеты по ключевым словам
    PRIORITY_KEYWORDS = {
        'critical': ['срочно', 'критично', 'авария', 'не работает', 'упал', 
                    'critical', 'emergency'],
        'high': ['важно', 'высокий', 'приоритет', 'быстро', 'high'],
        'low': ['не срочно', 'когда будет время', 'low', 'minor']
    }
    
    @staticmethod
    def detectCategory(title, description):
        """
        Определить категорию заявки на основе заголовка и описания
        
        Args:
            title: Заголовок заявки
            description: Описание заявки
            
        Returns:
            str: Категория заявки
        """
        text = f"{title} {description}".lower()
        
        category_scores = {}
        for category, keywords in RoutingEngine.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            return max(category_scores, key=category_scores.get)
        
        return 'other'
    
    @staticmethod
    def detectPriority(title, description, category):
        """
        Определить приоритет заявки на основе содержания
        
        Args:
            title: Заголовок заявки
            description: Описание заявки
            category: Категория заявки
            
        Returns:
            str: Приоритет заявки
        """
        text = f"{title} {description}".lower()
        
        for priority, keywords in RoutingEngine.PRIORITY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                return priority
        
        # По умолчанию для категории 'access' ставим высокий приоритет
        if category == 'access':
            return 'high'
        
        return 'medium'
    
    @staticmethod
    def findBestOperator(category, db_session):
        """
        Найти наиболее подходящего оператора для заявки
        
        Алгоритм:
        1. Ищем операторов и администраторов
        2. Подсчитываем текущую загрузку (активные заявки)
        3. Выбираем наименее загруженного
        
        Args:
            category: Категория заявки
            db_session: Сессия базы данных
            
        Returns:
            User: Найденный оператор или None
        """
        # Получить всех операторов и администраторов
        operators = User.query.filter(
            User.role.in_(['operator', 'admin']),
            User.is_active == True
        ).all()
        
        if not operators:
            return None
        
        # Подсчитать загрузку каждого оператора
        operator_loads = {}
        for operator in operators:
            # Считаем активные заявки (не закрытые и не решенные)
            active_tickets = Ticket.query.filter(
                Ticket.assignee_id == operator.id,
                Ticket.status.in_(['new', 'assigned', 'in_progress', 'waiting'])
            ).count()
            
            operator_loads[operator.id] = {
                'operator': operator,
                'load': active_tickets
            }
        
        # Найти оператора с минимальной загрузкой
        best_operator_data = min(operator_loads.values(), key=lambda x: x['load'])
        
        return best_operator_data['operator']
    
    @staticmethod
    def autoRouteTicket(ticket, db_session):
        """
        Автоматически маршрутизировать заявку
        
        Args:
            ticket: Объект заявки
            db_session: Сессия базы данных
            
        Returns:
            User: Назначенный оператор или None
        """
        # Если категория не указана, определяем автоматически
        if not ticket.category or ticket.category == 'other':
            ticket.category = RoutingEngine.detectCategory(
                ticket.title, 
                ticket.description
            )
        
        # Определяем приоритет, если не указан
        if not ticket.priority or ticket.priority == 'medium':
            ticket.priority = RoutingEngine.detectPriority(
                ticket.title,
                ticket.description,
                ticket.category
            )
        
        # Находим лучшего оператора
        operator = RoutingEngine.findBestOperator(ticket.category, db_session)
        
        return operator
    
    @staticmethod
    def getRoutingStatistics(db_session):
        """
        Получить статистику маршрутизации
        
        Args:
            db_session: Сессия базы данных
            
        Returns:
            dict: Статистика по операторам
        """
        operators = User.query.filter(
            User.role.in_(['operator', 'admin']),
            User.is_active == True
        ).all()
        
        stats = []
        for operator in operators:
            total_tickets = Ticket.query.filter(
                Ticket.assignee_id == operator.id
            ).count()
            
            active_tickets = Ticket.query.filter(
                Ticket.assignee_id == operator.id,
                Ticket.status.in_(['new', 'assigned', 'in_progress', 'waiting'])
            ).count()
            
            resolved_tickets = Ticket.query.filter(
                Ticket.assignee_id == operator.id,
                Ticket.status.in_(['resolved', 'closed'])
            ).count()
            
            stats.append({
                'operator': operator.toDict(),
                'total_tickets': total_tickets,
                'active_tickets': active_tickets,
                'resolved_tickets': resolved_tickets
            })
        
        return stats

