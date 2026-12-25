# Thesis parameters for experimental setup
TASK_GRID_SIZE = (16, 16, 16)  # (x, y, z) dimensions of the grid
PHASES = [
    ("phase_1", 25.8, 1),  # (name, cost_ms, reach)
    ("phase_2", 52.8, 1),
    ("phase_3", 0.9, 0)
]
READ_MS = 24
SEEDS = range(20)

# [Number of nodes, Runtime variation, Memory, Phases]
SCENARIOS = {
    "0_base":                 (10, 2, 256, PHASES),
    "1_many_nodes":           (20, 2, 256, PHASES),
    "2_few_nodes":            (4, 2, 256, PHASES),
    "3_equal_nodes":          (10, 1, 256, PHASES),
    "4_very_unequal_nodes":   (10, 10, 256, PHASES),
    "5_low_memory":           (10, 2, 4, PHASES),
    "6_long_chains":          (10, 2, 256, (PHASES*2))
}