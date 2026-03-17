import argparse
import heapq
import math
import random
import time
from collections import defaultdict

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import rcParams
from matplotlib.patches import FancyBboxPatch
from matplotlib.widgets import Button, TextBox

DIRECTED_WEIGHTED = {
    "Arad": {"Zerind": 75, "Sibiu": 140, "Timisoara": 118},
    "Bucharest": {"Urziceni": 85, "Pitesti": 101, "Giurgiu": 90, "Fagaras": 211},
    "Craiova": {"Drobeta": 120, "Rimnicu": 146, "Pitesti": 138},
    "Drobeta": {"Mehadia": 75},
    "Eforie": {"Hirsova": 86},
    "Fagaras": {"Sibiu": 99},
    "Hirsova": {"Urziceni": 98},
    "Iasi": {"Vaslui": 92, "Neamt": 87},
    "Lugoj": {"Timisoara": 111, "Mehadia": 70},
    "Oradea": {"Zerind": 71, "Sibiu": 151},
    "Pitesti": {"Rimnicu": 97},
    "Rimnicu": {"Sibiu": 80},
    "Urziceni": {"Vaslui": 142},
}

ROMANIA_POS = {
    "Arad": (91, 492),
    "Bucharest": (400, 327),
    "Craiova": (253, 288),
    "Drobeta": (165, 299),
    "Eforie": (562, 293),
    "Fagaras": (305, 449),
    "Giurgiu": (375, 270),
    "Hirsova": (534, 350),
    "Iasi": (473, 506),
    "Lugoj": (165, 379),
    "Mehadia": (168, 339),
    "Neamt": (406, 537),
    "Oradea": (131, 571),
    "Pitesti": (320, 368),
    "Rimnicu": (233, 410),
    "Sibiu": (207, 457),
    "Timisoara": (94, 410),
    "Urziceni": (456, 350),
    "Vaslui": (509, 444),
    "Zerind": (108, 531),
}

SLD_TO_BUCHAREST = {
    "Arad": 366,
    "Bucharest": 0,
    "Craiova": 160,
    "Drobeta": 242,
    "Eforie": 161,
    "Fagaras": 178,
    "Giurgiu": 77,
    "Hirsova": 151,
    "Iasi": 266,
    "Lugoj": 244,
    "Mehadia": 241,
    "Neamt": 234,
    "Oradea": 380,
    "Pitesti": 98,
    "Rimnicu": 193,
    "Sibiu": 253,
    "Timisoara": 329,
    "Urziceni": 80,
    "Vaslui": 199,
    "Zerind": 374,
}


def make_undirected_graph(directed_weighted):
    graph = defaultdict(dict)
    for src, nbrs in directed_weighted.items():
        for dst, w in nbrs.items():
            graph[src][dst] = w
            graph[dst][src] = w
    return dict(graph)


def heuristic(city, goal):
    return abs(SLD_TO_BUCHAREST[goal] - SLD_TO_BUCHAREST[city])


def path_cost(path, graph):
    return sum(graph[path[i]][path[i + 1]] for i in range(len(path) - 1))


def shortest_path_dijkstra(graph, start, goal):
    pq = [(0.0, start)]
    dist = {start: 0.0}
    parent = {start: None}

    while pq:
        d, cur = heapq.heappop(pq)
        if d > dist[cur] + 1e-9:
            continue
        if cur == goal:
            break
        for nxt, w in graph[cur].items():
            nd = d + w
            if nd < dist.get(nxt, float("inf")):
                dist[nxt] = nd
                parent[nxt] = cur
                heapq.heappush(pq, (nd, nxt))

    if goal not in dist:
        return float("inf"), []

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return dist[goal], path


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


def random_walk_path(graph, start, goal, max_steps=28):
    for _ in range(120):
        cur = start
        path = [cur]
        visited = {cur}
        for _ in range(max_steps):
            if cur == goal:
                return path
            choices = [n for n in graph[cur] if n not in visited]
            if not choices:
                break
            choices.sort(key=lambda c: heuristic(c, goal))
            nxt = choices[0] if random.random() < 0.65 else random.choice(choices)
            path.append(nxt)
            visited.add(nxt)
            cur = nxt
        if cur == goal:
            return path
    return None


def crossover(p1, p2):
    commons = list(set(p1[1:-1]) & set(p2[1:-1]))
    if not commons:
        return p1[:] if random.random() < 0.5 else p2[:]
    mid = random.choice(commons)
    i, j = p1.index(mid), p2.index(mid)
    return remove_loops(p1[:i] + p2[j:])


