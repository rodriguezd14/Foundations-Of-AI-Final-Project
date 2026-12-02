import tkinter as tk
from PIL import Image, ImageTk
from pathlib import Path
import random
import robot_placement


GRID_SIZE = 4
LINE_COLOR = "#333333"
CELL_COLOR = "#ffffff"


def draw_grid(event=None):
    """Draw a square 4x4 grid, keeping it centered as the window resizes."""
    canvas.delete("grid")

    width = canvas.winfo_width()
    height = canvas.winfo_height()
    size = min(width, height) - 40
    if size <= 0:
        return

    left = (width - size) / 2
    top = (height - size) / 2
    cell_size = size / GRID_SIZE

    # White background for the board.
    canvas.create_rectangle(
        left, top, left + size, top + size,
        fill=CELL_COLOR, outline=LINE_COLOR, width=2, tags="grid"
    )

    # Draw the internal row and column lines.
    for index in range(1, GRID_SIZE):
        offset = index * cell_size
        canvas.create_line(
            left + offset, top, left + offset, top + size,
            fill=LINE_COLOR, width=2, tags="grid"
        )
        canvas.create_line(
            left, top + offset, left + size, top + offset,
            fill=LINE_COLOR, width=2, tags="grid"
        )

    # Keep robots centered in their cells when the window changes size.
    for robot in robots:
        robot.redraw()


class Robot:
    """A robot that can be placed in any cell of the board."""

    _next_id = 1

    def __init__(self, canvas, image):
        self.canvas = canvas
        self.image = image
        self.row = None
        self.column = None
        self.item_id = canvas.create_image(
            0, 0, image=self.image, state="hidden",
            tags=("robot", f"robot_{Robot._next_id}")
        )
        Robot._next_id += 1

    def place(self, row, column):
        """Place the robot in the given zero-based grid cell."""
        if not (0 <= row < GRID_SIZE and 0 <= column < GRID_SIZE):
            raise ValueError("Robot position must be inside the grid.")
        self.row = row
        self.column = column
        self.redraw()

    def redraw(self):
        """Center the robot image in its cell, if it has been placed."""
        if self.row is None or self.column is None:
            return

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        size = min(width, height) - 40
        if size <= 0:
            return

        cell_size = size / GRID_SIZE
        left = (width - size) / 2
        top = (height - size) / 2
        x = left + (self.column + 0.5) * cell_size
        y = top + (self.row + 0.5) * cell_size
        self.canvas.coords(self.item_id, x, y)
        self.canvas.itemconfigure(self.item_id, state="normal")
        # The grid is redrawn on resize, so keep the robot above its lines.
        self.canvas.tag_raise(self.item_id)


def create_random_robots(count=4):
    """Create robots and place each in a randomly chosen grid cell."""
    cells = [(row, column) for row in range(GRID_SIZE) for column in range(GRID_SIZE)]
    if count > len(cells):
        raise ValueError("There are not enough grid cells for that many robots.")

    for row, column in random.sample(cells, count):
        robot = Robot(canvas, tk_image)
        robots.append(robot)
        robot.place(row, column)


def rearrange_robots():
    """Arrange robots without conflicts using the selected solver."""
    if use_min_conflicts.get():
        algorithm = robot_placement.min_conflicts
        algorithm_name = "Min-Conflicts"
    else:
        algorithm = robot_placement.backtracking
        algorithm_name = "Backtracking"

    run = robot_placement.run_once(algorithm)
    record_run(algorithm_name, run)

    if not run["valid"]:
        status.config(text=f"{algorithm_name} did not find a valid arrangement. Try again.")
        return

    for robot, (row, column) in zip(robots, run["solution"]):
        robot.place(row, column)
    status.config(
        text=f"{algorithm_name}: {run['time_ms']:.4f} ms, {run['states']} states."
    )


def record_run(algorithm_name, run):
    """Log one solver run and refresh the per-algorithm summary."""
    run_history.setdefault(algorithm_name, []).append(run)
    run_number = sum(len(runs) for runs in run_history.values())

    stats_log.config(state=tk.NORMAL)
    stats_log.insert(
        tk.END,
        f"{run_number:>4}  {algorithm_name:<14}{run['time_ms']:>11.4f}"
        f"{run['states']:>9}{'yes' if run['valid'] else 'no':>7}\n",
    )
    stats_log.see(tk.END)
    stats_log.config(state=tk.DISABLED)

    lines = []
    for name, runs in run_history.items():
        _, avg_time, _, _ = robot_placement.summarize([r["time_ms"] for r in runs])
        low, avg_states, high, _ = robot_placement.summarize([r["states"] for r in runs])
        success = sum(r["valid"] for r in runs) / len(runs) * 100
        lines.append(
            f"{name}: {len(runs)} runs | avg {avg_time:.4f} ms | "
            f"states avg {avg_states:.1f} (min {low}, max {high}) | "
            f"success {success:.0f}%"
        )
    summary.config(text="\n".join(lines))


def randomly_rearrange_robots():
    """Move the existing robots to randomly selected, distinct cells."""
    cells = [(row, column) for row in range(GRID_SIZE) for column in range(GRID_SIZE)]
    for robot, (row, column) in zip(robots, random.sample(cells, len(robots))):
        robot.place(row, column)
    status.config(text="Robots randomly rearranged.")


window = tk.Tk()
window.geometry("800x800")
window.title("Robot Placement Game")

# Load the image relative to this script, so it works from any working directory.
image_path = Path(__file__).with_name("AmazonRobot.png")
pil_image = Image.open(image_path)
pil_image = pil_image.resize((110, 82), Image.Resampling.LANCZOS)
tk_image = ImageTk.PhotoImage(pil_image, master=window)

controls = tk.Frame(window)
controls.pack(fill=tk.X)
tk.Button(
    controls,
    text="Rearrange Robots",
    command=rearrange_robots,
).pack(side=tk.LEFT, padx=8, pady=6)
tk.Button(
    controls,
    text="Randomly Rearrange Robots",
    command=randomly_rearrange_robots,
).pack(side=tk.LEFT, padx=8, pady=6)
use_min_conflicts = tk.BooleanVar(value=False)
tk.Checkbutton(
    controls,
    text="Use Min-Conflicts (unchecked: Backtracking)",
    variable=use_min_conflicts,
).pack(side=tk.LEFT, padx=8, pady=6)
status = tk.Label(controls, text="Robots are randomly placed.", anchor="w")
status.pack(side=tk.LEFT, padx=8)

# Stats panel: a log of every solver run plus a running summary per algorithm.
stats_frame = tk.Frame(window)
stats_frame.pack(side=tk.BOTTOM, fill=tk.X)
summary = tk.Label(
    stats_frame, text="No solver runs yet.", anchor="w", justify=tk.LEFT,
    font=("Consolas", 9)
)
summary.pack(fill=tk.X, padx=8, pady=(4, 0))
tk.Label(
    stats_frame,
    text=f"{'Run':>4}  {'Algorithm':<14}{'Time (ms)':>11}{'States':>9}{'Valid':>7}",
    anchor="w", font=("Consolas", 9, "bold")
).pack(fill=tk.X, padx=8)
stats_log = tk.Text(stats_frame, height=8, font=("Consolas", 9), state=tk.DISABLED)
stats_log.pack(fill=tk.X, padx=8, pady=(0, 6))
run_history = {}

canvas = tk.Canvas(window, background="#eeeeee", highlightthickness=0)
canvas.pack(fill=tk.BOTH, expand=True)
canvas.bind("<Configure>", draw_grid)

robots = []
create_random_robots(4)

window.mainloop()