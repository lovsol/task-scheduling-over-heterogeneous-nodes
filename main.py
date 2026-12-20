from model import setup_tasks
from simulator import make_nodes

# Experiment parameters
TASK_GRID_SIZE = (10, 10, 10)  # (x, y, z) dimensions of the grid
TASK_PHASES = [
    ("Phase 1", 5, 1),  # (name, cost_ms, reach)
    ("Phase 2", 10, 2),
    ("Phase 3", 5, 3)
]
NODE_COUNT = 5
NODE_SPEED_RATIO = 1
NODE_CHUNK_CAPACITY = 1

# Simple test function of other classes and functions for debug purposes
def main():
    # Setup tasks based on the grid size and phases
    tasks = setup_tasks(TASK_GRID_SIZE, TASK_PHASES)
    # Setup nodes based on parameters
    nodes = make_nodes(NODE_COUNT, NODE_SPEED_RATIO, NODE_CHUNK_CAPACITY)
    print(f"Total tasks created: {len(tasks)}")

    # Print out the tasks for verification
    for task in tasks[:3]:
        print(f"Task ID: {task.id}, Phase: {task.phases}, Position: {task.pos}, Cost: {task.cost_ms}ms")
        print(f"  Reads: {task.reads}")
        print(f"  Pre-tasks: {task.pre_tasks}")
        print(f"  Post-tasks: {task.post_tasks}")
        print()

    # Print out the nodes
    for node in nodes:
        print(node)

if __name__ == "__main__":
    main()