from model import setup_tasks

# Experiment parameters
GRID_SIZE = (10, 10, 10)  # (x, y, z) dimensions of the grid
PHASES = [
    ("Phase 1", 5, 1),  # (name, cost_ms, reach)
    ("Phase 2", 10, 2),
    ("Phase 3", 5, 3)
]

def main():
    # Setup tasks based on the grid size and phases
    tasks = setup_tasks(GRID_SIZE, PHASES)
    print(f"Total tasks created: {len(tasks)}")

    # Print out the tasks for verification
    for task in tasks[:3]:
        print(f"Task ID: {task.id}, Phase: {task.phases}, Position: {task.pos}, Cost: {task.cost_ms}ms")
        print(f"  Reads: {task.reads}")
        print(f"  Pre-tasks: {task.pre_tasks}")
        print(f"  Post-tasks: {task.post_tasks}")
        print()

if __name__ == "__main__":
    main()