"""Altruism 模拟的核心模型实现。"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import TYPE_CHECKING, Dict, Optional

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray


class PatchType(IntEnum):
    """网格中的 patch 类型枚举。"""

    EMPTY = 0  # 空位置（黑色）
    ALTRUISTIC = 1  # 利他主义 patch（粉色）
    SELFISH = 2  # 自私 patch（绿色）


@dataclass
class ModelParams:
    """模型参数配置。"""

    width: int = 50
    height: int = 50
    altruistic_prob: float = 0.3
    selfish_prob: float = 0.3
    cost: float = 0.2
    benefit: float = 0.5
    harshness: float = 0.0
    disease: float = 0.0

    def __post_init__(self) -> None:
        """初始化后验证参数。"""
        if self.width <= 0 or self.height <= 0:
            raise ValueError("宽度和高度必须是正整数")
        if not (0.0 <= self.altruistic_prob <= 1.0):
            raise ValueError("altruistic_prob 必须在 0.0 和 1.0 之间")
        if not (0.0 <= self.selfish_prob <= 1.0):
            raise ValueError("selfish_prob 必须在 0.0 和 1.0 之间")
        if self.altruistic_prob + self.selfish_prob > 1.0:
            raise ValueError(
                "altruistic_prob + selfish_prob 不能超过 1.0"
            )
        if not (0.0 <= self.cost <= 1.0):
            raise ValueError("cost 必须在 0.0 和 1.0 之间")
        if not (0.0 <= self.benefit <= 1.0):
            raise ValueError("benefit 必须在 0.0 和 1.0 之间")
        if not (0.0 <= self.harshness <= 1.0):
            raise ValueError("harshness 必须在 0.0 和 1.0 之间")
        if not (0.0 <= self.disease <= 1.0):
            raise ValueError("disease 必须在 0.0 和 1.0 之间")


class AltruismModel:
    """使用 numpy 实现的 Altruism 模型。"""

    def __init__(
        self, params: ModelParams, seed: Optional[int] = None
    ) -> None:
        """初始化 Altruism 模型。

        Args:
            params: 模型参数配置
            seed: 随机种子，用于可复现性（可选）
        """
        self.params = params
        if seed is not None:
            np.random.seed(seed)

        # 初始化网格为空
        self.grid: NDArray[np.int8] = np.zeros(
            (params.height, params.width), dtype=np.int8
        )
        self.step_count = 0
        self.initialize()

    def initialize(self) -> None:
        """使用随机 patch 类型初始化网格。"""
        total_cells = self.params.width * self.params.height
        num_altruistic = int(
            total_cells * self.params.altruistic_prob
        )
        num_selfish = int(total_cells * self.params.selfish_prob)
        num_empty = total_cells - num_altruistic - num_selfish

        # 创建包含 patch 类型的扁平数组
        patch_types = np.concatenate(
            [
                np.full(num_altruistic, PatchType.ALTRUISTIC),
                np.full(num_selfish, PatchType.SELFISH),
                np.full(num_empty, PatchType.EMPTY),
            ]
        )
        np.random.shuffle(patch_types)

        # 重塑为网格
        self.grid = patch_types.reshape(
            (self.params.height, self.params.width)
        ).astype(np.int8)

    def _calculate_fitness(self) -> NDArray[np.float64]:
        """计算每个 patch 的适应度。

        Returns:
            每个 patch 的适应度值数组
        """
        fitness = np.zeros_like(self.grid, dtype=np.float64)

        # 统计每个 patch 的利他主义邻居数量
        # 使用 numpy.roll 实现周期性边界条件
        alt_count = np.zeros_like(self.grid, dtype=np.float64)
        alt_count += (self.grid == PatchType.ALTRUISTIC).astype(
            np.float64
        )  # 中心
        alt_count += np.roll(
            (self.grid == PatchType.ALTRUISTIC).astype(np.float64),
            1,
            axis=0,
        )  # 上
        alt_count += np.roll(
            (self.grid == PatchType.ALTRUISTIC).astype(np.float64),
            -1,
            axis=0,
        )  # 下
        alt_count += np.roll(
            (self.grid == PatchType.ALTRUISTIC).astype(np.float64),
            1,
            axis=1,
        )  # 左
        alt_count += np.roll(
            (self.grid == PatchType.ALTRUISTIC).astype(np.float64),
            -1,
            axis=1,
        )  # 右

        # 除以 5 进行归一化（中心 + 4 个邻居）
        alt_count /= 5.0

        # 根据 patch 类型计算适应度
        altruistic_mask = self.grid == PatchType.ALTRUISTIC
        selfish_mask = self.grid == PatchType.SELFISH
        empty_mask = self.grid == PatchType.EMPTY

        fitness[altruistic_mask] = (
            1.0
            - self.params.cost
            + alt_count[altruistic_mask] * self.params.benefit
        )
        fitness[selfish_mask] = (
            1.0 + alt_count[selfish_mask] * self.params.benefit
        )
        fitness[empty_mask] = self.params.harshness

        return fitness

    def _collect_neighbor_fitness(
        self, fitness: NDArray[np.float64]
    ) -> tuple[
        NDArray[np.float64],
        NDArray[np.float64],
        NDArray[np.float64],
    ]:
        """收集每个 patch 的邻居适应度值。

        Args:
            fitness: 所有 patch 的适应度数组

        Returns:
            (alt_fitness, self_fitness, harsh_fitness) 数组的元组
        """
        # 初始化适应度总和
        alt_fitness = np.zeros_like(fitness)
        self_fitness = np.zeros_like(fitness)
        harsh_fitness = np.zeros_like(fitness)

        # 从中心和 4 个邻居收集适应度
        positions = [
            (0, 0),  # 中心
            (1, 0),  # 上
            (-1, 0),  # 下
            (0, 1),  # 左
            (0, -1),  # 右
        ]

        for dy, dx in positions:
            if dy == 0 and dx == 0:
                shifted_grid = self.grid
                shifted_fitness = fitness
            else:
                shifted_grid = np.roll(
                    np.roll(self.grid, dy, axis=0), dx, axis=1
                )
                shifted_fitness = np.roll(
                    np.roll(fitness, dy, axis=0), dx, axis=1
                )

            # 按类型累加适应度
            alt_mask = shifted_grid == PatchType.ALTRUISTIC
            self_mask = shifted_grid == PatchType.SELFISH
            harsh_mask = shifted_grid == PatchType.EMPTY

            alt_fitness[alt_mask] += shifted_fitness[alt_mask]
            self_fitness[self_mask] += shifted_fitness[self_mask]
            harsh_fitness[harsh_mask] += shifted_fitness[harsh_mask]

        return alt_fitness, self_fitness, harsh_fitness

    def _lottery_selection(
        self,
        alt_fitness: NDArray[np.float64],
        self_fitness: NDArray[np.float64],
        harsh_fitness: NDArray[np.float64],
    ) -> None:
        """执行彩票选择以更新网格状态。

        Args:
            alt_fitness: 每个 patch 的利他主义适应度总和
            self_fitness: 每个 patch 的自私适应度总和
            harsh_fitness: 每个 patch 的空位置适应度总和
        """
        # 计算适应度总和
        fitness_sum = (
            alt_fitness + self_fitness + harsh_fitness + self.params.disease
        )

        # 避免除以零
        fitness_sum = np.where(fitness_sum > 0, fitness_sum, 1.0)

        # 计算权重
        alt_weight = alt_fitness / fitness_sum
        self_weight = self_fitness / fitness_sum

        # 生成随机数
        rand = np.random.random(self.grid.shape)

        # 根据彩票结果更新网格
        new_grid = np.zeros_like(self.grid)
        new_grid[rand < alt_weight] = PatchType.ALTRUISTIC
        new_grid[
            (rand >= alt_weight) & (rand < alt_weight + self_weight)
        ] = PatchType.SELFISH
        # 空位置是默认值（0），无需显式设置

        self.grid = new_grid

    def step(self) -> None:
        """执行一步模拟。"""
        # 步骤 1: 计算适应度
        fitness = self._calculate_fitness()

        # 步骤 2: 收集邻居适应度
        alt_fitness, self_fitness, harsh_fitness = (
            self._collect_neighbor_fitness(fitness)
        )

        # 步骤 3: 彩票选择
        self._lottery_selection(alt_fitness, self_fitness, harsh_fitness)

        self.step_count += 1

    def get_statistics(self) -> Dict[str, int]:
        """获取当前网格状态的统计信息。

        Returns:
            包含每种 patch 类型数量的字典
        """
        unique, counts = np.unique(self.grid, return_counts=True)
        stats = {
            PatchType.EMPTY: 0,
            PatchType.ALTRUISTIC: 0,
            PatchType.SELFISH: 0,
        }

        for patch_type, count in zip(unique, counts):
            stats[patch_type] = int(count)

        return {
            "empty": stats[PatchType.EMPTY],
            "altruistic": stats[PatchType.ALTRUISTIC],
            "selfish": stats[PatchType.SELFISH],
        }

    def get_grid(self) -> NDArray[np.int8]:
        """获取当前网格状态的副本。

        Returns:
            网格数组的副本
        """
        return self.grid.copy()
