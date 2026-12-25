from tasks import setup_tasks
from nodes import make_nodes
from schedulers import NaivePullScheduler
from simulation import Simulation
from scenarios import TASK_GRID_SIZE, READ_MS, SEEDS, SCENARIOS

# Terminal message colors for easy test overview
class Colors:
    ERROR = '\033[91m'
    PASS = '\033[92m'
    RESET = '\033[0m'

# Experiment parameters
#TASK_GRID_SIZE = (3, 3, 3)  # (x, y, z) dimensions of the grid
#TASK_PHASES = [
#    ("Phase 1", 5, 1),  # (name, cost_ms, reach)
#    ("Phase 2", 10, 2),
#    ("Phase 3", 5, 3)
#]
#NODE_COUNT = 5
#NODE_SPEED_RATIO = 2
#NODE_CHUNK_CAPACITY = 1
#SEED = 1
#READ_MS = 5

# Log toggle
PRINT_LOG = False

# Simple test function of other classes and functions for debug purposes
def main():

    for scenario_name, (node_count, speed_ratio, chunk_capacity, phases) in SCENARIOS.items():
        print(f"SCENARIO: {scenario_name}\n")
        # Setup tasks based scenario parameters
        tasks = setup_tasks(TASK_GRID_SIZE, phases)
        # Setup nodes based on parameters
        #nodes = make_nodes(NODE_COUNT, NODE_SPEED_RATIO, NODE_CHUNK_CAPACITY, SEED)

        print(f"Total tasks created: {len(tasks)}")
        

        for seed in SEEDS:
            print(f"SEED: {seed}")

            nodes = make_nodes(node_count, speed_ratio, chunk_capacity, seed)
            
            # Print out the nodes
            for node in nodes:
                print(f"Node {node.id}: speed {node.speed_ratio}")

            simulation = Simulation(tasks, nodes, NaivePullScheduler(), READ_MS)
            makespan = simulation.run()
            print(f"Makespan {makespan} ms")

            if (PRINT_LOG):

                for entry in simulation.task_log[:]:
                    print(f"Task: {entry['task']}\nAssigned to node: {entry['node']}")
                    print(f"In phase: {entry['phase']}")
                    print(f"Started at: {entry['start']}\nFinished at: {entry['finish']}")
                    print(f"Total computing time (ms): {entry['total_time_ms']}\nNumber of missing chunks: {entry['missing_chunks']}")
                    print(f"Read time: {entry['read_ms']}\n")
                #order = Simulation(tasks, nodes, NaivePullScheduler(), READ_MS).run()
                #print("Completed tasks order:", order)

            # Check for dependency violations
            dependency_violations = 0
            for task in tasks:
                for pre_id in task.pre_tasks:
                    if simulation.start_times[task.id] < simulation.finish_times[pre_id]:
                        dependency_violations += 1

            if dependency_violations > 0:
                print(f"{Colors.ERROR}ERROR: Dependency violation, number of violations: {dependency_violations}{Colors.RESET}")
            else:
                print(f"{Colors.PASS}PASS: No dependency violations detected.{Colors.RESET}")

            results = simulation.results()
            for name, value in results.items():
                print(f"{name}: {value}")
            print("\n")

if __name__ == "__main__":
    main()