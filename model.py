from dataclasses import dataclass, field
import random

# Test settings during implementation
grid_size = (10, 10, 10)
phases = [("Phase 1", 5, 1), ("Phase 2", 10, 1), ("Phase 3", 5, 1)]

# Class representing a task
@dataclass
class Task:
    id: int
    phases: int
    pos: tuple
    cost_ms: float
    reads: set = field(default_factory=set)
    pre_tasks: set = field(default_factory=set)
    post_tasks: set = field(default_factory=set)

# Function that sets up all task for a simulation seed
def setup_tasks():
    grid_x, grid_y, grid_z = grid_size
    tasks = []
    task_id = {}

    for phase in range(len(phases)):
        name, cost_ms, reach = phases[phase]

        for x in range(grid_x):
            for y in range(grid_y):
                for z in range(grid_z):

                    task_id = len(tasks)
                    pos = (x, y, z)

                    task = Task(
                        id=task_id,
                        phases=phase,
                        pos=pos,
                        cost_ms=cost_ms
                    )
                    tasks.append(task)

                    print(f"Added task {task_id}, pos {pos}, phase {phase} ")  # Debug

                    if phase > 0:
                        # Add dependencies
                        pass
    return tasks

if __name__ == "__main__":
    tasks = setup_tasks()
    print(f"Total tasks created: {len(tasks)}")