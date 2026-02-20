"""Altruism 模型的分析工具。"""

from __future__ import annotations

from typing import Dict, List, Optional

from src.pure_python.model import AltruismModel, ModelParams


def run_simulation(
    params: ModelParams, steps: int, seed: Optional[int] = None
) -> List[Dict[str, int]]:
    """运行模拟并收集统计信息。

    Args:
        params: 模型参数
        steps: 要运行的步数
        seed: 随机种子，用于可复现性

    Returns:
        统计字典列表，每个步数一个
    """
    model = AltruismModel(params, seed=seed)
    statistics_history = [model.get_statistics()]

    for _ in range(steps):
        model.step()
        statistics_history.append(model.get_statistics())

    return statistics_history


def calculate_convergence(
    statistics_history: List[Dict[str, int]],
    threshold: float = 0.01,
    window: int = 10,
) -> Optional[int]:
    """基于统计稳定性计算收敛步数。

    Args:
        statistics_history: 统计字典列表
        threshold: 收敛的相对变化阈值
        window: 检查稳定性的步数窗口

    Returns:
        发生收敛的步数，如果未收敛则返回 None
    """
    if len(statistics_history) < window + 1:
        return None

    total = sum(statistics_history[0].values())

    for i in range(window, len(statistics_history)):
        # 计算窗口内的平均值
        window_stats = statistics_history[i - window : i]
        avg_alt = sum(s["altruistic"] for s in window_stats) / window
        avg_self = sum(s["selfish"] for s in window_stats) / window
        avg_empty = sum(s["empty"] for s in window_stats) / window

        # 检查当前步数是否在阈值内
        current = statistics_history[i]
        if total > 0:
            alt_change = abs(current["altruistic"] - avg_alt) / total
            self_change = abs(current["selfish"] - avg_self) / total
            empty_change = abs(current["empty"] - avg_empty) / total

            if (
                alt_change < threshold
                and self_change < threshold
                and empty_change < threshold
            ):
                return i - window

    return None
