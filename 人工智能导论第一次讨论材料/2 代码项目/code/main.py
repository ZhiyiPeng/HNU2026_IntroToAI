import argparse
import sys
import os
import threading
import tkinter as tk
from tkinter import ttk, font

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ga_iterative_visual
import ga_vs_astar_visual
import astar_trace_visual
import heuristic_visualizer


class LauncherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Search Algorithm Visualization Suite")
        self.root.geometry("600x620")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f172a")
        
        self.center_window()
        self.setup_styles()
        self.create_widgets()
        
    def center_window(self):
        self.root.update_idletasks()
        width = 600
        height = 620
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure(
            "Title.TLabel",
            background="#0f172a",
            foreground="#f8fafc",
            font=("Segoe UI", 24, "bold")
        )
        
        style.configure(
            "Subtitle.TLabel",
            background="#0f172a",
            foreground="#94a3b8",
            font=("Segoe UI", 11)
        )
        
    def create_widgets(self):
        title_frame = tk.Frame(self.root, bg="#0f172a")
        title_frame.pack(pady=(30, 10))
        
        title_label = ttk.Label(
            title_frame,
            text="Algorithm Visualizer",
            style="Title.TLabel"
        )
        title_label.pack()
        
        subtitle_label = ttk.Label(
            title_frame,
            text="Search Algorithm Visualization Suite",
            style="Subtitle.TLabel"
        )
        subtitle_label.pack(pady=(5, 0))
        
        separator = tk.Frame(self.root, height=2, bg="#1e293b")
        separator.pack(fill="x", padx=50, pady=15)
        
        buttons_frame = tk.Frame(self.root, bg="#0f172a")
        buttons_frame.pack(pady=5)
        
        self.create_module_button(
            buttons_frame,
            "A* Search",
            "Step-by-step A* algorithm visualization with search tree",
            "#22d3ee",
            "#0891b2",
            self.run_astar
        )
        
        self.create_module_button(
            buttons_frame,
            "Genetic Algorithm",
            "Interactive GA path evolution on Romania map",
            "#f59e0b",
            "#d97706",
            self.run_ga
        )
        
        self.create_module_button(
            buttons_frame,
            "A* vs GA",
            "Compare A* and GA performance on obstacle map",
            "#a855f7",
            "#7c3aed",
            self.run_comparison
        )
        
        self.create_module_button(
            buttons_frame,
            "Heuristic Theory",
            "Visualize admissibility and consistency concepts",
            "#ec4899",
            "#db2777",
            self.run_heuristic_viz
        )
        
        exit_frame = tk.Frame(self.root, bg="#0f172a")
        exit_frame.pack(side="bottom", pady=20)
        
        exit_btn = tk.Button(
            exit_frame,
            text="Exit",
            font=("Segoe UI", 10),
            fg="#94a3b8",
            bg="#1e293b",
            activebackground="#334155",
            activeforeground="#f8fafc",
            relief="flat",
            cursor="hand2",
            width=12,
            command=self.root.quit
        )
        exit_btn.pack()
        
    def create_module_button(self, parent, title, description, color, hover_color, command):
        frame = tk.Frame(parent, bg="#0f172a")
        frame.pack(pady=6)
        
        btn = tk.Button(
            frame,
            text=title,
            font=("Segoe UI", 14, "bold"),
            fg="#0f172a",
            bg=color,
            activebackground=hover_color,
            activeforeground="#0f172a",
            relief="flat",
            cursor="hand2",
            width=32,
            height=2,
            command=lambda: self.launch_module(command)
        )
        btn.pack()
        
        desc_label = tk.Label(
            frame,
            text=description,
            font=("Segoe UI", 9),
            fg="#64748b",
            bg="#0f172a"
        )
        desc_label.pack(pady=(3, 0))
        
        def on_enter(e):
            btn.configure(bg=hover_color)
            
        def on_leave(e):
            btn.configure(bg=color)
            
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
    def launch_module(self, command):
        self.root.withdraw()
        thread = threading.Thread(target=self.run_module_thread, args=(command,))
        thread.daemon = True
        thread.start()
        
    def run_module_thread(self, command):
        try:
            command()
        except Exception as e:
            print(f"Error: {e}")
        finally:
            self.root.after(0, self.root.deiconify)
            
    def run_ga(self):
        ga_iterative_visual.launch_ui(None, None, 42)
        
    def run_astar(self):
        astar_trace_visual.run_visualization("Fagaras", "Craiova", no_gui=False)
        
    def run_comparison(self):
        import random
        import time
        
        random.seed(42)
        
        env = ga_vs_astar_visual.make_complex_env()
        free_cells = ga_vs_astar_visual.build_grid(env, step=0.5)
        start = ga_vs_astar_visual.point_to_cell((0, 0), 0.5)
        goal = ga_vs_astar_visual.point_to_cell((30, 30), 0.5)
        
        if start not in free_cells or goal not in free_cells:
            print("Error: Start/goal falls inside obstacle")
            return
            
        t0 = time.perf_counter()
        a_path, a_cost, a_effort, expanded_trace = ga_vs_astar_visual.astar_grid_trace(free_cells, start, goal)
        t1 = time.perf_counter()
        
        t2 = time.perf_counter()
        ga_path, ga_cost, history, ga_effort = ga_vs_astar_visual.genetic_search_grid(
            free_cells, start, goal,
            pop_size=90, elite=12, generations=80, mutation_rate=0.22
        )
        t3 = time.perf_counter()
        
        a_ms = (t1 - t0) * 1000.0
        ga_ms = (t3 - t2) * 1000.0
        
        astar_data = (a_path, a_cost, a_effort, expanded_trace, a_ms)
        ga_data = (ga_path, ga_cost, history, ga_effort, ga_ms)
        
        ga_vs_astar_visual.launch_interactive_compare(
            env, 0.5, start, goal, astar_data, ga_data,
            total_seconds=10.0
        )
        
    def run_heuristic_viz(self):
        viz_root = tk.Tk()
        app = heuristic_visualizer.HeuristicVisualizer(viz_root)
        viz_root.mainloop()


def main():
    root = tk.Tk()
    app = LauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
