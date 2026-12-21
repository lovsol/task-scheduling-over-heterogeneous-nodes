from dataclasses import dataclass, field
#import random

# Test settings during implementation
# grid_size = (10, 10, 10)
# phases = [("Phase 1", 5, 1), ("Phase 2", 10, 1), ("Phase 3", 5, 1)]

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

# Function to get all blocks within reach of a given position
def blocks_within_reach(x, y, z, reach, grid_size):
    grid_x, grid_y, grid_z = grid_size
    blocks = []
    for dx in range(-reach, reach + 1):
        for dy in range(-reach, reach + 1):
            for dz in range(-reach, reach + 1):
                block_x = x + dx
                block_y = y + dy
                block_z = z + dz
                if 0 <= block_x < grid_x and 0 <= block_y < grid_y and 0 <= block_z < grid_z:
                    blocks.append((x + dx, y + dy, z + dz))
    return blocks

# Function that sets up all task for a simulation seed
def setup_tasks(grid_size, phases):
    grid_x, grid_y, grid_z = grid_size
    tasks = []
    task_lookup = {}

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

                    for (bx, by, bz) in blocks_within_reach(x, y, z, reach, grid_size):
                        task.reads.add((phase, bx, by, bz))
                        if phase > 0:
                            # Add dependencies
                            prev_task = task_lookup.get((phase - 1, bx, by, bz))
                            task.pre_tasks.add(prev_task.id)
                            prev_task.post_tasks.add(task.id)

                    tasks.append(task)
                    task_lookup[(phase, x, y, z)] = task

                    #print(f"Added task {task_id}, pos {pos}, phase {phase} ")  # Debug
    return tasks

#if __name__ == "__main__":
#    tasks = setup_tasks()
#    print(f"Total tasks created: {len(tasks)}")