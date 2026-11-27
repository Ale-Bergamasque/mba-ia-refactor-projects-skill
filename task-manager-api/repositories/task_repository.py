from sqlalchemy import select
from sqlalchemy.orm import joinedload

from models.task import Task
from database import db


class TaskRepository:
    def list_with_associations(self):
        statement = select(Task).options(
            joinedload(Task.user),
            joinedload(Task.category)
        )
        return db.session.scalars(statement).all()
