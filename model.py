from attr import dataclass
import random

# Test settings during implementation
grid_size = (10, 10, 10)
phases = [("Phase 1", 5), ("Phase 2", 10), ("Phase 3", 5)]

# Class representing a task
@dataclass
class Task:
    id: int
    phases: int
    pos: tuple
    cost_ms: float

# Function that sets up all task for a simulation seed
def setup_tasks():
    grid_x, grid_y, grid_z = grid_size
    tasks = []

    for phase in range(len(phases)):
        name, cost_ms = phases[phase]

        for x in range(grid_x):
            for y in range(grid_y):
                for z in range(grid_z):

                    task_id = x * grid_y * grid_z + y * grid_z + z
                    pos = (x, y, z)
                    cost_ms = random.uniform(1.0, 10.0)  # Random cost between 1 and 10 ms

                    task = Task(id=task_id, phases=phases, pos=pos, cost_ms=cost_ms)
                    tasks.append(task)

                    print(f"Added task {task_id} ")  # Debug

                    if phase > 0:
                        # Add dependencies
                        pass
    return tasks

if __name__ == "__main__":
    tasks = setup_tasks()
    print(f"Total tasks created: {len(tasks)}")