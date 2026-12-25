class Simulation:
    def __init__(self, tasks, nodes, scheduler, read_ms):
        # SIMULATION PARAMETERS (set in main.py)
        self.tasks = tasks                      # All tasks to be used in simulation
        self.nodes = nodes                      # All nodes that will run tasks
        self.scheduler = scheduler              # The scheduler that will make scheduling decisions
        self.read_ms = read_ms                  # Time to read a chunk in milliseconds

        # SIMULATION STATE VALUES
        self.simulated_time = 0.0               # Current simulated time in ms
        # Tracks the number of preceding tasks each task is waiting for
        self.preceding_tasks_left = {task.id: len(task.pre_tasks) for task in tasks}    

        # SIMULATION OUTPUT VALUES
        self.completed_tasks_order = []         # Task ids in order they finished
        self.start_times = {}                   # Start time of each task
        self.finish_times = {}                  # Finish time of each task
        self.total_chunks_read = 0              # Total number of chunks read during simulation
        self.task_log = []
    
    def run(self):
        for task in self.tasks:
            if len(task.pre_tasks) == 0:
                self.scheduler.push_ready_task(task)
        self.assign_tasks()

        while True:
            next_node = None
            for node in self.nodes:
                if node.current_task is not None:
                    if next_node is None or node.finish_time < next_node.finish_time:
                        next_node = node
            if next_node is None:
                break

            self.simulated_time = next_node.finish_time
            finished_task = next_node.current_task
            next_node.current_task = None

            self.finish_times[finished_task.id] = self.simulated_time
            self.completed_tasks_order.append(finished_task.id)

            for post_task_id in finished_task.post_tasks:
                self.preceding_tasks_left[post_task_id] -= 1
                if self.preceding_tasks_left[post_task_id]== 0:
                    self.scheduler.push_ready_task(self.tasks[post_task_id])

            self.assign_tasks()
        return self.simulated_time

    def assign_tasks(self):
        while self.scheduler.has_ready_tasks() and any(node.is_free()for node in self.nodes):
            task, node = self.scheduler.pop_ready_task(self)
            node.queue.append(task)

        for node in self.nodes:
            if node.current_task is None and len(node.queue)>0:
                self.start_task(node, node.queue.pop(0))

    def unique_chunks(self):
        chunks = set()
        for task in self.tasks:
            chunks.update(task.reads)
        return len(chunks)

    def lower_bound(self):
        fastest = min(node.speed_ratio for node in self.nodes)
        total_compute_time = sum(task.cost_ms * fastest for task in self.tasks)
        total_read = self.read_ms * self.unique_chunks()
        
        calculated_lower_bound = (total_compute_time + total_read) / len(self.nodes)
        return calculated_lower_bound

    def start_task(self, node, task):
        missing_chunks = node.read_chunks(task.reads)
        self.total_chunks_read += missing_chunks
        duration = task.cost_ms * node.speed_ratio + self.read_ms * missing_chunks
        node.current_task = task
        node.finish_time = self.simulated_time +duration
        node.time_spent_ms += duration
        self.start_times[task.id] = self.simulated_time

        self.task_log.append({
            "task": task.id,
            "phase": task.phases,
            "node": node.id,
            "start": self.simulated_time,
            "finish": node.finish_time,
            "total_time_ms": task.cost_ms * node.speed_ratio,
            "missing_chunks": missing_chunks,
            "read_ms": self.read_ms * missing_chunks
        })

    def results(self):
            makespan = self.simulated_time
            busy_time = sum(node.time_spent_ms for node in self.nodes)
            lower_bound = self.lower_bound()
            return {
                "makespan_ms": makespan,
                "lower_bound_ms": lower_bound,
                "scheduling_quality": (makespan / lower_bound),
                "duplicate_reads": (self.total_chunks_read - self.unique_chunks()),
                "idle_fraction": (1 - busy_time / (len(self.nodes) * makespan)),
                "operations_per_decision": (self.scheduler.num_operations / len(self.tasks)),               
            }
        