import argparse
import heapq
import math
import random
import time

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import rcParams
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.widgets import Button


def point_in_circle(point, center, radius):
    return (point[0] - center[0]) ** 2 + (point[1] - center[1]) ** 2 <= radius ** 2


def point_on_segment(point, a, b, eps=1e-9):
    px, py = point
    ax, ay = a
    bx, by = b
    cross = (px - ax) * (by - ay) - (py - ay) * (bx - ax)
    if abs(cross) > eps:
        return False
    dot = (px - ax) * (bx - ax) + (py - ay) * (by - ay)
    if dot < -eps:
        return False
    seg_len_sq = (bx - ax) ** 2 + (by - ay) ** 2
    if dot - seg_len_sq > eps:
        return False
    return True


def point_in_polygon(point, vertices):
    # Treat boundary points as inside so obstacle edges are never passable cells.
    for i in range(len(vertices)):
        if point_on_segment(point, vertices[i], vertices[(i + 1) % len(vertices)]):
            return True

    x, y = point
    inside = False
    n = len(vertices)
    p1x, p1y = vertices[0]
    for i in range(n + 1):
        p2x, p2y = vertices[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside


class ContinuousEnvironment:
    def __init__(self, width=30, height=30):
        self.width = width
        self.height = height
        self.obstacles = []

    def add_circle(self, center, radius):
        self.obstacles.append(("circle", center, radius))

    def add_polygon(self, vertices):
        self.obstacles.append(("polygon", vertices))

    def add_rectangle(self, top_left, bottom_right):
        x1, y1 = top_left
        x2, y2 = bottom_right
        self.add_polygon([(x1, y1), (x2, y1), (x2, y2), (x1, y2)])

    def add_triangle(self, p1, p2, p3):
        self.add_polygon([p1, p2, p3])

    def point_in_obstacle(self, point):
        for obs in self.obstacles:
            if obs[0] == "circle" and point_in_circle(point, obs[1], obs[2]):
                return True
            if obs[0] == "polygon" and point_in_polygon(point, obs[1]):
                return True
        return False


def make_complex_env():
    env = ContinuousEnvironment(30, 30)
    env.add_circle((5, 5), 3)
    env.add_circle((24, 26.5), 3)
    env.add_circle((9, 11), 6)
    env.add_circle((7, 21), 5)
    # Keep a deliberate corner-overlap around (20, 10) to increase local complexity.
    env.add_rectangle((15.5, 10), (20.6, 20.2))
    env.add_triangle((20.2, 5), (25, 5), (20.2, 10.2))
    env.add_triangle((21, 15), (25, 17), (22, 24))
    env.add_circle((27.5, 4), 2)
    return env


def point_to_cell(point, step):
    return (int(round(point[0] / step)), int(round(point[1] / step)))


def cell_to_point(cell, step):
    return (cell[0] * step, cell[1] * step)


def build_grid(env, step=0.5):
    nx = int(env.width / step)
    ny = int(env.height / step)
    free = set()
    for i in range(nx + 1):
        for j in range(ny + 1):
            p = (i * step, j * step)
            if not env.point_in_obstacle(p):
                free.add((i, j))
    return free


def neighbors_8(cell):
    x, y = cell
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
        yield (x + dx, y + dy), math.sqrt(2) if dx != 0 and dy != 0 else 1.0


def astar_grid_trace(free_cells, start, goal):
    def h(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])

    pq = [(h(start, goal), 0.0, start)]
    g = {start: 0.0}
    parent = {start: None}
    expanded_cells = []

    while pq:
        _, gc, cur = heapq.heappop(pq)
        if gc > g[cur] + 1e-9:
            continue
        expanded_cells.append(cur)
        if cur == goal:
            break
        for nxt, w in neighbors_8(cur):
            if nxt not in free_cells:
                continue
            nc = gc + w
            if nc < g.get(nxt, float("inf")):
                g[nxt] = nc
                parent[nxt] = cur
                heapq.heappush(pq, (nc + h(nxt, goal), nc, nxt))

    if goal not in parent:
        return None, float("inf"), len(expanded_cells), expanded_cells

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path, g[goal], len(expanded_cells), expanded_cells


