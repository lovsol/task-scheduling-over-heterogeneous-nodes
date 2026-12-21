

class NaivePullScheduler:
    def __init__(self, tasks):
        self.ready_tasks = []

    def push_ready_task(self, task):
        self.ready_tasks.append(task.id)

    def pop_ready_task():