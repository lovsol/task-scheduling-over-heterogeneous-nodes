#import random
from dataclasses import dataclass, field

@dataclass
class Node:
    id: int
    speed_ratio: float
    chunk_capacity: int
    cache: dict = field(default_factory=dict)
    queue: list = field(default_factory=list)
    current_task: 'Task' = None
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

def make_nodes(node_count, speed_ratio, chunk_capacity):
    nodes = []
    for i in range(node_count):
        node = Node(
            id=i,
            speed_ratio=speed_ratio, # Add randomized?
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