def path_cost(path):
    total = 0.0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        total += math.hypot(a[0] - b[0], a[1] - b[1])
    return total


def random_feasible_path(free_cells, start, goal, max_steps=260):
    for _ in range(180):
        cur = start
        path = [cur]
        visited = {cur}
        for _ in range(max_steps):
            if cur == goal:
                return path
            cands = [n for n, _ in neighbors_8(cur) if n in free_cells and n not in visited]
            if not cands:
                break
            cands.sort(key=lambda c: math.hypot(c[0] - goal[0], c[1] - goal[1]))
            nxt = cands[0] if random.random() < 0.8 else random.choice(cands)
            path.append(nxt)
            visited.add(nxt)
            cur = nxt
        if cur == goal:
            return path
    return None


def remove_loops(path):
    first_idx = {}
    out = []
    for node in path:
        if node in first_idx:
            out = out[: first_idx[node] + 1]
            first_idx = {n: i for i, n in enumerate(out)}
        else:
            first_idx[node] = len(out)
            out.append(node)
    return out


def crossover(p1, p2):
    commons = list(set(p1[1:-1]) & set(p2[1:-1]))
    if not commons:
        return p1[:] if random.random() < 0.5 else p2[:]
    m = random.choice(commons)
    return remove_loops(p1[: p1.index(m)] + p2[p2.index(m):])


def mutate(path, free_cells, goal):
    if len(path) <= 4:
        return path[:]
    i = random.randint(1, len(path) - 2)
    pivot = path[i - 1]
    cands = [n for n, _ in neighbors_8(pivot) if n in free_cells and n != path[i]]
    if not cands:
        return path[:]
    cur = random.choice(cands)
    new_path = path[:i] + [cur]
    visited = set(new_path)
    for _ in range(100):
        if cur == goal:
            return remove_loops(new_path)
        nexts = [n for n, _ in neighbors_8(cur) if n in free_cells and n not in visited]
        if not nexts:
            break
        nexts.sort(key=lambda c: math.hypot(c[0] - goal[0], c[1] - goal[1]))
        cur = nexts[0] if random.random() < 0.75 else random.choice(nexts)
        new_path.append(cur)
        visited.add(cur)
    return path[:]


def genetic_search_grid(free_cells, start, goal, pop_size=90, elite=12, generations=80, mutation_rate=0.22):
    population = []
    while len(population) < pop_size:
        p = random_feasible_path(free_cells, start, goal)
        if p is not None:
            population.append(remove_loops(p))

    history = []
    evaluated = 0
    for _ in range(generations):
        scored = sorted((path_cost(p), p) for p in population)
        history.append((scored[0][0], scored[0][1][:]))
        next_pop = [p[:] for _, p in scored[:elite]]
        while len(next_pop) < pop_size:
            p1 = random.choice(scored[: max(20, elite * 2)])[1]
            p2 = random.choice(scored[: max(20, elite * 2)])[1]
            child = crossover(p1, p2)
            if child[0] != start or child[-1] != goal:
                child = p1[:]
            if random.random() < mutation_rate:
                child = mutate(child, free_cells, goal)
            if child[-1] == goal:
                next_pop.append(remove_loops(child))
            evaluated += 1
        population = next_pop

    scored = sorted((path_cost(p), p) for p in population)
    history.append((scored[0][0], scored[0][1][:]))
    return scored[0][1], scored[0][0], history, evaluated


def draw_environment(ax, env):
    ax.set_facecolor("#111827")

    for obs in env.obstacles:
        if obs[0] == "circle":
            patch = Circle(obs[1], obs[2], color="#020617", ec="#64748b", lw=1.0)
            ax.add_patch(patch)
        else:
            poly = Polygon(obs[1], color="#020617", ec="#64748b", lw=1.0)
            ax.add_patch(poly)


