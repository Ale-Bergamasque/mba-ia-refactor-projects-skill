from repositories.task_repository import TaskRepository


class TaskService:
    def __init__(self, repository=None):
        self.repository = repository or TaskRepository()

    def list_tasks(self):
        result = []
        for task in self.repository.list_with_associations():
            item = task.to_dict()
            item['user_name'] = task.user.name if task.user else None
            item['category_name'] = task.category.name if task.category else None
            item['overdue'] = task.is_overdue()
            result.append(item)
        return result
