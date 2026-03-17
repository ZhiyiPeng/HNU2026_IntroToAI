import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, Arc
import numpy as np

# Set font for Chinese characters
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class HeuristicVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("启发式函数性质可视化 - Heuristic Properties")
        self.root.geometry("1100x750")
        self.root.configure(bg="#0f172a")
        
        self.current_demo = "admissible"
        self.setup_ui()
        self.show_admissible_demo()
        
    def setup_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        header_frame = tk.Frame(self.root, bg="#0f172a")
        header_frame.pack(fill="x", padx=20, pady=15)
        
        title_label = tk.Label(
            header_frame,
            text="启发式函数性质可视化 (Heuristic Properties)",
            font=("Segoe UI", 18, "bold"),
            fg="#f8fafc",
            bg="#0f172a"
        )
        title_label.pack(side="left")
        
        nav_frame = tk.Frame(self.root, bg="#0f172a")
        nav_frame.pack(fill="x", padx=20, pady=5)
        
        self.btn_admissible = tk.Button(
            nav_frame,
            text="1. 可采纳性 (Admissibility)",
            font=("Segoe UI", 11, "bold"),
            fg="#0f172a",
            bg="#22d3ee",
            activebackground="#0891b2",
            relief="flat",
            cursor="hand2",
            width=22,
            command=self.show_admissible_demo
        )
        self.btn_admissible.pack(side="left", padx=5)
        
        self.btn_consistent = tk.Button(
            nav_frame,
            text="2. 一致性 (Consistency)",
            font=("Segoe UI", 11, "bold"),
            fg="#f8fafc",
            bg="#1e293b",
            activebackground="#334155",
            relief="flat",
            cursor="hand2",
            width=22,
            command=self.show_consistency_demo
        )
        self.btn_consistent.pack(side="left", padx=5)
        
        self.btn_counterexample = tk.Button(
            nav_frame,
            text="3. 反例 (Counterexample)",
            font=("Segoe UI", 11, "bold"),
            fg="#f8fafc",
            bg="#1e293b",
            activebackground="#334155",
            relief="flat",
            cursor="hand2",
            width=22,
            command=self.show_counterexample_demo
        )
        self.btn_counterexample.pack(side="left", padx=5)
        
        self.canvas_frame = tk.Frame(self.root, bg="#0f1525")
        self.canvas_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.info_frame = tk.Frame(self.root, bg="#1e293b")
        self.info_frame.pack(fill="x", padx=20, pady=20)
        
        self.info_title = tk.Label(
            self.info_frame,
            text="",
            font=("Segoe UI", 13, "bold"),
            fg="#22d3ee",
            bg="#1e293b",
            anchor="w",
            padx=15,
            pady=8
        )
        self.info_title.pack(fill="x")
        
        self.info_text = tk.Label(
            self.info_frame,
            text="",
            font=("Segoe UI", 11),
            fg="#e2e8f0",
            bg="#1e293b",
            justify="left",
            anchor="nw",
            padx=15,
            pady=12,
            wraplength=1040
        )
        self.info_text.pack(fill="x")
        
    def clear_canvas(self):
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
            
    def update_nav_buttons(self, active):
        buttons = {
            "admissible": self.btn_admissible,
            "consistent": self.btn_consistent,
            "counterexample": self.btn_counterexample
        }
        
        for name, btn in buttons.items():
            if name == active:
                btn.configure(bg="#22d3ee", fg="#0f172a")
            else:
                btn.configure(bg="#1e293b", fg="#f8fafc")
                
    def show_admissible_demo(self):
        self.current_demo = "admissible"
        self.update_nav_buttons("admissible")
        self.clear_canvas()
        
        fig, ax = plt.subplots(figsize=(10.5, 5.5), facecolor="#0f1525")
        ax.set_facecolor("#0f1525")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.5)
        ax.set_aspect("equal")
        ax.axis("off")
        
        # 标题
        ax.text(5, 5.2, "什么是可采纳的启发式函数？", ha="center", fontsize=16, 
                color="#f8fafc", fontweight="bold")
        ax.text(5, 4.8, "What is an Admissible Heuristic?", ha="center", fontsize=14, 
                color="#94a3b8")
        
        # 左侧：可采纳的例子
        start1 = (2, 2.8)
        goal1 = (4, 2.8)
        
        # 绘制道路（实线）
        ax.plot([start1[0], goal1[0]], [start1[1], goal1[1]], 
                color="#22c55e", lw=8, solid_capstyle="round", zorder=1)
        
        # 绘制起点和终点
        ax.scatter(*start1, s=800, c="#f59e0b", zorder=5, edgecolors="#0f172a", linewidths=3)
        ax.scatter(*goal1, s=800, c="#22c55e", zorder=5, edgecolors="#0f172a", linewidths=3)
        
        # 标签
        ax.text(start1[0], start1[1] - 0.6, "起点\nStart", ha="center", fontsize=11, 
                color="#f59e0b", fontweight="bold")
        ax.text(goal1[0], goal1[1] - 0.6, "终点\nGoal", ha="center", fontsize=11, 
                color="#22c55e", fontweight="bold")
        
        # 真实距离
        ax.annotate("", xy=(goal1[0] - 0.3, goal1[1] + 0.3), 
                   xytext=(start1[0] + 0.3, start1[1] + 0.3),
                   arrowprops=dict(arrowstyle="<->", color="#22c55e", lw=2))
        ax.text(3, 3.4, "真实距离 h* = 100km", ha="center", fontsize=10, 
                color="#22c55e", fontweight="bold")
        
        # 估计距离（虚线，更短）
        ax.annotate("", xy=(goal1[0] - 0.3, goal1[1] - 0.3), 
                   xytext=(start1[0] + 0.3, start1[1] - 0.3),
                   arrowprops=dict(arrowstyle="<->", color="#22d3ee", lw=2, ls="--"))
        ax.text(3, 2.1, "估计距离 h = 80km", ha="center", fontsize=10, 
                color="#22d3ee", fontweight="bold")
        
        # 结果框
        ax.add_patch(FancyBboxPatch((0.8, 0.5), 3.4, 0.8, boxstyle="round,pad=0.1", 
                                     facecolor="#1e293b", edgecolor="#22c55e", linewidth=2))
        ax.text(2.5, 1.1, "✓ 可采纳 (Admissible)", ha="center", fontsize=11, 
                color="#22c55e", fontweight="bold")
        ax.text(2.5, 0.75, "h = 80 ≤ h* = 100", ha="center", fontsize=10, color="#f8fafc")
        
        # 右侧：不可采纳的例子
        start2 = (6, 2.8)
        goal2 = (8, 2.8)
        
        # 绘制道路（实线）
        ax.plot([start2[0], goal2[0]], [start2[1], goal2[1]], 
                color="#22c55e", lw=8, solid_capstyle="round", zorder=1)
        
        # 绘制起点和终点
        ax.scatter(*start2, s=800, c="#f59e0b", zorder=5, edgecolors="#0f172a", linewidths=3)
        ax.scatter(*goal2, s=800, c="#22c55e", zorder=5, edgecolors="#0f172a", linewidths=3)
        
        # 标签
        ax.text(start2[0], start2[1] - 0.6, "起点\nStart", ha="center", fontsize=11, 
                color="#f59e0b", fontweight="bold")
        ax.text(goal2[0], goal2[1] - 0.6, "终点\nGoal", ha="center", fontsize=11, 
                color="#22c55e", fontweight="bold")
        
        # 真实距离
        ax.annotate("", xy=(goal2[0] - 0.3, goal2[1] + 0.3), 
                   xytext=(start2[0] + 0.3, start2[1] + 0.3),
                   arrowprops=dict(arrowstyle="<->", color="#22c55e", lw=2))
        ax.text(7, 3.4, "真实距离 h* = 100km", ha="center", fontsize=10, 
                color="#22c55e", fontweight="bold")
        
        # 估计距离（虚线，更长）
        ax.annotate("", xy=(goal2[0] - 0.3, goal2[1] - 0.3), 
                   xytext=(start2[0] + 0.3, start2[1] - 0.3),
                   arrowprops=dict(arrowstyle="<->", color="#ef4444", lw=2, ls="--"))
        ax.text(7, 2.1, "估计距离 h = 120km", ha="center", fontsize=10, 
                color="#ef4444", fontweight="bold")
        
        # 结果框
        ax.add_patch(FancyBboxPatch((5.8, 0.5), 3.4, 0.8, boxstyle="round,pad=0.1", 
                                     facecolor="#1e293b", edgecolor="#ef4444", linewidth=2))
        ax.text(7.5, 1.1, "✗ 不可采纳 (Not Admissible)", ha="center", fontsize=11, 
                color="#ef4444", fontweight="bold")
        ax.text(7.5, 0.75, "h = 120 > h* = 100", ha="center", fontsize=10, color="#f8fafc")
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        self.info_title.config(text="可采纳性 (Admissibility)")
        self.info_text.config(text=
            "【通俗解释】启发式函数 h(n) 是对从当前位置到终点距离的估计。如果这个估计值永远不会超过真实距离，就是可采纳的。\n"
            "【类比】就像导航软件预估到达时间：如果它说30分钟到，实际用了40分钟（低估），这是可采纳的；"
            "如果它说50分钟到，实际只用了40分钟（高估），这就不可采纳了。\n\n"
            "【数学定义】对于所有状态 n：h(n) <= h*(n)，其中 h*(n) 是真实最优代价。\n"
            "【重要性】可采纳的启发式保证 A* 算法一定能找到最优解（最短路径）。"
        )
        
    def show_consistency_demo(self):
        self.current_demo = "consistent"
        self.update_nav_buttons("consistent")
        self.clear_canvas()
        
        fig, ax = plt.subplots(figsize=(10.5, 5.5), facecolor="#0f1525")
        ax.set_facecolor("#0f1525")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 5.5)
        ax.set_aspect("equal")
        ax.axis("off")
        
        # 标题
        ax.text(5, 5.2, "什么是一致的启发式函数？", ha="center", fontsize=16, 
                color="#f8fafc", fontweight="bold")
        ax.text(5, 4.8, "What is a Consistent Heuristic?", ha="center", fontsize=14, 
                color="#94a3b8")
        
        # 绘制三个城市
        city_a = (2, 2.5)
        city_b = (5, 2.5)
        city_goal = (8, 2.5)
        
        # 道路（实线）
        ax.plot([city_a[0], city_b[0]], [city_a[1], city_b[1]], 
                color="#64748b", lw=6, solid_capstyle="round", zorder=1)
        ax.plot([city_b[0], city_goal[0]], [city_b[1], city_goal[1]], 
                color="#64748b", lw=6, solid_capstyle="round", zorder=1)
        
        # 城市
        ax.scatter(*city_a, s=700, c="#f59e0b", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax.scatter(*city_b, s=700, c="#a855f7", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax.scatter(*city_goal, s=700, c="#22c55e", zorder=5, edgecolors="#0f172a", linewidths=2)
        
        # 城市标签
        ax.text(city_a[0], city_a[1] - 0.6, "城市A\nCity A", ha="center", fontsize=10, 
                color="#f59e0b", fontweight="bold")
        ax.text(city_b[0], city_b[1] - 0.6, "城市B\nCity B", ha="center", fontsize=10, 
                color="#a855f7", fontweight="bold")
        ax.text(city_goal[0], city_goal[1] - 0.6, "终点\nGoal", ha="center", fontsize=10, 
                color="#22c55e", fontweight="bold")
        
        # 边代价标注
        ax.text(3.5, 3.1, "实际路程\nc(A,B) = 30km", ha="center", fontsize=9, color="#94a3b8")
        ax.text(6.5, 3.1, "实际路程\nc(B,Goal) = 40km", ha="center", fontsize=9, color="#94a3b8")
        
        # 启发式值（估计到终点的距离）
        ax.annotate("", xy=(city_a[0] + 0.8, city_a[1] + 1.2), 
                   xytext=(city_a[0], city_a[1] + 0.3),
                   arrowprops=dict(arrowstyle="->", color="#22d3ee", lw=2, ls="--"))
        ax.text(city_a[0] + 1.2, city_a[1] + 1.4, "h(A) = 60km\n(估计到终点)", 
                ha="center", fontsize=9, color="#22d3ee", fontweight="bold")
        
        ax.annotate("", xy=(city_b[0] + 0.8, city_b[1] + 1.2), 
                   xytext=(city_b[0], city_b[1] + 0.3),
                   arrowprops=dict(arrowstyle="->", color="#a855f7", lw=2, ls="--"))
        ax.text(city_b[0] + 1.2, city_b[1] + 1.4, "h(B) = 40km\n(估计到终点)", 
                ha="center", fontsize=9, color="#a855f7", fontweight="bold")
        
        # 一致性检查
        ax.add_patch(FancyBboxPatch((1, 0.3), 8, 1.3, boxstyle="round,pad=0.1",
                                     facecolor="#1e293b", edgecolor="#22c55e", linewidth=2))
        ax.text(5, 1.25, "一致性检查 (Consistency Check)", ha="center", fontsize=12, 
                color="#22c55e", fontweight="bold")
        ax.text(5, 0.7, "h(A) ≤ c(A,B) + h(B)  →  60 ≤ 30 + 40 = 70  ✓ 满足!", 
                ha="center", fontsize=11, color="#f8fafc")
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        self.info_title.config(text="一致性 (Consistency)")
        self.info_text.config(text=
            "【通俗解释】一致性要求：从A城市直接估计到终点的距离，不应该超过先从A到B，再从B到终点的总距离。\n"
            "【类比】就像三角不等式：直线距离永远是最短的，绕路不可能更短。\n\n"
            "【数学定义】对于任意相邻节点 n 和 n'：h(n) <= c(n, n') + h(n')\n"
            "【重要性】一致的启发式保证 A* 算法不会重复扩展同一个节点，搜索更高效。"
        )
        
    def show_counterexample_demo(self):
        self.current_demo = "counterexample"
        self.update_nav_buttons("counterexample")
        self.clear_canvas()
        
        fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.5), facecolor="#0f1525")
        
        for ax in axes:
            ax.set_facecolor("#0f1525")
            ax.set_xlim(0, 10)
            ax.set_ylim(0, 5.5)
            ax.set_aspect("equal")
            ax.axis("off")
        
        ax1, ax2 = axes
        
        # 左图：图结构和数值
        ax1.text(5, 5.2, "可采纳但不一致的例子", ha="center", fontsize=14, 
                color="#f59e0b", fontweight="bold")
        
        S = (2, 2.5)
        A = (5, 4)
        G = (8, 2.5)
        
        # 绘制边
        ax1.plot([S[0], A[0]], [S[1], A[1]], color="#64748b", lw=3)
        ax1.plot([A[0], G[0]], [A[1], G[1]], color="#64748b", lw=3)
        ax1.plot([S[0], G[0]], [S[1], G[1]], color="#64748b", lw=3)
        
        # 节点
        ax1.scatter(*S, s=600, c="#f59e0b", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax1.scatter(*A, s=600, c="#a855f7", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax1.scatter(*G, s=600, c="#22c55e", zorder=5, edgecolors="#0f172a", linewidths=2)
        
        # 节点标签
        ax1.text(S[0], S[1] - 0.5, "S", ha="center", fontsize=12, color="#f59e0b", fontweight="bold")
        ax1.text(A[0], A[1] + 0.5, "A", ha="center", fontsize=12, color="#a855f7", fontweight="bold")
        ax1.text(G[0], G[1] - 0.5, "G", ha="center", fontsize=12, color="#22c55e", fontweight="bold")
        
        # 边权重
        ax1.text(3.2, 3.6, "2", fontsize=11, color="#94a3b8", fontweight="bold")
        ax1.text(6.8, 3.6, "2", fontsize=11, color="#94a3b8", fontweight="bold")
        ax1.text(5, 2.1, "3", fontsize=11, color="#94a3b8", fontweight="bold")
        
        # h值和h*值
        ax1.text(S[0] - 0.9, S[1], "h=3\nh*=3", ha="center", fontsize=10, 
                color="#22d3ee", fontweight="bold")
        ax1.text(A[0] + 0.9, A[1], "h=0\nh*=2", ha="center", fontsize=10, 
                color="#22d3ee", fontweight="bold")
        ax1.text(G[0] + 0.9, G[1], "h=0\nh*=0", ha="center", fontsize=10, 
                color="#22d3ee", fontweight="bold")
        
        # 检查框
        ax1.add_patch(FancyBboxPatch((1, 0.3), 8, 1.6, boxstyle="round,pad=0.1",
                                      facecolor="#1e293b", edgecolor="#ef4444", linewidth=2))
        ax1.text(5, 1.55, "一致性检查失败!", ha="center", fontsize=11, 
                color="#ef4444", fontweight="bold")
        ax1.text(5, 1.15, "h(S)=3 > c(S,A)+h(A)=2+0=2", ha="center", fontsize=10, color="#f8fafc")
        ax1.text(5, 0.75, "但可采纳性满足: h(S)=3≤h*(S)=3 ✓", ha="center", fontsize=10, color="#22c55e")
        
        # 右图：对A*的影响
        ax2.text(5, 5.2, "对A*搜索的影响", ha="center", fontsize=14, 
                color="#22d3ee", fontweight="bold")
        
        # 绘制边（带方向）
        ax2.annotate("", xy=(A[0] - 0.3, A[1] - 0.2), xytext=(S[0] + 0.3, S[1] + 0.2),
                    arrowprops=dict(arrowstyle="->", color="#22d3ee", lw=3))
        ax2.annotate("", xy=(G[0] - 0.3, G[1] + 0.2), xytext=(A[0] + 0.3, A[1] - 0.2),
                    arrowprops=dict(arrowstyle="->", color="#64748b", lw=2, ls="--"))
        
        # 节点
        ax2.scatter(*S, s=600, c="#f59e0b", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax2.scatter(*A, s=600, c="#a855f7", zorder=5, edgecolors="#0f172a", linewidths=2)
        ax2.scatter(*G, s=600, c="#22c55e", zorder=5, edgecolors="#0f172a", linewidths=2)
        
        ax2.text(S[0], S[1] - 0.5, "S", ha="center", fontsize=12, color="#f59e0b", fontweight="bold")
        ax2.text(A[0], A[1] + 0.5, "A", ha="center", fontsize=12, color="#a855f7", fontweight="bold")
        ax2.text(G[0], G[1] - 0.5, "G", ha="center", fontsize=12, color="#22c55e", fontweight="bold")
        
        # f值计算
        ax2.text(3.2, 3.8, "f(S→A)=2+0=2", fontsize=10, color="#22d3ee", fontweight="bold")
        ax2.text(6.8, 3.8, "f(S→G)=3+0=3", fontsize=10, color="#94a3b8")
        
        # 结果框
        ax2.add_patch(FancyBboxPatch((1, 0.3), 8, 1.6, boxstyle="round,pad=0.1",
                                      facecolor="#1e293b", edgecolor="#f59e0b", linewidth=2))
        ax2.text(5, 1.55, "A*会先探索S→A路径", ha="center", fontsize=11, 
                color="#f59e0b", fontweight="bold")
        ax2.text(5, 1.15, "因为 f(S→A)=2 < f(S→G)=3", ha="center", fontsize=10, color="#f8fafc")
        ax2.text(5, 0.75, "但最优路径其实是S→G直接到达!", ha="center", fontsize=10, color="#ef4444")
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        self.info_title.config(text="反例：可采纳但不一致 (Admissible but NOT Consistent)")
        self.info_text.config(text=
            "【问题】存在这样的启发式函数：它满足可采纳性（从不高估），但不满足一致性。\n\n"
            "【本例分析】\n"
            "• 可采纳性检查：h(S)=3≤h*(S)=3 ✓, h(A)=0≤h*(A)=2 ✓, h(G)=0=h*(G) ✓\n"
            "• 一致性检查：h(S)=3 > c(S,A)+h(A)=2+0=2 ✗\n\n"
            "【后果】A*算法仍然能找到最优解，但可能会按错误顺序扩展节点（先探索S→A再发现S→G更好），导致效率降低。"
        )


def main():
    root = tk.Tk()
    app = HeuristicVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