def draw_polyline(ax, path, step, color, style="-", width=2.6, label=None):
    xs = [cell_to_point(c, step)[0] for c in path]
    ys = [cell_to_point(c, step)[1] for c in path]
    ax.plot([x + 0.15 for x in xs], [y - 0.15 for y in ys], style, lw=width + 2.5, color="#020617", alpha=0.35, zorder=4)
    ax.plot(xs, ys, style, lw=width + 3.5, color=color, alpha=0.2, zorder=5)
    ax.plot(xs, ys, style, lw=width, color=color, label=label, zorder=6)


def draw_single_bar(ax, title, a_val, ga_val, y_label):
    ax.clear()
    ax.set_facecolor("#0f172a")
    values = [max(0.0, float(a_val)), max(0.0, float(ga_val))]
    ymax = max(values) if max(values) > 0 else 1.0
    ylim_top = ymax * 1.16

    for idx, val in enumerate(values):
        # Soft shadow to fake depth.
        shadow = Rectangle((idx - 0.24 + 0.05, ymax * 0.015), 0.48, val, facecolor="#020617", alpha=0.35, zorder=1)
        ax.add_patch(shadow)

    bars_a = ax.bar([0], [values[0]], color="#22d3ee", width=0.48, label="A*", zorder=3)
    bars_ga = ax.bar([1], [values[1]], color="#f59e0b", width=0.48, label="GA", zorder=3)

    for bar in list(bars_a) + list(bars_ga):
        x = bar.get_x()
        w = bar.get_width()
        h = bar.get_height()
        top_face = Polygon(
            [(x, h), (x + w, h), (x + w + 0.05, h + ymax * 0.02), (x + 0.05, h + ymax * 0.02)],
            closed=True,
            facecolor="#e2e8f0",
            edgecolor="none",
            alpha=0.18,
            zorder=4,
        )
        ax.add_patch(top_face)

    def fmt(v):
        return f"{v:.1f}" if v < 100 else f"{v:.0f}"

    for idx, val in enumerate(values):
        ax.text(idx, val + ylim_top * 0.03, fmt(val), ha="center", va="bottom", color="#f8fafc", fontsize=9, zorder=5)

    ax.set_ylim(0, ylim_top)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["A*", "GA"], color="#e2e8f0")
    ax.set_title(title, color="#e2e8f0", fontsize=10)
    ax.set_ylabel(y_label, color="#e2e8f0", fontsize=9)
    ax.tick_params(colors="#e2e8f0")
    ax.grid(axis="y", color="#334155", alpha=0.25)


