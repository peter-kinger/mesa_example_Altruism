"""Altruism 模型的可视化工具。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List, Optional

import numpy as np

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.animation import FuncAnimation
    from numpy.typing import NDArray

    from src.pure_python.model import AltruismModel

try:
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    from matplotlib.colors import ListedColormap
except ImportError:
    plt = None
    FuncAnimation = None
    ListedColormap = None


def plot_grid(
    grid: NDArray[np.int8], ax: Optional[Axes] = None, title: str = ""
) -> Axes:
    """绘制网格状态。

    Args:
        grid: 包含 patch 类型的网格数组
        ax: 用于绘图的 Matplotlib 坐标轴（如果为 None 则创建新的）
        title: 图表标题

    Returns:
        Matplotlib 坐标轴对象

    Raises:
        ImportError: 如果未安装 matplotlib
    """
    if plt is None:
        raise ImportError(
            "可视化需要 matplotlib。"
            "请使用以下命令安装: pip install matplotlib"
        )

    if ax is None:
        _, ax = plt.subplots(figsize=(10, 10))

    # 定义颜色映射：空位置=黑色，利他主义=粉色，自私=绿色
    colors = ["#000000", "#FF69B4", "#00FF00"]  # 黑色，粉色，绿色
    cmap = ListedColormap(colors)

    im = ax.imshow(grid, cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    ax.set_title(title if title else "Altruism 模型网格")
    ax.set_xlabel("宽度")
    ax.set_ylabel("高度")
    plt.colorbar(im, ax=ax, ticks=[0, 1, 2], label="Patch 类型")

    return ax


def animate_simulation(
    model: AltruismModel,
    steps: int,
    interval: int = 100,
    save_path: Optional[str] = None,
) -> FuncAnimation:
    """动画显示模拟过程。

    Args:
        model: AltruismModel 实例
        steps: 要模拟的步数
        interval: 动画间隔（毫秒）
        save_path: 保存动画的可选路径（例如 'animation.gif'）

    Returns:
        FuncAnimation 对象

    Raises:
        ImportError: 如果未安装 matplotlib
    """
    if plt is None or FuncAnimation is None:
        raise ImportError(
            "可视化需要 matplotlib。"
            "请使用以下命令安装: pip install matplotlib"
        )

    fig, ax = plt.subplots(figsize=(10, 10))

    def update(frame: int) -> None:
        """动画更新函数。"""
        ax.clear()
        stats = model.get_statistics()
        title = (
            f"步数 {model.step_count} | "
            f"利他: {stats['altruistic']} | "
            f"自私: {stats['selfish']} | "
            f"空: {stats['empty']}"
        )
        plot_grid(model.get_grid(), ax=ax, title=title)
        if frame < steps:
            model.step()

    anim = FuncAnimation(
        fig, update, frames=steps + 1, interval=interval, repeat=False
    )

    if save_path:
        anim.save(save_path, writer="pillow", fps=10)

    plt.show()
    return anim


def plot_statistics(
    statistics_history: List[Dict[str, int]], ax: Optional[Axes] = None
) -> Axes:
    """绘制随时间变化的统计信息。

    Args:
        statistics_history: 统计字典列表
        ax: 用于绘图的 Matplotlib 坐标轴（如果为 None 则创建新的）

    Returns:
        Matplotlib 坐标轴对象

    Raises:
        ImportError: 如果未安装 matplotlib
    """
    if plt is None:
        raise ImportError(
            "可视化需要 matplotlib。"
            "请使用以下命令安装: pip install matplotlib"
        )

    if ax is None:
        _, ax = plt.subplots(figsize=(10, 6))

    steps = range(len(statistics_history))
    altruistic = [s["altruistic"] for s in statistics_history]
    selfish = [s["selfish"] for s in statistics_history]
    empty = [s["empty"] for s in statistics_history]

    ax.plot(steps, altruistic, label="利他主义", color="#FF69B4", linewidth=2)
    ax.plot(steps, selfish, label="自私", color="#00FF00", linewidth=2)
    ax.plot(steps, empty, label="空位置", color="#000000", linewidth=2)

    ax.set_xlabel("步数")
    ax.set_ylabel("数量")
    ax.set_title("种群统计随时间变化")
    ax.legend()
    ax.grid(True, alpha=0.3)

    return ax
