class NaivePullScheduler:
    def __init__(self):
        self.ready_tasks = []
        self.num_operations = 0

    def push_ready_task(self, task):
        self.ready_tasks.append(task.id)

    def pop_ready_task(self, simulation):
        self.num_operations += len(self.ready_tasks)
        next_task_id = min(self.ready_tasks)
        self.ready_tasks.remove(next_task_id)
        next_task = simulation.tasks[next_task_id]
        
        for node in simulation.nodes:
            if node.is_free():
                return next_task, node

    def has_ready_tasks(self):
        return len(self.ready_tasks) > 0