def launch_interactive_compare(env, step, start_cell, goal_cell, astar_data, ga_data, total_seconds=10.0):
    rcParams["font.family"] = ["Segoe UI", "Trebuchet MS", "DejaVu Sans"]
    rcParams["axes.titleweight"] = "semibold"

    a_path, a_cost, a_effort, expanded_trace, a_ms = astar_data
    ga_path, ga_cost, history, ga_effort, ga_ms = ga_data

    fig = plt.figure(figsize=(16, 9), facecolor="#070a13")
    gs = fig.add_gridspec(4, 2, width_ratios=[1.40, 1.0], wspace=0.08)
    ax_map = fig.add_subplot(gs[:, 0])
    ax_cost = fig.add_subplot(gs[0, 1])
    ax_time = fig.add_subplot(gs[1, 1])
    ax_effort = fig.add_subplot(gs[2, 1])
    ax_hist = fig.add_subplot(gs[3, 1])

    for ax in (ax_map, ax_cost, ax_time, ax_effort, ax_hist):
        ax.set_facecolor("#0f1525")

    fig.suptitle("A* vs GA Performance Studio", color="#f8fafc", fontsize=17, y=0.98)

    status_text = fig.text(0.02, 0.02, "Press Start to replay A* and GA side by side", color="#e2e8f0", fontsize=10)
    btn_start_ax = fig.add_axes([0.84, 0.01, 0.12, 0.05])
    btn_start = Button(btn_start_ax, "Start", color="#0f766e", hovercolor="#0d9488")
    btn_start.label.set_color("#e2e8f0")

    timer = fig.canvas.new_timer(interval=33)
    state = {"running": False, "start_t": 0.0}

    def redraw(progress):
        ax_map.clear()
        ax_map.set_facecolor("#0f1525")
        draw_environment(ax_map, env)

        sx, sy = cell_to_point(start_cell, step)
        gx, gy = cell_to_point(goal_cell, step)
        ax_map.scatter([sx], [sy], s=180, c="#22d3ee", alpha=0.25, zorder=5)
        ax_map.scatter([sx], [sy], c="#22d3ee", s=110, edgecolors="#0f172a", linewidths=1.5, zorder=6)
        ax_map.scatter([gx], [gy], s=180, c="#22c55e", alpha=0.25, zorder=5)
        ax_map.scatter([gx], [gy], c="#22c55e", s=110, edgecolors="#0f172a", linewidths=1.5, zorder=6)
        ax_map.text(sx + 0.4, sy + 0.4, "START", color="#22d3ee", fontsize=9, fontweight="bold", 
                    path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")], zorder=7)
        ax_map.text(gx + 0.4, gy + 0.4, "GOAL", color="#22c55e", fontsize=9, fontweight="bold",
                    path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")], zorder=7)

        expanded_show = int(len(expanded_trace) * progress)
        if expanded_show > 0:
            ex = [cell_to_point(c, step)[0] for c in expanded_trace[:expanded_show]]
            ey = [cell_to_point(c, step)[1] for c in expanded_trace[:expanded_show]]
            colors = plt.cm.Blues([0.3 + 0.5 * i / max(1, expanded_show) for i in range(expanded_show)])
            ax_map.scatter(ex, ey, c=colors, s=8, alpha=0.45, label="A* explored", zorder=3)

        a_prefix_len = max(2, int(len(a_path) * progress))
        if a_prefix_len <= len(a_path):
            draw_polyline(ax_map, a_path[:a_prefix_len], step, color="#22d3ee", style="-", width=2.8, label="A* running")

        gen_idx = min(len(history) - 1, int((len(history) - 1) * progress))
        ga_cur_path = history[gen_idx][1]
        draw_polyline(ax_map, ga_cur_path, step, color="#f59e0b", style="--", width=2.5, label="GA current best")

        if progress >= 0.999:
            draw_polyline(ax_map, a_path, step, color="#22d3ee", style="-", width=3.5, label="A* final")
            draw_polyline(ax_map, ga_path, step, color="#f59e0b", style="--", width=3.2, label="GA final")

        ax_map.set_xlim(0, env.width)
        ax_map.set_ylim(0, env.height)
        ax_map.set_aspect("equal", adjustable="box")
        ax_map.set_title("Interactive A* vs GA on Complex Obstacle Map", color="#e2e8f0")
        ax_map.grid(color="#334155", alpha=0.2)
        ax_map.tick_params(colors="#e2e8f0")
        lg = ax_map.legend(facecolor="#1e293b", edgecolor="#334155", fontsize=8)
        if lg:
            for t in lg.get_texts():
                t.set_color("#e2e8f0")

        draw_single_bar(ax_cost, "Path Cost", a_cost * progress, ga_cost * progress, "cost")
        draw_single_bar(ax_time, "Runtime", a_ms * progress, ga_ms * progress, "ms")
        draw_single_bar(ax_effort, "Search Effort", a_effort * progress, ga_effort * progress, "nodes/evals")

        ax_hist.clear()
        ax_hist.set_facecolor("#0f172a")
        hist_n = max(2, gen_idx + 1)
        ys = [v for v, _ in history[:hist_n]]
        xs = list(range(len(ys)))
        if len(xs) >= 2:
            x_shadow = [x + 0.12 for x in xs]
            y_shadow = [y - max(ys) * 0.01 for y in ys]
            ax_hist.plot(x_shadow, y_shadow, color="#020617", lw=3.2, alpha=0.45, zorder=1)

        main_line = ax_hist.plot(xs, ys, color="#f59e0b", lw=2.6, zorder=3)[0]
        main_line.set_path_effects([pe.Stroke(linewidth=4.2, foreground="#78350f", alpha=0.35), pe.Normal()])
        ax_hist.fill_between(xs, ys, [min(ys)] * len(ys), color="#f59e0b", alpha=0.12, zorder=2)
        ax_hist.scatter([xs[-1]], [ys[-1]], c="#22c55e", s=58, edgecolors="#d1fae5", linewidths=0.8, zorder=4)
        ax_hist.text(xs[-1], ys[-1] + max(ys) * 0.02, f"{ys[-1]:.2f}", color="#f8fafc", fontsize=9, ha="center")
        ax_hist.set_title("GA best-cost convergence", color="#e2e8f0", fontsize=10)
        ax_hist.set_xlabel("generation", color="#e2e8f0", fontsize=9)
        ax_hist.set_ylabel("cost", color="#e2e8f0", fontsize=9)
        if ys:
            y_min = min(ys)
            y_max = max(ys)
            span = max(0.8, (y_max - y_min) * 0.2)
            ax_hist.set_ylim(y_min - span * 0.15, y_max + span)
        ax_hist.tick_params(colors="#e2e8f0")
        ax_hist.grid(color="#334155", alpha=0.25)

        if progress < 0.999:
            status_text.set_text(
                f"Running... {progress * 100:.0f}% | A* explored={expanded_show}/{len(expanded_trace)} | "
                f"GA generation={gen_idx}/{len(history)-1}"
            )
        else:
            status_text.set_text(
                f"Done in ~{total_seconds:.1f}s | A*: cost={a_cost:.2f}, time={a_ms:.2f}ms, effort={a_effort} | "
                f"GA: cost={ga_cost:.2f}, time={ga_ms:.2f}ms, effort~{ga_effort}"
            )

        fig.canvas.draw_idle()

    def ease_in_out(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3.0 - 2.0 * t)

    def on_tick():
        if not state["running"]:
            return
        elapsed = time.perf_counter() - state["start_t"]
        progress = min(1.0, elapsed / total_seconds)
        progress = ease_in_out(progress)
        redraw(progress)
        if progress >= 1.0:
            state["running"] = False
            timer.stop()

    def on_start(_):
        state["running"] = True
        state["start_t"] = time.perf_counter()
        redraw(0.0)
        timer.start()

    timer.add_callback(on_tick)
    btn_start.on_clicked(on_start)

    redraw(0.0)
    plt.tight_layout(rect=[0, 0.06, 1, 1])
    plt.show()


def parse_args():
    parser = argparse.ArgumentParser(description="A* vs GA on complex obstacle map")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--step", type=float, default=0.5, help="grid step in continuous map")
    parser.add_argument("--duration", type=float, default=10.0, help="interactive playback duration in seconds")
    parser.add_argument("--no-gui", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    random.seed(args.seed)

    env = make_complex_env()
    free_cells = build_grid(env, step=args.step)
    start = point_to_cell((0, 0), args.step)
    goal = point_to_cell((30, 30), args.step)

    if start not in free_cells or goal not in free_cells:
        raise RuntimeError("Start/goal falls inside obstacle under current step resolution")

    t0 = time.perf_counter()
    a_path, a_cost, a_effort, expanded_trace = astar_grid_trace(free_cells, start, goal)
    t1 = time.perf_counter()

    t2 = time.perf_counter()
    ga_path, ga_cost, history, ga_effort = genetic_search_grid(free_cells, start, goal)
    t3 = time.perf_counter()

    a_ms = (t1 - t0) * 1000.0
    ga_ms = (t3 - t2) * 1000.0

    print("=== Complex-map comparison ===")
    print(f"A*: cost={a_cost:.2f}, time={a_ms:.2f}ms, expanded={a_effort}, path_nodes={len(a_path)}")
    print(f"GA: cost={ga_cost:.2f}, time={ga_ms:.2f}ms, evaluated~{ga_effort}, path_nodes={len(ga_path)}")
    print(f"Gap = {(ga_cost - a_cost) / a_cost * 100:.2f}%")

    if not args.no_gui:
        astar_data = (a_path, a_cost, a_effort, expanded_trace, a_ms)
        ga_data = (ga_path, ga_cost, history, ga_effort, ga_ms)
        launch_interactive_compare(env, args.step, start, goal, astar_data, ga_data, total_seconds=args.duration)