def mutate(path, graph, goal):
    if len(path) <= 3:
        return path[:]
    i = random.randint(1, len(path) - 2)
    prev = path[i - 1]
    candidates = [n for n in graph[prev] if n != path[i]]
    if not candidates:
        return path[:]
    n0 = random.choice(candidates)
    new_path = path[:i] + [n0]

    cur = n0
    visited = set(new_path)
    for _ in range(18):
        if cur == goal:
            return remove_loops(new_path)
        choices = [n for n in graph[cur] if n not in visited]
        if not choices:
            break
        choices.sort(key=lambda c: heuristic(c, goal))
        cur = choices[0] if random.random() < 0.75 else random.choice(choices)
        new_path.append(cur)
        visited.add(cur)
    return path[:] if new_path[-1] != goal else remove_loops(new_path)


class InteractiveGA:
    def __init__(self, graph, start, goal, seed=42, pop_size=80, elite=10, mutation_rate=0.25):
        self.graph = graph
        self.seed = seed
        self.pop_size = pop_size
        self.elite = elite
        self.mutation_rate = mutation_rate

        self.reset(start=start, goal=goal, seed=seed)

    def _is_optimal(self, path):
        return abs(path_cost(path, self.graph) - self.opt_cost) <= 1e-9

    def _init_population_non_optimal(self):
        population = []
        attempts = 0
        max_attempts = max(2000, self.pop_size * 150)

        while len(population) < self.pop_size and attempts < max_attempts:
            attempts += 1
            p = random_walk_path(self.graph, self.start, self.goal)
            if p is None:
                continue
            p = remove_loops(p)
            if len(p) < 2 or p[0] != self.start or p[-1] != self.goal:
                continue
            if self._is_optimal(p):
                continue
            population.append(p)

        # Corner-case fallback: keep GA usable even on sparse maps.
        while len(population) < self.pop_size:
            p = random_walk_path(self.graph, self.start, self.goal)
            if p is None:
                break
            p = remove_loops(p)
            if len(p) >= 2 and p[0] == self.start and p[-1] == self.goal:
                population.append(p)

        if not population:
            raise RuntimeError(f"Cannot build an initial population from {self.start} to {self.goal}")
        return population

    def reset(self, start=None, goal=None, seed=None):
        if seed is not None:
            self.seed = seed
        if start is not None:
            self.start = start
        if goal is not None:
            self.goal = goal

        random.seed(self.seed)
        self.opt_cost, self.opt_path = shortest_path_dijkstra(self.graph, self.start, self.goal)

        self.population = self._init_population_non_optimal()

        self.generation = 0
        self.best_path = min(self.population, key=lambda p: path_cost(p, self.graph))
        self.best_cost = path_cost(self.best_path, self.graph)

        # Ensure generation-0 path is not already the globally optimal answer.
        if self._is_optimal(self.best_path):
            for _ in range(200):
                candidate = mutate(self.best_path, self.graph, self.goal)
                candidate = remove_loops(candidate)
                if candidate[-1] == self.goal and not self._is_optimal(candidate):
                    self.best_path = candidate
                    self.best_cost = path_cost(candidate, self.graph)
                    break

        self.history = [(0, self.best_cost)]

    def step_generations(self, n):
        t0 = time.perf_counter()
        n = max(1, int(n))
        for _ in range(n):
            scored = sorted((path_cost(p, self.graph), p) for p in self.population)
            elites = [p[:] for _, p in scored[: self.elite]]
            next_pop = elites[:]

            while len(next_pop) < self.pop_size:
                p1 = random.choice(scored[: max(20, self.elite * 2)])[1]
                p2 = random.choice(scored[: max(20, self.elite * 2)])[1]
                child = crossover(p1, p2)
                if child[0] != self.start or child[-1] != self.goal:
                    child = p1[:]
                if random.random() < self.mutation_rate:
                    child = mutate(child, self.graph, self.goal)
                if child[-1] == self.goal:
                    next_pop.append(remove_loops(child))

            self.population = next_pop
            self.generation += 1

            gen_best = min(self.population, key=lambda p: path_cost(p, self.graph))
            gen_best_cost = path_cost(gen_best, self.graph)
            if gen_best_cost < self.best_cost:
                self.best_cost = gen_best_cost
                self.best_path = gen_best[:]
            self.history.append((self.generation, self.best_cost))

        t1 = time.perf_counter()
        return (t1 - t0) * 1000.0


