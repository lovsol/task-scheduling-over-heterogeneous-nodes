import csv
import os
from datetime import datetime

from tasks import setup_tasks
from nodes import make_nodes
from schedulers import NaivePullScheduler, NearestFirstScheduler, DAHEFTScheduler, OnlinePEFTScheduler
from simulation import Simulation
from scenarios import TASK_GRID_SIZE, SEEDS, SCENARIOS

# Terminal message colors for easy test overview
class Colors:
    ERROR = '\033[91m'
    PASS = '\033[92m'
    RESET = '\033[0m'

# Log toggle
PRINT_LOG = False

# All schedulers in simulation
SCHEDULERS = {
    "naive_pull": NaivePullScheduler,
    "nearest_first": NearestFirstScheduler,
    "online_peft": OnlinePEFTScheduler,
    "da_heft": DAHEFTScheduler
}

# Simple test function of other classes and functions for debug purposes
def main():
    rows = []

    for scenario_name, (node_count, speed_ratio, chunk_capacity, phases, read_ms) in SCENARIOS.items():
        print(f"SCENARIO: {scenario_name}\n")
        # Setup tasks based scenario parameters
        tasks = setup_tasks(TASK_GRID_SIZE, phases)
        print(f"Total tasks created: {len(tasks)}")

        for scheduler_name, scheduler_class in SCHEDULERS.items():
            print(f"SCHEDULER: {scheduler_name}")

            for seed in SEEDS:
                print(f"SEED: {seed}")

                nodes = make_nodes(node_count, speed_ratio, chunk_capacity, seed)
                
                # Print out the nodes
                for node in nodes:
                    print(f"Node {node.id}: speed {node.speed_ratio}")

                simulation = Simulation(tasks, nodes, scheduler_class(), read_ms)
                makespan = simulation.run()
                print(f"Makespan {makespan} ms")

                # Optional log for each task, turned off by default
                if (PRINT_LOG):
                    for entry in simulation.task_log[:]:
                        print(f"Task: {entry['task']}\nAssigned to node: {entry['node']}")
                        print(f"In phase: {entry['phase']}")
                        print(f"Started at: {entry['start']}\nFinished at: {entry['finish']}")
                        print(f"Total computing time (ms): {entry['total_time_ms']}\nNumber of missing chunks: {entry['missing_chunks']}")
                        print(f"Read time: {entry['read_ms']}\n")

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

                rows.append({"scenario": scenario_name, "scheduler": scheduler_name, "seed": seed, "read_ms": read_ms, **results})

    # Make output dir and write to .csv file
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    output_file_name = f"output/{timestamp}_results.csv"
    with open(output_file_name, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()