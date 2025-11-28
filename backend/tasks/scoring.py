from datetime import date
from typing import List, Dict, Tuple, Set


class CircularDependencyError(Exception):
    """Raised when circular dependencies are detected."""
    pass


def detect_cycles(tasks: List[Dict]) -> None:
    """Detect circular dependencies using DFS."""
    n = len(tasks)
    graph = {i: set(tasks[i].get("dependencies", [])) for i in range(n)}

    visited: Set[int] = set()
    stack: Set[int] = set()

    def dfs(v: int):
        if v in stack:
            raise CircularDependencyError("Circular dependency detected.")
        if v in visited:
            return
        visited.add(v)
        stack.add(v)
        for nei in graph[v]:
            if 0 <= nei < n:
                dfs(nei)
        stack.remove(v)

    for i in range(n):
        if i not in visited:
            dfs(i)


def compute_urgency_score(due_date, today=None) -> float:
    if today is None:
        today = date.today()
    days_left = (due_date - today).days
    if days_left >= 0:
        return max(0.0, 10.0 - min(days_left, 10))
    else:
        return 12.0  # overdue bonus


def compute_effort_score(estimated_hours: float) -> float:
    return 1.0 / (estimated_hours + 1.0)


def build_blocks_count(tasks: List[Dict]) -> Dict[int, int]:
    n = len(tasks)
    blocks_count = {i: 0 for i in range(n)}
    for i, task in enumerate(tasks):
        for dep in task.get("dependencies", []):
            if 0 <= dep < n:
                blocks_count[dep] += 1
    return blocks_count


def calculate_score_for_task(
    task: Dict,
    idx: int,
    strategy: str,
    blocks_count: Dict[int, int],
    today=None,
) -> Tuple[float, str, str]:
    if today is None:
        today = date.today()

    due_date = task["due_date"]
    estimated_hours = task["estimated_hours"]
    importance = task["importance"]
    block_factor = blocks_count.get(idx, 0)

    urgency = compute_urgency_score(due_date, today)
    effort = compute_effort_score(estimated_hours)

    strategy = (strategy or "smart_balance").lower()

    if strategy == "fastest_wins":
        w_imp, w_urg, w_eff, w_dep = 0.2, 0.1, 0.6, 0.1
    elif strategy == "high_impact":
        w_imp, w_urg, w_eff, w_dep = 0.7, 0.2, 0.05, 0.05
    elif strategy == "deadline_driven":
        w_imp, w_urg, w_eff, w_dep = 0.2, 0.7, 0.05, 0.05
    else:  # smart_balance
        w_imp, w_urg, w_eff, w_dep = 0.4, 0.3, 0.2, 0.1
        strategy = "smart_balance"

    score = (
        importance * w_imp
        + urgency * w_urg
        + effort * w_eff
        + block_factor * w_dep
    )

    if score >= 8:
        band = "High"
    elif score >= 5:
        band = "Medium"
    else:
        band = "Low"

    parts = []
    parts.append(f"Importance {importance}/10.")
    if urgency >= 10:
        parts.append("Overdue or very close deadline.")
    elif urgency >= 6:
        parts.append("Due soon.")
    else:
        parts.append("Deadline is not very close.")

    if estimated_hours <= 2:
        parts.append("Low effort (quick win).")
    elif estimated_hours <= 5:
        parts.append("Moderate effort.")
    else:
        parts.append("High effort task.")

    if block_factor > 0:
        parts.append(f"Unblocks {block_factor} other task(s).")

    explanation = f"Strategy: {strategy}. " + " ".join(parts)

    return round(score, 3), band, explanation
