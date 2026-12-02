
import random
import statistics
import time

GRID_SIZE = 4
NUM_ROBOTS = 4
ALL_CELLS = [
    (row, col)
    for row in range(GRID_SIZE)
    for col in range(GRID_SIZE)
]


# ---------------------------------------------------------------
# Conflict detection
# ---------------------------------------------------------------
def conflict(a, b):
    row1, col1 = a
    row2, col2 = b

    same_row = row1 == row2
    same_column = col1 == col2
    same_diagonal = abs(row1 - row2) == abs(col1 - col2)

    return same_row or same_column or same_diagonal


# ---------------------------------------------------------------
# Algorithm 1: Backtracking Search
# ---------------------------------------------------------------
def backtracking():
    states = 0

    def place_next(placed):
        nonlocal states

        if len(placed) == NUM_ROBOTS:
            return placed

        for cell in ALL_CELLS:
            states += 1

            if all(not conflict(cell, other) for other in placed):
                result = place_next(placed + [cell])

                if result is not None:
                    return result

        return None

    return place_next([]), states


# ---------------------------------------------------------------
# Algorithm 2: Min-Conflicts
# Start with a random arrangement.
# Move conflicting robots to positions with fewer conflicts.
# ---------------------------------------------------------------
def min_conflicts(max_steps=1000, max_restarts=20):
    states = 0

    for restart in range(max_restarts):

        # Initially place one robot in each row
        robots = [
            (row, random.randrange(GRID_SIZE))
            for row in range(NUM_ROBOTS)
        ]

        for step in range(max_steps):

            # Find robots currently involved in conflicts
            conflicted = []

            for i in range(NUM_ROBOTS):
                for j in range(NUM_ROBOTS):
                    if i != j and conflict(robots[i], robots[j]):
                        conflicted.append(i)
                        break

            # No conflicts means we found a solution
            if not conflicted:
                return robots, states

            # Randomly select a conflicting robot
            robot_index = random.choice(conflicted)
            current_row = robots[robot_index][0]

            # Evaluate every possible column
            scores = []

            for col in range(GRID_SIZE):
                candidate = (current_row, col)

                conflicts = sum(
                    conflict(candidate, robots[j])
                    for j in range(NUM_ROBOTS)
                    if j != robot_index
                )

                states += 1
                scores.append((conflicts, col))

            # Find the column with the fewest conflicts
            min_conflicts_count = min(score[0] for score in scores)

            best_columns = [
                col for conflicts, col in scores
                if conflicts == min_conflicts_count
            ]

            # Randomly choose among equally good positions
            best_column = random.choice(best_columns)

            robots[robot_index] = (current_row, best_column)

    # No solution found within the allowed attempts
    return None, states


# ---------------------------------------------------------------
# Validate solution
# ---------------------------------------------------------------
def is_valid(robots):
    if robots is None or len(robots) != NUM_ROBOTS:
        return False

    return all(
        not conflict(robots[i], robots[j])
        for i in range(NUM_ROBOTS)
        for j in range(i + 1, NUM_ROBOTS)
    )


# ---------------------------------------------------------------
# Display robot positions
# ---------------------------------------------------------------
def print_grid(robots):
    if robots is None:
        print("No valid arrangement found.")
        return

    for row in range(GRID_SIZE):
        line = ""

        for col in range(GRID_SIZE):
            if (row, col) in robots:
                robot_number = robots.index((row, col)) + 1
                line += f" R{robot_number}"
            else:
                line += "  ."

        print(line)


# ---------------------------------------------------------------
# Benchmark both algorithms
# ---------------------------------------------------------------
def run_once(algorithm):
    """Run an algorithm once and return the stats for that single run."""
    start = time.perf_counter()
    solution, states = algorithm()
    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "solution": solution,
        "time_ms": elapsed_ms,
        "states": states,
        "valid": is_valid(solution),
    }


def summarize(values):
    """Return (min, avg, max, std dev) for a list of numbers."""
    if not values:
        return 0.0, 0.0, 0.0, 0.0
    return (
        min(values),
        statistics.mean(values),
        max(values),
        statistics.pstdev(values),
    )


def benchmark(algorithm, runs):
    """Run an algorithm several times, keeping the stats of every run."""
    run_stats = [run_once(algorithm) for _ in range(runs)]

    times = [run["time_ms"] for run in run_stats]
    states = [run["states"] for run in run_stats]
    successes = sum(run["valid"] for run in run_stats)

    best_solution = next(
        (run["solution"] for run in run_stats if run["valid"]), None
    )

    return {
        "runs": run_stats,
        "solution": best_solution,
        "time": summarize(times),
        "states": summarize(states),
        "success_rate": successes / runs * 100,
    }


def print_run_table(name, result):
    """Print the stats of every individual run for one algorithm."""
    print(f"\n{name}: per-run results")
    print(f"{'Run':>5}{'Time (ms)':>14}{'States':>10}{'Valid':>8}   Solution")
    print("-" * 75)

    for i, run in enumerate(result["runs"], start=1):
        print(
            f"{i:>5}"
            f"{run['time_ms']:>14.4f}"
            f"{run['states']:>10}"
            f"{'yes' if run['valid'] else 'no':>8}   "
            f"{run['solution']}"
        )


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------
if __name__ == "__main__":

    RUNS = 10

    algorithms = [
        ("Backtracking", backtracking),
        ("Min-Conflicts", min_conflicts)
    ]

    results = []

    print("\nWAREHOUSE ROBOT POSITIONING")
    print("=" * 75)

    for name, algorithm in algorithms:
        result = benchmark(algorithm, RUNS)
        results.append((name, result))
        print_run_table(name, result)

    # Display comparison
    print(f"\n\nSUMMARY ({RUNS} runs per algorithm)")
    print("=" * 75)
    print(f"{'Algorithm':<16}{'Metric':<11}"
          f"{'Min':>11}{'Avg':>11}{'Max':>11}{'Std Dev':>11}")
    print("-" * 71)

    for name, result in results:
        for label, key, fmt in (("Time (ms)", "time", ".4f"),
                                ("States", "states", ".1f")):
            low, avg, high, std = result[key]
            print(
                f"{name if key == 'time' else '':<16}{label:<11}"
                f"{low:>11{fmt}}{avg:>11{fmt}}{high:>11{fmt}}{std:>11{fmt}}"
            )
        print(f"{'':<16}{'Success':<11}{result['success_rate']:>43.1f}%")
        print("-" * 71)

    # Display solutions
    for name, result in results:
        solution = result["solution"]

        print(f"\n{name} Robot Arrangement")
        print("-" * 35)

        if solution:
            print_grid(solution)

            print("\nRobot Coordinates:")

            for i, position in enumerate(solution):
                print(f"Robot {i + 1}: {position}")

            print("\nValid Arrangement:", is_valid(solution))

        else:
            print("No valid solution found.")