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