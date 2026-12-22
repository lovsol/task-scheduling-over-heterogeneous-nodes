from tasks import setup_tasks
from nodes import make_nodes
from schedulers import NaivePullScheduler
from simulation import Simulation

# Terminal message colors for easy test overview
class Colors:
    ERROR = '\033[91m'
    PASS = '\033[92m'
    RESET = '\033[0m'

# Experiment parameters
TASK_GRID_SIZE = (3, 3, 3)  # (x, y, z) dimensions of the grid
TASK_PHASES = [
    ("Phase 1", 5, 1),  # (name, cost_ms, reach)
    ("Phase 2", 10, 2),
    ("Phase 3", 5, 3)
]
NODE_COUNT = 5
NODE_SPEED_RATIO = 2
NODE_CHUNK_CAPACITY = 1
SEED = 1
READ_MS = 5

# Simple test function of other classes and functions for debug purposes
def main():
    # Setup tasks based on the grid size and phases
    tasks = setup_tasks(TASK_GRID_SIZE, TASK_PHASES)
    # Setup nodes based on parameters
    nodes = make_nodes(NODE_COUNT, NODE_SPEED_RATIO, NODE_CHUNK_CAPACITY, SEED)
    print(f"Total tasks created: {len(tasks)}")

    # Print out the tasks for verification
    #for task in tasks[:3]:
    #    print(f"Task ID: {task.id}, Phase: {task.phases}, Position: {task.pos}, Cost: {task.cost_ms}ms")
    #    print(f"  Reads: {task.reads}")
    #    print(f"  Pre-tasks: {task.pre_tasks}")
    #    print(f"  Post-tasks: {task.post_tasks}")
    #    print()

    # Print out the nodes
    for node in nodes:
        print(f"Node {node.id}: speed {node.speed_ratio}")

    simulation = Simulation(tasks, nodes, NaivePullScheduler(), READ_MS)
    makespan = simulation.run()
    print(f"Makespan {makespan} ms")

    for entry in simulation.task_log[:]:
        print(f"Task: {entry['task']}\nAssigned to node: {entry['node']}")
        print(f"In phase: {entry['phase']}")
        print(f"Started at: {entry['start']}\nFinished at: {entry['finish']}")
        print(f"Total computing time (ms): {entry['total_time_ms']}\nNumber of missing chunks: {entry['missing_chunks']}")
        print(f"Read time: {entry['read_ms']}\n")


    #order = Simulation(tasks, nodes, NaivePullScheduler(), READ_MS).run()
    #print("Completed tasks order:", order)

    # Enumerate completed tasks in order
    #position_map = {task_id: i for i, task_id in enumerate(order)}

    # Check for dependency violations
    #dependency_violations = 0
    #for task in tasks:
    #    for pre_id in task.pre_tasks:
    #        if simulation.start_times[task.id] < simulation.finish_times[pre_id]:
    #            dependency_violations += 1

    #if dependency_violations > 0:
    #    print(f"{Colors.ERROR}ERROR: Dependency violation, number of violations: {dependency_violations}{Colors.RESET}")
    #else:
    #    print(f"{Colors.PASS}PASS: No dependency violations detected.{Colors.RESET}")

if __name__ == "__main__":
    main()