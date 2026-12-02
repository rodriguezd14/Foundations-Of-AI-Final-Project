# Warehouse Robot Placement

A Python program that finds safe positions for four warehouse robots on a square grid so that no two robots face each other. It compares two search algorithms, **Backtracking** and **Min-Conflicts**, on **execution time** and **number of states explored**, and includes a Tkinter GUI for placing the robots visually.

## The placement problem

Each robot occupies one cell. A pair of robots conflicts if they share a row, column, or diagonal. The rules are the same as the classic four-queens puzzle, with robots shown in place of queens.

The current configuration is set by `GRID_SIZE` and `NUM_ROBOTS` in `robot_placement.py`. The GUI uses a fixed 4 × 4 grid and starts with four robots in randomly selected distinct cells.

## Requirements

- Python 3.8 or newer
- Pillow for the GUI (`PIL`); the command-line solver and benchmark use only the Python standard library
- Tkinter for the GUI (usually included with Python; on some Linux distributions it is installed separately)

## Requirements and Usage

- Python 3.8 or newer.
- `robot_placement.py` uses only the standard library.
- `GUI-app.py` also needs Tkinter (bundled with most Python installs) and [Pillow](https://pypi.org/project/pillow/), which is listed in `requirements.txt`.

### Setting up a virtual environment

Run these commands from the project folder.

**1. Create the virtual environment** (only needed once):

```bash
# Windows
python -m venv .venv

# macOS / Linux
python3 -m venv .venv
```

**2. Activate it** (needed in every new terminal):

| Shell | Command |
|---|---|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `.venv\Scripts\activate.bat` |
| Windows Git Bash | `source .venv/Scripts/activate` |
| macOS / Linux | `source .venv/bin/activate` |

When it is active, your prompt starts with `(.venv)`.

If PowerShell says running scripts is disabled, allow local scripts for your user once, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**3. Install the required packages** (with the venv active):

```bash
pip install -r requirements.txt
```

**4. Deactivate** when you are done:

```bash
deactivate
```

### Running the programs

With the venv active, run the benchmark:

```bash
python robot_placement.py
```

Run the GUI:

```bash
python GUI-app.py
```

The grid size and number of robots are set by `GRID_SIZE` and `NUM_ROBOTS` at the top of `robot_placement.py`. The number of benchmark runs per algorithm is `RUNS` in the main block (default 10).

```bash
python robot_placement.py
```

The script runs backtracking and min-conflicts ten times each by default. It prints per-run time, states, validity, and solution, followed by min/average/max/population standard deviation summaries and a valid arrangement when one was found. Timings vary by machine, and min-conflicts is randomized.

- `conflict(a, b)` returns `True` if robots at cells `a` and `b` share a row, column, or diagonal.
- `ALL_CELLS` is the list of every `(row, col)` cell, which is each robot's domain.
- `is_valid(robots)` independently checks that a returned arrangement has the right number of robots and satisfies every pairwise constraint.

### 2. Backtracking: `backtracking()`

```bash
python GUI-app.py
```

The window opens with four robots randomly placed on the board. Use **Randomly Rearrange Robots** to reposition them, or choose a solver and press **Rearrange Robots** to request a conflict-free arrangement. The checkbox selects min-conflicts; when unchecked, the app uses backtracking. The status line shows the latest run's time and state count, while the panel below records runs and summarizes time, states, and success rate for each algorithm.

It only finds out a choice was bad when a later robot has no legal cell, so it wastes effort on dead ends. Because it is deterministic, it explores the same number of states (274 on a 4×4 grid) and returns the same solution every run.

## Algorithms and metrics

### 3. Min-Conflicts: `min_conflicts(max_steps=1000, max_restarts=20)`

`run_once(algorithm)` measures one run with `time.perf_counter()`, counts the algorithm's states, and checks the result with `is_valid()`. The state counts have different meanings in the two solvers:

1. Place one robot in each row, in a random column.
2. If no robot is in conflict, the arrangement is valid and the search stops.
3. Otherwise pick a random **conflicted** robot and move it, within its row, to the column with the **fewest conflicts** (ties are broken randomly).
4. Repeat. If `max_steps` is reached without a solution, restart from a new random arrangement (up to `max_restarts` times). If every restart fails, it returns `None`.

Because it is randomized, the number of states and the solution found differ between runs.

**States counted:** every candidate column evaluated for the moved robot (4 per step on a 4×4 grid).

### 4. Benchmarking and per-run statistics

- `run_once(algorithm)` runs a solver once and returns that run's stats: `solution`, `time_ms` (wall-clock, via `time.perf_counter()`), `states`, and `valid`.
- `summarize(values)` returns `(min, avg, max, std dev)` for a list of numbers.
- `benchmark(algorithm, runs)` calls `run_once` repeatedly and returns every run's stats, min/avg/max/std dev for time and states, the success rate, and the first valid solution.
- `print_run_table(name, result)` prints one row per run for an algorithm.
- `print_grid(robots)` prints the grid with robots as `R1`–`R4` and empty cells as `.`.

The main block runs each algorithm `RUNS` times and prints:

1. a **per-run table** for each algorithm,
2. a **summary table** comparing the algorithms, and
3. an example arrangement and robot coordinates for each algorithm.

### 5. GUI: `GUI-app.py`

Shows the 4×4 grid with four robot images placed in random cells.

- **Rearrange Robots** solves the placement with the selected algorithm and moves the robots to the solution.
- **Use Min-Conflicts** checkbox: checked uses Min-Conflicts, unchecked uses Backtracking.
- **Randomly Rearrange Robots** scatters the robots into random, distinct cells (not necessarily a valid arrangement).
- **Stats panel** (bottom of the window): each solver run is logged with its run number, algorithm, time, states, and whether it was valid. Above the log, a running summary for each algorithm shows the run count, average time, average/min/max states, and success rate. The status bar shows the latest run's time and state count.

![Min-conflicts execution time across ten runs](Min-Conflicts-Time-Graph.png)

![Backtracking and min-conflicts state counts across ten runs](Backtracking-vs-MinConflict-States.png)

## Project files

| File | Purpose |
|---|---|
| **Time (ms)** | Wall-clock time for one solver call |
| **States** | Number of states examined (defined per algorithm above) |
| **Success** | Percentage of runs that returned a valid arrangement |
| **Min / Avg / Max / Std Dev** | Spread of time and states across all runs of an algorithm |

## Example Output

Results from one run on a 4×4 grid with 4 robots (exact timings vary by machine; per-run tables shortened here):

```
Backtracking: per-run results
  Run     Time (ms)    States   Valid   Solution
---------------------------------------------------------------------------
    1        0.1408       274     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
    2        0.1261       274     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
  ...

Min-Conflicts: per-run results
  Run     Time (ms)    States   Valid   Solution
---------------------------------------------------------------------------
    1        0.1400        32     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
    2        0.2071        80     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
    3        0.0997        36     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
    4        0.1068        44     yes   [(0, 2), (1, 0), (2, 3), (3, 1)]
    5        0.0147         4     yes   [(0, 1), (1, 3), (2, 0), (3, 2)]
  ...

SUMMARY (10 runs per algorithm)
===========================================================================
Algorithm       Metric             Min        Avg        Max    Std Dev
-----------------------------------------------------------------------
Backtracking    Time (ms)       0.1024     0.1267     0.1784     0.0211
                States           274.0      274.0      274.0        0.0
                Success                                          100.0%
-----------------------------------------------------------------------
Min-Conflicts   Time (ms)       0.0147     0.1190     0.2071     0.0474
                States             4.0       44.8       80.0       19.8
                Success                                          100.0%
-----------------------------------------------------------------------
```

One valid arrangement (rows top to bottom, columns left to right):

```
  . R1  .  .
  .  .  . R2
 R3  .  .  .
  .  . R4  .
```

## Interpreting the Results

- **Backtracking** is deterministic: zero variance in states, and the only timing variation comes from the machine.
- **Min-Conflicts** explores far fewer states on average (about 45 vs 274 here), but the count varies widely between runs depending on the random start. It occasionally solves the puzzle almost immediately (4 states) and finds both of the 4×4 grid's two solutions.
- On a 4×4 grid, the average times are close because each Min-Conflicts step does extra work scoring every column. On much larger grids, backtracking blows up combinatorially, while min-conflicts typically stays fast.

## Extending the Program

- Add another solver as a function `solver() -> (solution, states)` and append it to the `algorithms` list in the main block. It will automatically get per-run and summary stats.
- Change `conflict` to model other collision rules (for example, extra restricted zones in the warehouse).

## Files

| File | Description |
|---|---|
| `robot_placement.py` | The solvers, per-run benchmark, and statistics |
| `GUI-app.py` | Tkinter GUI with solver buttons and a stats panel |
| `AmazonRobot.png` | Robot image used by the GUI |
| `requirements.txt` | Python packages needed by the GUI |
| `README.md` | This document |
