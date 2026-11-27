from services.task_service import TaskService


class TaskController:
    def __init__(self, service=None):
        self.service = service or TaskService()

    def list_tasks(self):
        return self.service.list_tasks()
