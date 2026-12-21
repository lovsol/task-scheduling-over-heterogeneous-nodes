class Simulation:
    def __init__(self, tasks, nodes, scheduler, read_ms):
        self.tasks = tasks
        self.nodes = nodes
        self.scheduler = scheduler
        self.read_ms = read_ms
        self.simulated_time = 0.0
        self.preceding_tasks_left = {task.id: len(task.pre_tasks) for task in tasks}

    def run(self):
        for task in self.tasks:
            if len(task.pre_tasks) == 0:
                self.scheduler.push_ready_task(task)
        self.assign_tasks()


