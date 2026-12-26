# Naive Pull Scheduler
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

# Helper function for NearestFirstScheduler
def distance(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    dz = a[2] - b[2]
    sum_distance = (dx * dx) + (dy * dy) + (dz * dz)
    return sum_distance

# Nearest First Scheduler (based on blockflow)
class NearestFirstScheduler:
    def __init__(self):
        self.ready_tasks = []
        self.num_operations = 0
        self.last_positions = {}

    def push_ready_task(self, task):
        self.ready_tasks.append(task.id)

    def pop_ready_task(self, simulation):
        #self.num_operations += len(self.ready_tasks)
        for node in simulation.nodes:
            if node.is_free():
                free_node = node
                break

        best_task_id = None
        best_distance = None

        if free_node.id in self.last_positions:
            # Node has worked before: pick ready task near last block
            last_position = self.last_positions[free_node.id]
            for task_id in self.ready_tasks:
                task_distance = distance(simulation.tasks[task_id].pos, last_position)
                
                # Picks closest task, if there is a tie: pick lowest task_id
                if (best_task_id is None or task_distance < best_distance
                    or (task_distance==best_distance and task_id < best_task_id)):
                    best_task_id = task_id
                    best_distance = task_distance
            
            self.num_operations += len(self.ready_tasks)
        else:
            # Node has not worked before: pick ready task farthest from other nodes
            other_positions = list(self.last_positions.values())
            for task_id in self.ready_tasks:
                task_pos = simulation.tasks[task_id].pos
                nearest_other = 0
                if len(other_positions) > 0:
                    nearest_other = min(distance(task_pos, other) for other in other_positions)
                
                # Picks closest task, if there is a tie: pick lowest task_id
                if (best_task_id is None or nearest_other > best_distance
                    or (nearest_other==best_distance and task_id < best_task_id)):
                    best_task_id = task_id
                    best_distance = nearest_other
            
            self.num_operations += len(self.ready_tasks)*max(1, len(other_positions))

        self.ready_tasks.remove(best_task_id)
        next_task = simulation.tasks[best_task_id]
        self.last_positions[free_node.id] = next_task.pos

        return next_task, free_node

    def has_ready_tasks(self):
        return len(self.ready_tasks) > 0

# Predict Earliest Finish Time (PEFT) Scheduler, adjusted to use online scheduling
#class OnlinePEFTScheduler:
#    def __init__(self):

# Heterogeneous Earliest Finish Time (HEFT), adjusted to be data-aware, called DA-HEFT
class DAHEFTScheduler:
    def __init__(self):
        self.ready_tasks = []
        self.num_operations = 0
        self.predict_finished_queue = None

    def push_ready_task(self, task):
        self.ready_tasks.append(task.id)

    def pop_ready_task(self, simulation):
        if self.predict_finished_queue is None:
            self.predict_finished_queue = []
            for node in simulation.nodes:
                self.predict_finished_queue.append(0.0)
        next_task_id = self.ready_tasks.pop(0)
        next_task = simulation.tasks[next_task_id]

        best_node = None
        best_finish_time = None
        for node in simulation.nodes:
            start = max(simulation.simulated_time, self.predict_finished_queue[node.id])
            finish = start + next_task.cost_ms * node.speed_ratio

            if best_finish_time is None or finish < best_finish_time:
                best_node = node
                best_finish_time = finish

        self.num_operations += (1 + len(simulation.nodes))
        self.predict_finished_queue[best_node.id] = best_finish_time

        return next_task, best_node

    def has_ready_tasks(self):
        return len(self.ready_tasks) > 0