from sqlalchemy import case, func

from database import db
from models.task import Task


class ReportRepository:
    def task_totals_by_user(self):
        rows = db.session.query(
            Task.user_id,
            func.count(Task.id),
            func.sum(case((Task.status == 'done', 1), else_=0))
        ).group_by(Task.user_id).all()
        return {
            user_id: (total, completed or 0)
            for user_id, total, completed in rows
            if user_id is not None
        }

    def task_counts_by_category(self):
        rows = db.session.query(
            Task.category_id,
            func.count(Task.id)
        ).group_by(Task.category_id).all()
        return {
            category_id: count
            for category_id, count in rows
            if category_id is not None
        }
