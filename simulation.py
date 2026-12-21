class Simulation:
    def __init__(self, tasks, nodes, scheduler, read_ms):
        self.tasks = tasks
        self.nodes = nodes
        self.scheduler = scheduler
        self.read_ms = read_ms
        self.simulated_time = 0.0
        self.preceding_tasks_left = {task.id: len(task.pre_tasks) for task in tasks}
        self.completed_tasks_order = []

    def run(self):
        for task in self.tasks:
            if len(task.pre_tasks) == 0:
                self.scheduler.push_ready_task(task)

        while self.scheduler.has_ready_tasks():
            task, node = self.scheduler.pop_ready_task(self)
            self.completed_tasks_order.append(task.id)

            for post_task_id in task.post_tasks:
                self.preceding_tasks_left[post_task_id] -= 1
                if self.preceding_tasks_left[post_task_id] == 0:
                    self.scheduler.push_ready_task(self.tasks[post_task_id])

        return self.completed_tasks_order


