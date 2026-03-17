### 英文原题

**4.** Refer to the Figure 1 below. Apply the A* search algorithm to find a path from Fagaras to Craiova, using the following evaluation function $f(n)$:

$$f(n) = g(n) + h(n)$$

where $h(n) = |h_{SLD}(\text{Craiova}) − h_{SLD}(n)|$ and $h_{SLD}(n)$ is the straight-line distance from any city $n$ to Bucharest. Trace the A* search algorithm by showing the series of search trees as each node is expanded, based on the TREE-SEARCH algorithm. Prove that $h(n)$ is an admissible heuristic.

**Algorithm:**
```pascal
function TREE-SEARCH(problem, fringe) returns a solution, or failure
    fringe ← INSERT(MAKE-NODE(INITIAL-STATE[problem]), fringe)
    loop do
        if fringe is empty then return failure
        node ← REMOVE-FRONT(fringe)
        if GOAL-TEST[problem] applied to STATE(node) succeeds return node
        fringe ← INSERTALL(EXPAND(node, problem), fringe)
```

**(a)** Given that a heuristic $h$ is such that $h(G) = 0$, where $G$ is any goal state, prove that if $h$ is consistent, then it must be admissible.
**(b)** Give an example of an admissible heuristic function that is not consistent.
**(c)** Is it possible for a heuristic to be consistent and yet not admissible? If not, prove it. If it is, define one such heuristic.

---

### 中文对照版

**4.** 参考下方的图1。应用 A*搜索算法 寻找一条从 Fagaras 到 Craiova 的路径，使用以下评估函数 $f(n)$：

$$f(n) = g(n) + h(n)$$

其中 $h(n) = |h_{SLD}(\text{Craiova}) − h_{SLD}(n)|$，且 $h_{SLD}(n)$ 是从任意城市 $n$ 到布加勒斯特（Bucharest）的直线距离。基于 TREE-SEARCH 算法，通过展示每个节点被扩展时的一系列搜索树，来追踪并写出 A* 搜索算法的执行过程。证明 $h(n)$ 是一个可采纳的（admissible）启发式函数。

**算法伪代码：**
```pascal
function TREE-SEARCH(problem, fringe) 返回 一个解，或者 失败(failure)
    fringe ← INSERT(MAKE-NODE(INITIAL-STATE[problem]), fringe)
    loop do
        if fringe 为空 then return 失败(failure)
        node ← REMOVE-FRONT(fringe)
        if 对 STATE(node) 应用 GOAL-TEST[problem] 成功 return node
        fringe ← INSERTALL(EXPAND(node, problem), fringe)
```

**(a)** 假设启发式函数 $h$ 满足 $h(G) = 0$，其中 $G$ 是任意目标状态。请证明：如果 $h$ 是一致的（consistent），那么它必定是可采纳的（admissible）。
**(b)** 请给出一个是“可采纳的”但“不是一致的”启发式函数的例子。
**(c)** 一个启发式函数有可能做到既是“一致的”却又“不可采纳”吗？如果不可能，请证明；如果可能，请定义一个这样的启发式函数。