def draw_path(ax, path, color, style="-", width=2.8, label=None):
    xs = [ROMANIA_POS[c][0] for c in path]
    ys = [ROMANIA_POS[c][1] for c in path]
    ax.plot(xs, ys, style, lw=width, color=color, label=label, zorder=5)


def interpolated_xy_path(path_a, path_b, alpha):
    alpha = max(0.0, min(1.0, alpha))
    pa = [ROMANIA_POS[c] for c in path_a]
    pb = [ROMANIA_POS[c] for c in path_b]
    n = max(len(pa), len(pb))
    pa += [pa[-1]] * (n - len(pa))
    pb += [pb[-1]] * (n - len(pb))

    xs = [(1.0 - alpha) * pa[i][0] + alpha * pb[i][0] for i in range(n)]
    ys = [(1.0 - alpha) * pa[i][1] + alpha * pb[i][1] for i in range(n)]
    return xs, ys


def launch_ui(start, goal, seed):
    rcParams["font.family"] = ["Segoe UI", "Trebuchet MS", "DejaVu Sans"]
    rcParams["axes.titleweight"] = "semibold"

    graph = make_undirected_graph(DIRECTED_WEIGHTED)
    cities = sorted(graph.keys())

    init_start = start if start in graph else "Fagaras"
    init_goal = goal if goal in graph else "Craiova"
    ga = InteractiveGA(graph, init_start, init_goal, seed=seed)

    city_to_index = {city: i + 1 for i, city in enumerate(cities)}
    status = {"warn": "", "last_ms": 0.0}

    fig = plt.figure(figsize=(16, 9), facecolor="#070a13")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.08)
    ax_map = fig.add_subplot(gs[0, 0])
    right = gs[0, 1].subgridspec(3, 1, height_ratios=[0.44, 0.30, 0.26], hspace=0.12)
    ax_hist = fig.add_subplot(right[0, 0])
    ax_log = fig.add_subplot(right[1, 0])
    ax_ops = fig.add_subplot(right[2, 0])

    for ax in (ax_map, ax_hist, ax_log, ax_ops):
        ax.set_facecolor("#0f1525")

    fig.suptitle("Romania Route Evolution Dashboard", color="#f8fafc", fontsize=17, y=0.98)

    ax_log.set_title("Live Analytics", color="#e2e8f0", fontsize=11, pad=8)
    ax_log.set_xticks([])
    ax_log.set_yticks([])
    ax_log.set_xlim(0, 1)
    ax_log.set_ylim(0, 1)

    ax_ops.set_title("Controls", color="#e2e8f0", fontsize=11, pad=8)
    ax_ops.set_xticks([])
    ax_ops.set_yticks([])
    ax_ops.set_xlim(0, 1)
    ax_ops.set_ylim(0, 1)

    log_text = ax_log.text(0.04, 0.93, "", va="top", color="#e2e8f0", fontsize=10, linespacing=1.45)

    pos = ax_ops.get_position()
    x0, y0, w, h = pos.x0, pos.y0, pos.width, pos.height

    ax_gen = fig.add_axes([x0 + 0.05 * w, y0 + 0.74 * h, 0.26 * w, 0.18 * h])
    ax_run = fig.add_axes([x0 + 0.34 * w, y0 + 0.74 * h, 0.16 * w, 0.18 * h])
    ax_run10 = fig.add_axes([x0 + 0.53 * w, y0 + 0.74 * h, 0.16 * w, 0.18 * h])
    ax_apply = fig.add_axes([x0 + 0.72 * w, y0 + 0.74 * h, 0.23 * w, 0.18 * h])

    ax_start_input = fig.add_axes([x0 + 0.05 * w, y0 + 0.35 * h, 0.43 * w, 0.22 * h])
    ax_goal_input = fig.add_axes([x0 + 0.52 * w, y0 + 0.35 * h, 0.43 * w, 0.22 * h])

    for aux in (ax_start_input, ax_goal_input):
        aux.set_facecolor("#0f1525")
        aux.set_xticks([])
        aux.set_yticks([])
        aux.set_xlim(0, 1)
        aux.set_ylim(0, 1)

    tb_gen = TextBox(ax_gen, "Gen", initial="1")
    btn_run = Button(ax_run, "Run", color="#1e293b", hovercolor="#334155")
    btn_run10 = Button(ax_run10, "+10", color="#1e293b", hovercolor="#334155")
    btn_apply = Button(ax_apply, "Apply", color="#0f766e", hovercolor="#0d9488")
    tb_start = TextBox(ax_start_input, "Start", initial=str(city_to_index[ga.start]))
    tb_goal = TextBox(ax_goal_input, "Goal", initial=str(city_to_index[ga.goal]))

    for b in (btn_run, btn_run10, btn_apply):
        b.label.set_color("#e2e8f0")

    tb_gen.label.set_color("#93c5fd")
    tb_gen.text_disp.set_color("#fbbf24")
    ax_gen.set_facecolor("#1e293b")

    for tb in (tb_start, tb_goal):
        tb.label.set_color("#93c5fd")
        tb.text_disp.set_color("#fbbf24")
        tb.ax.set_facecolor("#1e293b")

    def parse_city_token(token):
        text = (token or "").strip()
        if not text:
            return None
        if text.isdigit():
            idx = int(text)
            if 1 <= idx <= len(cities):
                return cities[idx - 1]
            return None
        for city in cities:
            if text.lower() == city.lower():
                return city
        return None

    def redraw(last_ms=0.0, path_xy=None):
        status["last_ms"] = last_ms
        ax_map.clear()
        ax_hist.clear()
        ax_map.set_facecolor("#0f1525")
        ax_hist.set_facecolor("#0f1525")

        drawn = set()
        for u, nbrs in graph.items():
            x1, y1 = ROMANIA_POS[u]
            for v in nbrs:
                e = tuple(sorted((u, v)))
                if e in drawn:
                    continue
                drawn.add(e)
                x2, y2 = ROMANIA_POS[v]
                ax_map.plot([x1, x2], [y1, y2], color="#253247", lw=1.15, zorder=1)

        for city, (x, y) in ROMANIA_POS.items():
            c = "#9ba9be"
            s = 44
            if city == ga.start:
                c, s = "#18c8ff", 120
            if city == ga.goal:
                c, s = "#22c55e", 120
            ax_map.scatter([x], [y], s=s, c=c, edgecolors="#0f172a", linewidths=0.9, zorder=3)
            ax_map.scatter([x], [y], s=s * 1.8, c=c, alpha=0.15, zorder=2)
            city_idx = city_to_index[city]
            label_text = f"{city_idx}:{city}"
            offset_x, offset_y = 6, 5
            if city in ["Bucharest", "Pitesti", "Craiova"]:
                offset_y = -12
            if city in ["Arad", "Oradea", "Zerind"]:
                offset_x = 8
            if city in ["Eforie", "Hirsova", "Urziceni", "Vaslui"]:
                offset_x = -45
            ax_map.text(
                x + offset_x, y + offset_y, label_text, color="#edf2f7", fontsize=8.5,
                fontweight="bold" if city in [ga.start, ga.goal] else "normal",
                path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")],
                zorder=6
            )

        if path_xy is None:
            line = draw_path(ax_map, ga.best_path, color="#f59e0b", style="-", width=3.4, label="GA current best")
            shadow_x = [x + 2 for x in [ROMANIA_POS[c][0] for c in ga.best_path]]
            shadow_y = [y - 2 for y in [ROMANIA_POS[c][1] for c in ga.best_path]]
            ax_map.plot(shadow_x, shadow_y, "-", lw=5.5, color="#020617", alpha=0.4, zorder=4)
            glow_line = ax_map.plot(
                [ROMANIA_POS[c][0] for c in ga.best_path],
                [ROMANIA_POS[c][1] for c in ga.best_path],
                "-", lw=6.5, color="#f59e0b", alpha=0.25, zorder=4
            )[0]
        else:
            shadow_x = [x + 2 for x in path_xy[0]]
            shadow_y = [y - 2 for y in path_xy[1]]
            ax_map.plot(shadow_x, shadow_y, "-", lw=5.5, color="#020617", alpha=0.4, zorder=4)
            ax_map.plot(path_xy[0], path_xy[1], "-", lw=6.5, color="#f59e0b", alpha=0.25, zorder=4)
            ax_map.plot(path_xy[0], path_xy[1], "-", lw=3.4, color="#f59e0b", label="GA current best", zorder=5)
        legend = ax_map.legend(facecolor="#1e293b", edgecolor="#334155", fontsize=9)
        if legend:
            for t in legend.get_texts():
                t.set_color("#e2e8f0")
        ax_map.set_title("Romania Map: Genetic Search", color="#e2e8f0", fontsize=12)
        ax_map.set_xticks([])
        ax_map.set_yticks([])

        hx = [g for g, _ in ga.history]
        hy = [c for _, c in ga.history]
        ax_hist.plot(hx, hy, color="#f59e0b", lw=2.3, path_effects=[pe.Stroke(linewidth=4, foreground="#78350f", alpha=0.3), pe.Normal()])
        ax_hist.fill_between(hx, hy, [min(hy)] * len(hy), color="#f59e0b", alpha=0.11)
        ax_hist.scatter([hx[-1]], [hy[-1]], c="#22c55e", s=78, edgecolors="#d1fae5", linewidths=1.5, zorder=5)
        ax_hist.scatter([hx[-1]], [hy[-1]], s=150, c="#22c55e", alpha=0.3, zorder=4)
        ax_hist.text(hx[-1], hy[-1] + (max(hy) - min(hy)) * 0.05, f"{hy[-1]:.1f}", 
                     color="#f8fafc", fontsize=9, ha="center", fontweight="bold")
        ax_hist.set_title("Optimization Curve", color="#e2e8f0", fontsize=11)
        ax_hist.set_xlabel("Generation", color="#e2e8f0")
        ax_hist.set_ylabel("Best cost", color="#e2e8f0")
        ax_hist.grid(alpha=0.22, color="#425268")
        ax_hist.tick_params(colors="#e2e8f0")

        lines = [
            "Session Summary",
            "",
            f"Route: {ga.start} -> {ga.goal}",
            f"Generation: {ga.generation}",
            f"Best cost: {ga.best_cost:.1f}",
            f"Optimal cost: {ga.opt_cost:.1f}",
            f"Gap: {ga.best_cost - ga.opt_cost:.1f}",
            f"Path: {' -> '.join(ga.best_path)}",
            f"Last runtime: {status['last_ms']:.2f} ms",
        ]
        if status["warn"]:
            lines.extend(["", f"Notice: {status['warn']}"])
        log_text.set_text("\n".join(lines))
        fig.canvas.draw_idle()

    def animate_path_transition(prev_path, next_path, last_ms):
        if prev_path == next_path:
            redraw(last_ms=last_ms)
            return
        frames = 16
        for frame in range(1, frames + 1):
            t = frame / frames
            alpha = t * t * (3.0 - 2.0 * t)
            redraw(last_ms=last_ms, path_xy=interpolated_xy_path(prev_path, next_path, alpha))
            plt.pause(0.018)

    def on_run(_):
        try:
            n = int(tb_gen.text)
        except ValueError:
            n = 1
        prev = ga.best_path[:]
        ms = ga.step_generations(max(1, n))
        status["warn"] = ""
        animate_path_transition(prev, ga.best_path, ms)

    def on_plus10(_):
        prev = ga.best_path[:]
        ms = ga.step_generations(10)
        status["warn"] = ""
        animate_path_transition(prev, ga.best_path, ms)

    def on_apply(_):
        new_start = parse_city_token(tb_start.text)
        new_goal = parse_city_token(tb_goal.text)
        if new_start is None or new_goal is None:
            status["warn"] = "Invalid Start/Goal. Use city number or exact city name."
            redraw(last_ms=0.0)
            return
        if new_start == new_goal:
            status["warn"] = "Start and Goal cannot be the same."
            redraw(last_ms=0.0)
            return
        try:
            ga.reset(start=new_start, goal=new_goal)
        except RuntimeError as exc:
            status["warn"] = str(exc)
            redraw(last_ms=0.0)
            return
        tb_start.set_val(str(city_to_index[ga.start]))
        tb_goal.set_val(str(city_to_index[ga.goal]))
        status["warn"] = ""
        redraw(last_ms=0.0)

    btn_run.on_clicked(on_run)
    btn_run10.on_clicked(on_plus10)
    btn_apply.on_clicked(on_apply)

    redraw(0.0)
    plt.show()


def parse_args():
    parser = argparse.ArgumentParser(description="Interactive GA iteration visualizer on Romania map")
    parser.add_argument("--start", default=None)
    parser.add_argument("--goal", default=None)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    launch_ui(args.start, args.goal, args.seed)
