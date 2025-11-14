// Главный JavaScript для Helpdesk
const HelpDesk = {
    // API запросы
    async fetchAPI(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: { 'Content-Type': 'application/json', ...options.headers },
                ...options
            });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            this.showAlert('Ошибка при выполнении запроса', 'danger');
            throw error;
        }
    },

    // Уведомления
    showAlert(message, type = 'info') {
        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.textContent = message;
        document.querySelector('.container')?.insertBefore(alert, document.querySelector('.container').firstChild);
        setTimeout(() => alert.remove(), 5000);
    },

    // Управление заявками
    tickets: {
        async updateStatus(ticketId, status, comment = null) {
            const data = await HelpDesk.fetchAPI(`/api/tickets/${ticketId}/status`, {
                method: 'PUT',
                body: JSON.stringify({ status, comment })
            });
            HelpDesk.showAlert('Статус обновлен', 'success');
            setTimeout(() => location.reload(), 1000);
            return data;
        },

        async assignTicket(ticketId, assigneeId) {
            const data = await HelpDesk.fetchAPI(`/api/tickets/${ticketId}/assign`, {
                method: 'POST',
                body: JSON.stringify({ assignee_id: assigneeId })
            });
            HelpDesk.showAlert('Заявка назначена', 'success');
            setTimeout(() => location.reload(), 1000);
            return data;
        },

        async addComment(ticketId, content, isInternal = false) {
            const data = await HelpDesk.fetchAPI(`/api/tickets/${ticketId}/comments`, {
                method: 'POST',
                body: JSON.stringify({ content, is_internal: isInternal })
            });
            HelpDesk.showAlert('Комментарий добавлен', 'success');
            setTimeout(() => location.reload(), 1000);
            return data;
        }
    }
};

// Инициализация
document.addEventListener('DOMContentLoaded', () => {
    // Форма комментариев
    const commentForm = document.getElementById('comment-form');
    if (commentForm) {
        commentForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const ticketId = commentForm.dataset.ticketId;
            const content = document.getElementById('comment-content').value;
            const isInternal = document.getElementById('comment-internal')?.checked || false;
            
            if (content.trim()) {
                await HelpDesk.tickets.addComment(ticketId, content, isInternal);
            }
        });
    }

    // Кнопки статусов
    document.querySelectorAll('.change-status').forEach(btn => {
        btn.addEventListener('click', async () => {
            if (confirm('Изменить статус заявки?')) {
                await HelpDesk.tickets.updateStatus(btn.dataset.ticketId, btn.dataset.status);
            }
        });
    });

    // Форма назначения
    const assignForm = document.getElementById('assign-form');
    if (assignForm) {
        assignForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const ticketId = assignForm.dataset.ticketId;
            const assigneeId = document.getElementById('assignee-select').value;
            
            if (assigneeId) {
                await HelpDesk.tickets.assignTicket(ticketId, assigneeId);
            }
        });
    }
});

window.HelpDesk = HelpDesk;
