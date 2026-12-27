from nodes import Node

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

# Heterogeneous Earliest Finish Time (HEFT), adjusted to be data-aware, called DA-HEFT
class DAHEFTScheduler:
    def __init__(self):
        self.ready_tasks = []
        self.num_operations = 0
        self.predict_finished_queue = None
        self.predict_node_cache = None

    def push_ready_task(self, task):
        self.ready_tasks.append(task.id)

    def pop_ready_task(self, simulation):
        if self.predict_finished_queue is None:
            self.predict_finished_queue = []
            self.predict_node_cache = []
            for node in simulation.nodes:
                self.predict_node_cache.append(Node(node.id, node.speed_ratio, node.chunk_capacity))
                self.predict_finished_queue.append(0.0)
        next_task_id = self.ready_tasks.pop(0)
        next_task = simulation.tasks[next_task_id]

        best_node = None
        best_finish_time = None
        for predicted in self.predict_node_cache:
            start = max(simulation.simulated_time, self.predict_finished_queue[predicted.id])
            compute_time = next_task.cost_ms * predicted.speed_ratio
            read_time = simulation.read_ms * predicted.count_missing_chunks(next_task.reads)
            finish = start + compute_time + read_time

            if best_finish_time is None or finish < best_finish_time:
                best_node = predicted
                best_finish_time = finish

        self.num_operations += (1 + len(simulation.nodes))
        #self.predict_finished_queue[best_node.id] = best_finish_time

        start = max(simulation.simulated_time, self.predict_finished_queue[best_node.id])
        missing_chunks = best_node.read_chunks(next_task.reads)
        total = start + next_task.cost_ms * best_node.speed_ratio + simulation.read_ms * missing_chunks
        self.predict_finished_queue[best_node.id] = total

        return next_task, simulation.nodes[best_node.id]

    def has_ready_tasks(self):
        return len(self.ready_tasks) > 0

# Predict Earliest Finish Time (PEFT) Scheduler, adjusted to use online scheduling
class OnlinePEFTScheduler:
    def __init__(self):
        self.ready_tasks = []
        self.num_operations = 0
        self.optimistic_cost = None
        self.predict_finish_queue = None
        self.predict_cache = None

    def push_ready_task(self, task):
            self.ready_tasks.append(task.id)

    # Compute the Optimistic Cost Table (OCT), based on PEFT documentation
    def compute_oct(self, simulation):
        self.optimistic_cost = {}

        for task in reversed(simulation.tasks):
            # Tracker of estimated time left of all successors
            longest_remaining = 0.0
            for post_task_id in task.post_tasks:
                post_task = simulation.tasks[post_task_id]
                cheapest_node = None

                # Cheapest plan from node to finish
                for node in simulation.nodes:
                    cost = self.optimistic_cost[post_task_id] + post_task.cost_ms * node.speed_ratio
                    if cheapest_node is None or cost < cheapest_node:
                        cheapest_node = cost
                
                # A tasks OCT is set based on its most expensive path of successors
                if cheapest_node > longest_remaining:
                    longest_remaining = cheapest_node
            self.optimistic_cost[task.id] = longest_remaining

    def pop_ready_task(self, simulation):
        # Build OCT
        if self.optimistic_cost is None:
            self.compute_oct(simulation)
            self.predict_cache = []
            self.predict_finish_queue = []
            for node in simulation.nodes:
                self.predict_cache.append(Node(node.id, node.speed_ratio, node.chunk_capacity))
                self.predict_finish_queue.append(0)

        # Prioritize tasks, choose the task with highest OCT
        next_task_id = self.ready_tasks[0]
        for task_id in self.ready_tasks:
            if self.optimistic_cost[task_id] > self.optimistic_cost[next_task_id]:
                next_task_id = task_id
        
        self.ready_tasks.remove(next_task_id)
        next_task = simulation.tasks[next_task_id]

        best_node = None
        best_finish = None

        for predicted in self.predict_cache:
            start = max(simulation.simulated_time, self.predict_finish_queue[predicted.id])
            finish = start + next_task.cost_ms * predicted.speed_ratio
            optimistic_finish = finish+ self.optimistic_cost[next_task_id]
            if best_finish is None or optimistic_finish < best_finish:
                best_node = predicted
                best_finish = optimistic_finish

        self.num_operations += len(self.ready_tasks) + len(self.predict_cache) +1
        start = max(simulation.simulated_time, self.predict_finish_queue[best_node.id])
        missing_chunks = best_node.read_chunks(next_task.reads)
        total = start + next_task.cost_ms * best_node.speed_ratio + simulation.read_ms * missing_chunks
        self.predict_finish_queue[best_node.id] = total
        
        return next_task, simulation.nodes[best_node.id]

    def has_ready_tasks(self):
            return len(self.ready_tasks) > 0


if __name__ == "__main__":
    from tasks import setup_tasks
    from simulation import Simulation

    # Online PEFT tests
    tasks = setup_tasks((1, 1, 1), [("a", 10, 0), ("b", 5, 0)])
    nodes = [Node(0, 1, 10)]
    scheduler = OnlinePEFTScheduler()
    scheduler.compute_oct(Simulation(tasks, nodes, scheduler, 1))
    print ("First task, expected 5, got:", scheduler.optimistic_cost[0])
    print ("Last task, expected 0, got:", scheduler.optimistic_cost[1])

    scheduler = OnlinePEFTScheduler()
    simulation = Simulation(tasks, nodes, scheduler, 1)
    scheduler.push_ready_task(tasks[1])
    scheduler.push_ready_task(tasks[0])
    task, node = scheduler.pop_ready_task(simulation)
    print("Priority pick, expected 0, got:", task.id)

    