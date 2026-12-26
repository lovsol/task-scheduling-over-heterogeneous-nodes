from dataclasses import dataclass, field
import random
from tasks import Task

@dataclass
class Node:
    id: int
    speed_ratio: float
    chunk_capacity: int
    cache: dict = field(default_factory=dict)
    queue: list = field(default_factory=list)
    current_task: 'Task' = None
    finish_time: float = 0.0
    time_spent_ms: float = 0.0

    # Checks is the node is free if queue is empty
    def is_free(self):
        return self.current_task is None and len(self.queue) == 0

    # Reads chunks and counts the number of missing chunks in its cache
    def read_chunks(self, chunks):
        missing_chunks = 0
        for chunk in chunks:
            if chunk in self.cache:
                del self.cache[chunk]
            else:
                missing_chunks += 1
            self.cache[chunk] = True

        while len(self.cache) > self.chunk_capacity:
            oldest_chunk = next(iter(self.cache))
            del self.cache[oldest_chunk]

        return missing_chunks

    # Count number of missing chunks without any real changes to cache
    def count_missing_chunks(self, chunks):
        missing_chunks = 0
        for chunk in chunks:
            if chunk not in self.cache:
                missing_chunks += 1
        return missing_chunks

def make_nodes(node_count, speed_ratio, chunk_capacity, seed):
    rng_from_seed = random.Random(seed)
    nodes = []
    for i in range(node_count):
        node = Node(
            id=i,
            speed_ratio=rng_from_seed.uniform(1, speed_ratio),
            chunk_capacity=chunk_capacity
        )
        nodes.append(node)
    return nodes

# Debug testing
if __name__ == "__main__":
    nodes = Node(id=0, speed_ratio=1, chunk_capacity=5)

    print("Expected True, Got:", nodes.is_free())
    nodes.queue.append("task1")
    print("Expected False, Got:", nodes.is_free())
    nodes.queue.pop()
    print("Expected True, Got:", nodes.is_free())

    print("Expected 2, Got:", nodes.read_chunks(["a", "b"]))
    print("Expected 0, Got:", nodes.read_chunks(["b"]))
    print("Expected 1, Got:", nodes.read_chunks(["c"]))
    print("Expected 1, Got:", nodes.read_chunks(["c", "d"]))
    print("Cache contents:", list(nodes.cache))

    # Randomization test
    seed1 = [node.speed_ratio for node in make_nodes(5, 2, 5, seed=1)]
    seed1again = [node.speed_ratio for node in make_nodes(5, 2, 5, seed=1)]
    seed2 = [node.speed_ratio for node in make_nodes(5, 2, 5, seed=2)]
    
    if (seed1 == seed1again) and (seed1 != seed2):
        print("Randomization test passed.")
    else:
        print("Randomization test failed.")
    print("Seed 1:", seed1)
    print("Seed 1 again:", seed1again)
    print("Seed 2:", seed2)

    test_node = Node(id=1, speed_ratio=1, chunk_capacity=5)
    print("Expected 2, Got:", test_node.count_missing_chunks(["a", "b"]))
    test_node.read_chunks(["a"])
    print("Expected 1, Got:", test_node.count_missing_chunks(["a", "b"]))
    print("Expected a, Got:", list(test_node.cache))