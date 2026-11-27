import smtplib
import os

from utils.helpers import utcnow


class NotificationService:
    def __init__(self):
        self.notifications = []
        self.email_host = os.environ.get('SMTP_HOST')
        self.email_port = int(os.environ.get('SMTP_PORT', '587'))
        self.email_user = os.environ.get('SMTP_USER')
        self.email_password = os.environ.get('SMTP_PASSWORD')

    def send_email(self, to, subject, body):
        if not all((self.email_host, self.email_user, self.email_password)):
            raise RuntimeError('SMTP_HOST, SMTP_USER e SMTP_PASSWORD são obrigatórios.')

        message = f"Subject: {subject}\n\n{body}"
        with smtplib.SMTP(self.email_host, self.email_port) as server:
            server.starttls()
            server.login(self.email_user, self.email_password)
            server.sendmail(self.email_user, to, message)
        return True

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': utcnow()
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        result = []
        for n in self.notifications:
            if n['user_id'] == user_id:
                result.append(n)
        return result
