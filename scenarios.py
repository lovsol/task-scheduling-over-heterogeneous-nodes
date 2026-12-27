# Thesis parameters for experimental setup
TASK_GRID_SIZE = (16, 16, 16)  # (x, y, z) dimensions of the grid
PHASES = [
    ("phase_1", 25.8, 1),  # (name, cost_ms, reach)
    ("phase_2", 52.8, 1),
    ("phase_3", 0.9, 0)
]
READ_MS = 5.2   
SEEDS = range(20) # 20 for real experiment run

# [Number of nodes, Runtime variation, Memory, Phases, Read per chunk (ms)]
SCENARIOS = {
    "0_base":                 (10, 2, 256, PHASES, READ_MS),
    "1_many_nodes":           (20, 2, 256, PHASES, READ_MS),
    "2_few_nodes":            (4, 2, 256, PHASES, READ_MS),
    "3_equal_nodes":          (10, 1, 256, PHASES, READ_MS),
    "4_very_unequal_nodes":   (10, 10, 256, PHASES, READ_MS),
    "5_low_memory":           (10, 2, 4, PHASES, READ_MS),
    "6_long_chains":          (10, 2, 256, (PHASES*2), READ_MS),
    "7_read_0.5ms":             (10, 2, 256, PHASES, 0.5),
    "8_read_2ms":             (10, 2, 256, PHASES, 2),
    "9_read_16ms":             (10, 2, 256, PHASES, 16),
    "10_read_32ms":             (10, 2, 256, PHASES, 32),
    "11_read_64ms":             (10, 2, 256, PHASES, 64),
    "12_read_128ms":             (10, 2, 256, PHASES, 128),
}