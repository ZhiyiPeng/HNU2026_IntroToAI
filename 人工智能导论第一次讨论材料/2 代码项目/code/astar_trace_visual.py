import argparse
import heapq
import math
import time
import tkinter as tk
from tkinter import messagebox
from collections import defaultdict
from dataclasses import dataclass

import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import rcParams
from matplotlib.patches import FancyBboxPatch
from matplotlib.widgets import Button, TextBox

# Undirected Romania map reconstructed from the provided reference dictionary.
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


@dataclass
class SearchNode:
    node_id: int
    state: str
    parent_id: int | None
    g: float
    h: float
    f: float
    depth: int


def make_undirected_graph(directed_weighted: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    graph: dict[str, dict[str, float]] = defaultdict(dict)
    for src, neighbors in directed_weighted.items():
        for dst, w in neighbors.items():
            graph[src][dst] = w
            graph[dst][src] = w
    return dict(graph)


def heuristic(city: str, goal: str) -> float:
    return abs(SLD_TO_BUCHAREST[goal] - SLD_TO_BUCHAREST[city])


def dijkstra_shortest_to_goal(graph: dict[str, dict[str, float]], goal: str) -> dict[str, float]:
    dist = {city: math.inf for city in graph}
    dist[goal] = 0.0
    pq: list[tuple[float, str]] = [(0.0, goal)]

    while pq:
        d, cur = heapq.heappop(pq)
        if d > dist[cur]:
            continue
        for nxt, w in graph[cur].items():
            nd = d + w
            if nd < dist[nxt]:
                dist[nxt] = nd
                heapq.heappush(pq, (nd, nxt))
    return dist


def verify_admissible(graph: dict[str, dict[str, float]], goal: str) -> list[tuple[str, float, float, bool]]:
    best = dijkstra_shortest_to_goal(graph, goal)
    rows = []
    for city in sorted(graph):
        h_val = heuristic(city, goal)
        rows.append((city, h_val, best[city], h_val <= best[city] + 1e-9))
    return rows


def reconstruct_by_id(nodes: dict[int, SearchNode], node_id: int) -> list[int]:
    route: list[int] = []
    cur = node_id
    while cur is not None:
        route.append(cur)
        parent = nodes[cur].parent_id
        cur = parent if parent is not None else None
    route.reverse()
    return route


def astar_trace(start: str, goal: str, graph: dict[str, dict[str, float]]):
    t0 = time.perf_counter()
    counter = 0
    root = SearchNode(counter, start, None, 0.0, heuristic(start, goal), heuristic(start, goal), 0)
    nodes: dict[int, SearchNode] = {counter: root}

    frontier: list[tuple[float, float, int]] = [(root.f, root.g, root.node_id)]
    edges: list[tuple[int, int]] = []
    steps: list[dict] = []
    expanded_ids: list[int] = []
    generated_total = 0

    best_g_for_state: dict[str, float] = {start: 0.0}
    goal_id: int | None = None

    while frontier:
        _, _, cur_id = heapq.heappop(frontier)
        cur = nodes[cur_id]
        expanded_ids.append(cur_id)

        if cur.g > best_g_for_state.get(cur.state, math.inf) + 1e-9:
            continue

        generated_ids = []
        for nxt in sorted(graph[cur.state]):
            w = graph[cur.state][nxt]
            g2 = cur.g + w
            if g2 + 1e-9 >= best_g_for_state.get(nxt, math.inf):
                continue
            best_g_for_state[nxt] = g2
            counter += 1
            child = SearchNode(
                node_id=counter,
                state=nxt,
                parent_id=cur_id,
                g=g2,
                h=heuristic(nxt, goal),
                f=g2 + heuristic(nxt, goal),
                depth=cur.depth + 1,
            )
            nodes[counter] = child
            edges.append((cur_id, counter))
            generated_ids.append(counter)
            generated_total += 1
            heapq.heappush(frontier, (child.f, child.g, child.node_id))

        frontier_snapshot = sorted((nodes[nid] for _, _, nid in frontier), key=lambda n: (n.f, n.g, n.node_id))
        steps.append(
            {
                "expanded": cur_id,
                "generated": generated_ids,
                "frontier": [n.node_id for n in frontier_snapshot],
                "expanded_so_far": expanded_ids.copy(),
            }
        )

        if cur.state == goal:
            goal_id = cur_id
            break

    t1 = time.perf_counter()
    stats = {
        "expanded": len(expanded_ids),
        "generated": generated_total,
        "elapsed_ms": (t1 - t0) * 1000.0,
    }
    return nodes, edges, steps, goal_id, stats


def tree_layout(nodes: dict[int, SearchNode]) -> dict[int, tuple[float, float]]:
    by_depth: dict[int, list[int]] = defaultdict(list)
    max_depth = 0
    for node_id, node in nodes.items():
        by_depth[node.depth].append(node_id)
        max_depth = max(max_depth, node.depth)

    pos: dict[int, tuple[float, float]] = {}
    for depth in sorted(by_depth):
        layer = sorted(by_depth[depth])
        width = max(1, len(layer))
        for i, node_id in enumerate(layer):
            x = (i + 1) / (width + 1)
            y = 1.0 - depth / (max_depth + 1.0)
            pos[node_id] = (x, y)
    return pos


def run_visualization(start: str, goal: str, no_gui: bool = False):
    rcParams["font.family"] = ["Segoe UI", "Trebuchet MS", "DejaVu Sans"]
    rcParams["axes.titleweight"] = "semibold"

    graph = make_undirected_graph(DIRECTED_WEIGHTED)
    cities = sorted(graph.keys())
    city_to_index = {city: i + 1 for i, city in enumerate(cities)}
    
    if start not in graph:
        start = "Fagaras"
    if goal not in graph:
        goal = "Craiova"

    def compute_astar(s: str, g: str):
        return astar_trace(s, g, graph)

    nodes, edges, steps, goal_id, stats = compute_astar(start, goal)
    pos_tree = tree_layout(nodes)

    final_path_ids = reconstruct_by_id(nodes, goal_id) if goal_id is not None else []
    final_path_states = [nodes[nid].state for nid in final_path_ids]

    print("=== Admissibility check table: h(n) <= h*(n)? ===")
    for city, h_val, best, ok in verify_admissible(graph, goal):
        print(f"{city:10s} h={h_val:7.1f}  h*={best:7.1f}  ok={ok}")

    print("\n=== A* expansion trace (TREE-SEARCH style with g-improvement pruning) ===")
    for i, step in enumerate(steps, start=1):
        n = nodes[step["expanded"]]
        frontier_text = ", ".join(
            f"{nodes[fid].state}(f={nodes[fid].f:.1f})" for fid in step["frontier"]
        )
        print(f"Step {i:02d}: expand {n.state} [g={n.g:.1f}, h={n.h:.1f}, f={n.f:.1f}]")
        print(f"         frontier -> [{frontier_text}]")

    if goal_id is not None:
        print("\nSolution path:", " -> ".join(final_path_states))
        print("Total cost:", f"{nodes[goal_id].g:.1f}")
        print(f"Search effort: expanded={stats['expanded']}, generated={stats['generated']}")
        print(f"Elapsed time: {stats['elapsed_ms']:.2f} ms")
    else:
        print("\nNo path found.")

    if no_gui:
        return

    fig = plt.figure(figsize=(16, 9), facecolor="#070a13")
    gs = fig.add_gridspec(1, 2, width_ratios=[1.5, 1.0], wspace=0.08)
    ax_map = fig.add_subplot(gs[0, 0])
    right = gs[0, 1].subgridspec(4, 1, height_ratios=[0.52, 0.20, 0.14, 0.14], hspace=0.10)
    ax_tree = fig.add_subplot(right[0, 0])
    ax_log = fig.add_subplot(right[1, 0])
    ax_city = fig.add_subplot(right[2, 0])
    ax_ops = fig.add_subplot(right[3, 0])

    for ax in (ax_map, ax_tree, ax_log, ax_city, ax_ops):
        ax.set_facecolor("#0f1525")

    fig.suptitle("A* Search Intelligence Panel", color="#f8fafc", fontsize=17, y=0.98)

    ax_log.set_title("Live Analytics", color="#e2e8f0", fontsize=11, pad=8)
    ax_log.set_xticks([])
    ax_log.set_yticks([])
    ax_log.set_xlim(0, 1)
    ax_log.set_ylim(0, 1)
    log_text = ax_log.text(0.03, 0.95, "", va="top", color="#e2e8f0", fontsize=10, linespacing=1.5)

    ax_city.set_title("City Selection", color="#e2e8f0", fontsize=11, pad=8)
    ax_city.set_xticks([])
    ax_city.set_yticks([])
    ax_city.set_xlim(0, 1)
    ax_city.set_ylim(0, 1)

    pos_city = ax_city.get_position()
    cx0, cy0, cw, ch = pos_city.x0, pos_city.y0, pos_city.width, pos_city.height
    ax_start_input = fig.add_axes([cx0 + 0.04 * cw, cy0 + 0.25 * ch, 0.42 * cw, 0.50 * ch])
    ax_goal_input = fig.add_axes([cx0 + 0.52 * cw, cy0 + 0.25 * ch, 0.42 * cw, 0.50 * ch])

    for aux in (ax_start_input, ax_goal_input):
        aux.set_facecolor("#1e293b")
        aux.set_xticks([])
        aux.set_yticks([])

    tb_start = TextBox(ax_start_input, "Start", initial=str(city_to_index[start]))
    tb_goal = TextBox(ax_goal_input, "Goal", initial=str(city_to_index[goal]))
    for tb in (tb_start, tb_goal):
        tb.label.set_color("#93c5fd")
        tb.text_disp.set_color("#fbbf24")

    ax_ops.set_title("Playback", color="#e2e8f0", fontsize=11, pad=8)
    ax_ops.set_xticks([])
    ax_ops.set_yticks([])
    ax_ops.set_xlim(0, 1)
    ax_ops.set_ylim(0, 1)

    pos = ax_ops.get_position()
    x0, y0, w, h = pos.x0, pos.y0, pos.width, pos.height
    btn_prev_ax = fig.add_axes([x0 + 0.04 * w, y0 + 0.25 * h, 0.20 * w, 0.50 * h])
    btn_next_ax = fig.add_axes([x0 + 0.28 * w, y0 + 0.25 * h, 0.20 * w, 0.50 * h])
    btn_auto_ax = fig.add_axes([x0 + 0.52 * w, y0 + 0.25 * h, 0.20 * w, 0.50 * h])
    btn_apply_ax = fig.add_axes([x0 + 0.76 * w, y0 + 0.25 * h, 0.20 * w, 0.50 * h])
    b1 = Button(btn_prev_ax, "Prev", color="#1e293b", hovercolor="#334155")
    b2 = Button(btn_next_ax, "Next", color="#1e293b", hovercolor="#334155")
    b3 = Button(btn_auto_ax, "Auto", color="#0f766e", hovercolor="#0d9488")
    b4 = Button(btn_apply_ax, "Apply", color="#7c3aed", hovercolor="#8b5cf6")
    b1.label.set_color("#e2e8f0")
    b2.label.set_color("#e2e8f0")
    b3.label.set_color("#e2e8f0")
    b4.label.set_color("#e2e8f0")

    index = {"i": 0}
    auto_state = {"running": False, "step_pos": 0.0, "last_t": 0.0, "speed": 2.8}
    popup_state = {"shown": False}
    timer = fig.canvas.new_timer(interval=33)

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

    def update_visualization(new_start, new_goal):
        nonlocal nodes, edges, steps, goal_id, stats, pos_tree, final_path_ids, final_path_states
        nodes, edges, steps, goal_id, stats = compute_astar(new_start, new_goal)
        pos_tree = tree_layout(nodes)
        final_path_ids = reconstruct_by_id(nodes, goal_id) if goal_id is not None else []
        final_path_states = [nodes[nid].state for nid in final_path_ids]
        index["i"] = 0
        auto_state["running"] = False
        auto_state["step_pos"] = 0.0
        popup_state["shown"] = False
        timer.stop()
        draw(0)
        fig.canvas.draw_idle()

    def show_result_popup_once():
        if popup_state["shown"] or goal_id is None:
            return
        popup_state["shown"] = True
        content = (
            "A* search completed.\n\n"
            f"Path: {' -> '.join(final_path_states)}\n"
            f"Total cost: {nodes[goal_id].g:.1f}\n"
            f"Elapsed time: {stats['elapsed_ms']:.2f} ms\n"
            f"Expanded nodes: {stats['expanded']}\n"
            f"Generated nodes: {stats['generated']}"
        )
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showinfo("A* Result", content)
            root.destroy()
        except Exception:
            print(content)

    def draw(step_value: float):
        step_i = int(max(0, min(len(steps) - 1, math.floor(step_value))))
        blend = max(0.0, min(1.0, step_value - step_i))
        ax_map.clear()
        ax_tree.clear()
        ax_map.set_facecolor("#0f1525")
        ax_tree.set_facecolor("#0f1525")

        step = steps[step_i]
        next_step = steps[min(step_i + 1, len(steps) - 1)]
        expanded = set(step["expanded_so_far"])
        frontier = set(step["frontier"])
        current = step["expanded"]
        goal_set = set(final_path_ids)

        # Draw map edges.
        drawn = set()
        for u, nbrs in graph.items():
            x1, y1 = ROMANIA_POS[u]
            for v in nbrs:
                key = tuple(sorted((u, v)))
                if key in drawn:
                    continue
                drawn.add(key)
                x2, y2 = ROMANIA_POS[v]
                ax_map.plot([x1, x2], [y1, y2], color="#334155", lw=1.2, zorder=1)

        # Highlight final path on map.
        if goal_id is not None and step_i == len(steps) - 1:
            for a, b in zip(final_path_states, final_path_states[1:]):
                x1, y1 = ROMANIA_POS[a]
                x2, y2 = ROMANIA_POS[b]
                ax_map.plot([x1 + 2, x2 + 2], [y1 - 2, y2 - 2], color="#020617", lw=5.0, alpha=0.4, zorder=1)
                ax_map.plot([x1, x2], [y1, y2], color="#22c55e", lw=6.0, alpha=0.25, zorder=2)
                ax_map.plot([x1, x2], [y1, y2], color="#22c55e", lw=3.0, zorder=3)

        for city, (x, y) in ROMANIA_POS.items():
            nid_candidates = [nid for nid, n in nodes.items() if n.state == city]
            best_city_node = None
            if nid_candidates:
                best_city_node = min((nodes[nid] for nid in nid_candidates), key=lambda n: (n.f, n.g, n.node_id))
            in_expanded = any(nid in expanded for nid in nid_candidates)
            in_frontier = any(nid in frontier for nid in nid_candidates)
            in_current = any(nid == current for nid in nid_candidates)
            in_goal_path = any(nid in goal_set for nid in nid_candidates)

            color = "#94a3b8"
            size = 40
            if in_expanded:
                color = "#38bdf8"
                size = 58
            if in_frontier:
                color = "#f59e0b"
                size = 62
            if in_goal_path and step_i == len(steps) - 1:
                color = "#22c55e"
                size = 76
            if in_current:
                color = "#f97316"
                size = 90

            ax_map.scatter([x], [y], s=size * 1.5, c=color, alpha=0.2, zorder=3)
            ax_map.scatter([x], [y], s=size, c=color, zorder=4, edgecolors="#0f172a", linewidths=0.8)
            
            city_idx = city_to_index[city]
            label_text = f"{city_idx}:{city}"
            offset_x, offset_y = 5, 4
            if city in ["Bucharest", "Pitesti", "Craiova"]:
                offset_y = -10
            if city in ["Eforie", "Hirsova", "Urziceni", "Vaslui"]:
                offset_x = -42
            ax_map.text(
                x + offset_x, y + offset_y, label_text, fontsize=8, color="#e2e8f0",
                fontweight="bold" if in_current or in_goal_path else "normal",
                path_effects=[pe.withStroke(linewidth=2.5, foreground="#0f172a")],
                zorder=6
            )
            if best_city_node is not None and (in_expanded or in_frontier or in_current):
                ax_map.text(
                    x + offset_x,
                    y + offset_y - 11,
                    f"{best_city_node.g:.0f}+{best_city_node.h:.0f}={best_city_node.f:.0f}",
                    fontsize=7,
                    color="#93c5fd",
                    path_effects=[pe.withStroke(linewidth=2, foreground="#0f172a")],
                    zorder=6
                )

        ax_map.set_title("Romania Map View", color="#e2e8f0")
        ax_map.set_xticks([])
        ax_map.set_yticks([])

        # Draw search tree.
        visible_ids = set(step["expanded_so_far"]) | set(step["frontier"]) | set(step["generated"])
        if step_i < len(steps) - 1 and blend > 0:
            visible_ids |= set(next_step["generated"])
        for p, c in edges:
            if p in visible_ids and c in visible_ids:
                x1, y1 = pos_tree[p]
                x2, y2 = pos_tree[c]
                col = "#475569"
                lw = 1.0
                alpha = 1.0
                if step_i < len(steps) - 1 and c in set(next_step["generated"]) and c not in set(step["generated"]):
                    alpha = blend
                if p in goal_set and c in goal_set and step_i == len(steps) - 1:
                    col = "#22c55e"
                    lw = 2.2
                ax_tree.plot([x1, x2], [y1, y2], color=col, lw=lw, zorder=1, alpha=alpha)

        for nid in sorted(visible_ids):
            x, y = pos_tree[nid]
            node = nodes[nid]
            color = "#94a3b8"
            size = 80
            alpha = 1.0
            if nid in step["expanded_so_far"]:
                color = "#38bdf8"
            if nid in step["frontier"]:
                color = "#f59e0b"
            if step_i < len(steps) - 1 and nid in set(next_step["generated"]) and nid not in set(step["generated"]):
                alpha = 0.35 + 0.65 * blend
            if nid in goal_set and step_i == len(steps) - 1:
                color = "#22c55e"
                size = 96
            if nid == current:
                color = "#f97316"
                size = 120
            ax_tree.scatter([x], [y], s=size * 1.3, c=color, alpha=0.25 * alpha, zorder=1)
            ax_tree.scatter([x], [y], s=size, c=color, edgecolors="#0f172a", linewidths=0.8, zorder=2, alpha=alpha)
            ax_tree.text(
                x + 0.005,
                y + 0.01,
                f"{node.state}\n{node.g:.0f}+{node.h:.0f}={node.f:.0f}",
                fontsize=6.5,
                color="#e2e8f0",
                alpha=alpha,
                path_effects=[pe.withStroke(linewidth=2, foreground="#0f172a")],
                zorder=3
            )

        ax_tree.set_title("Search Tree View", color="#e2e8f0", fontsize=11)
        ax_tree.set_xticks([])
        ax_tree.set_yticks([])

        n = nodes[current]
        fig.suptitle(
            f"Step {step_i + 1}/{len(steps)}  expand={n.state}  g={n.g:.1f}  h={n.h:.1f}  f={n.f:.1f}",
            color="#e2e8f0",
            fontsize=12,
        )
        summary_lines = [
            f"Step: {step_i + 1}/{len(steps)}",
            f"Expanded now: {n.state}",
            f"g/h/f: {n.g:.1f} / {n.h:.1f} / {n.f:.1f}",
            f"Expanded count: {len(step['expanded_so_far'])}",
        ]
        if goal_id is not None and step_i == len(steps) - 1:
            summary_lines.extend(
                [
                    "Search finished",
                    f"Total cost: {nodes[goal_id].g:.1f}",
                    f"Elapsed: {stats['elapsed_ms']:.2f} ms",
                    f"expanded/generated: {stats['expanded']} / {stats['generated']}",
                    f"Path: {' -> '.join(final_path_states)}",
                ]
            )
            show_result_popup_once()
        log_text.set_text("\n".join(summary_lines))

    def on_prev(_):
        index["i"] = max(0, index["i"] - 1)
        draw(index["i"])
        fig.canvas.draw_idle()

    def on_next(_):
        index["i"] = min(len(steps) - 1, index["i"] + 1)
        draw(index["i"])
        fig.canvas.draw_idle()

    def auto_tick():
        if not auto_state["running"]:
            return
        now = time.perf_counter()
        dt = max(0.0, now - auto_state["last_t"])
        auto_state["last_t"] = now
        auto_state["step_pos"] += dt * auto_state["speed"]

        if auto_state["step_pos"] >= len(steps) - 1:
            auto_state["step_pos"] = float(len(steps) - 1)
            index["i"] = len(steps) - 1
            draw(auto_state["step_pos"])
            fig.canvas.draw_idle()
            auto_state["running"] = False
            timer.stop()
            return
        index["i"] = int(auto_state["step_pos"])
        draw(auto_state["step_pos"])
        fig.canvas.draw_idle()

    def on_auto(_):
        index["i"] = 0
        auto_state["step_pos"] = 0.0
        auto_state["last_t"] = time.perf_counter()
        draw(0.0)
        auto_state["running"] = True
        timer.start()

    def on_apply(_):
        new_start = parse_city_token(tb_start.text)
        new_goal = parse_city_token(tb_goal.text)
        if new_start is None or new_goal is None:
            print("Invalid city. Use city number (1-20) or exact city name.")
            return
        if new_start == new_goal:
            print("Start and Goal cannot be the same city.")
            return
        tb_start.set_val(str(city_to_index[new_start]))
        tb_goal.set_val(str(city_to_index[new_goal]))
        update_visualization(new_start, new_goal)

    timer.add_callback(auto_tick)

    b1.on_clicked(on_prev)
    b2.on_clicked(on_next)
    b3.on_clicked(on_auto)
    b4.on_clicked(on_apply)

    draw(0)
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()


def parse_args():
    parser = argparse.ArgumentParser(description="Trace A* on Romania map with map+tree visualization.")
    parser.add_argument("--start", default="Fagaras", help="Start city")
    parser.add_argument("--goal", default="Craiova", help="Goal city")
    parser.add_argument("--no-gui", action="store_true", help="Print trace only, do not open matplotlib window")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_visualization(args.start, args.goal, no_gui=args.no_gui)
