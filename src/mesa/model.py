"""Mesa 框架的 Altruism 模型实现。"""

from __future__ import annotations

import random
from typing import Dict, Optional

import numpy as np
from mesa import Model
from mesa.datacollection import DataCollector
from mesa.space import SingleGrid

from src.mesa.agent import Patch, PatchType


class AltruismModel(Model):
    """使用 Mesa 框架实现的 Altruism 模型。"""

    def __init__(
        self,
        width: int = 50,
        height: int = 50,
        altruistic_prob: float = 0.3,
        selfish_prob: float = 0.3,
        cost: float = 0.2,
        benefit: float = 0.5,
        harshness: float = 0.0,
        disease: float = 0.0,
        seed: Optional[int] = None,
    ) -> None:
        """初始化 Altruism 模型。

        Args:
            width: 网格宽度
            height: 网格高度
            altruistic_prob: 初始利他主义个体的比例
            selfish_prob: 初始自私个体的比例
            cost: 利他主义的成本
            benefit: 从利他主义中获得的收益
            harshness: 环境恶劣程度
            disease: 疾病因素
            seed: 随机种子
        """
        # Mesa 3.0 要求必须调用 super().__init__()
        super().__init__(seed=seed)
        
        # 验证参数
        if width <= 0 or height <= 0:
            raise ValueError("宽度和高度必须是正整数")
        if not (0.0 <= altruistic_prob <= 1.0):
            raise ValueError("altruistic_prob 必须在 0.0 和 1.0 之间")
        if not (0.0 <= selfish_prob <= 1.0):
            raise ValueError("selfish_prob 必须在 0.0 和 1.0 之间")
        if altruistic_prob + selfish_prob > 1.0:
            raise ValueError(
                "altruistic_prob + selfish_prob 不能超过 1.0"
            )
        if not (0.0 <= cost <= 1.0):
            raise ValueError("cost 必须在 0.0 和 1.0 之间")
        if not (0.0 <= benefit <= 1.0):
            raise ValueError("benefit 必须在 0.0 和 1.0 之间")
        if not (0.0 <= harshness <= 1.0):
            raise ValueError("harshness 必须在 0.0 和 1.0 之间")
        if not (0.0 <= disease <= 1.0):
            raise ValueError("disease 必须在 0.0 和 1.0 之间")

        # 注意：random 和 rng 已经由 super().__init__(seed=seed) 设置好了
        # 如果需要使用 numpy 的随机数生成器，可以使用 self.rng

        # 保存参数
        self.width = width
        self.height = height
        self.altruistic_prob = altruistic_prob
        self.selfish_prob = selfish_prob
        self.cost = cost
        self.benefit = benefit
        self.harshness = harshness
        self.disease = disease

        # 创建网格
        self.grid = SingleGrid(width, height, torus=True)

        # 创建 Patch Agents
        self._create_patches()

        # 数据收集器
        self.datacollector = DataCollector(
            model_reporters={
                "Altruistic": lambda m: self._count_patches(
                    PatchType.ALTRUISTIC
                ),
                "Selfish": lambda m: self._count_patches(PatchType.SELFISH),
                "Empty": lambda m: self._count_patches(PatchType.EMPTY),
            }
        )

        self.running = True
        self.datacollector.collect(self)

    def _create_patches(self) -> None:
        """创建并初始化所有 Patch Agents。"""
        total_cells = self.width * self.height
        num_altruistic = int(total_cells * self.altruistic_prob)
        num_selfish = int(total_cells * self.selfish_prob)
        num_empty = total_cells - num_altruistic - num_selfish

        # 创建 patch 类型列表
        patch_types = (
            [PatchType.ALTRUISTIC] * num_altruistic
            + [PatchType.SELFISH] * num_selfish
            + [PatchType.EMPTY] * num_empty
        )
        self.random.shuffle(patch_types)

        # 创建并放置 Agents
        # 注意：Mesa 3.0 会自动将添加到 grid 的 agent 添加到 model.agents
        # unique_id 会自动分配，不需要手动传递
        unique_id = 0
        for y in range(self.height):
            for x in range(self.width):
                patch_type = patch_types[unique_id]
                patch = Patch(self, patch_type)
                self.grid.place_agent(patch, (x, y))
                unique_id += 1

    def _count_patches(self, patch_type: PatchType) -> int:
        """统计指定类型的 patch 数量。

        Args:
            patch_type: 要统计的 patch 类型

        Returns:
            该类型的 patch 数量
        """
        count = 0
        for agent in self.agents:
            if isinstance(agent, Patch) and agent.patch_type == patch_type:
                count += 1
        return count

    def _calculate_fitness(self) -> None:
        """计算每个 patch 的适应度。"""
        for agent in self.agents:
            if not isinstance(agent, Patch):
                continue

            # 统计邻域中利他主义 patch 的数量
            neighbors = self.grid.get_neighbors(
                agent.pos, moore=False, include_center=True
            )
            alt_count = sum(
                1
                for n in neighbors
                if isinstance(n, Patch) and n.patch_type == PatchType.ALTRUISTIC
            )

            # 计算适应度
            if agent.patch_type == PatchType.ALTRUISTIC:
                agent.fitness = (
                    1.0 - self.cost + (alt_count / 5.0) * self.benefit
                )
            elif agent.patch_type == PatchType.SELFISH:
                agent.fitness = 1.0 + (alt_count / 5.0) * self.benefit
            else:  # EMPTY
                agent.fitness = self.harshness

    def _collect_neighbor_fitness(
        self, agent: Patch
    ) -> tuple[float, float, float]:
        """收集 agent 及其邻居的适应度。

        Args:
            agent: 要处理的 Patch Agent

        Returns:
            (alt_fitness, self_fitness, harsh_fitness) 元组
        """
        neighbors = self.grid.get_neighbors(
            agent.pos, moore=False, include_center=True
        )

        alt_fitness = 0.0
        self_fitness = 0.0
        harsh_fitness = 0.0

        for neighbor in neighbors:
            if not isinstance(neighbor, Patch):
                continue

            if neighbor.patch_type == PatchType.ALTRUISTIC:
                alt_fitness += neighbor.fitness
            elif neighbor.patch_type == PatchType.SELFISH:
                self_fitness += neighbor.fitness
            else:  # EMPTY
                harsh_fitness += neighbor.fitness

        return alt_fitness, self_fitness, harsh_fitness

    def _lottery_selection(self) -> None:
        """执行彩票选择更新所有 patch 的类型。"""
        new_types: Dict[Patch, PatchType] = {}

        for agent in self.agents:
            if not isinstance(agent, Patch):
                continue

            # 收集邻域适应度
            alt_fitness, self_fitness, harsh_fitness = (
                self._collect_neighbor_fitness(agent)
            )

            # 计算权重
            fitness_sum = (
                alt_fitness + self_fitness + harsh_fitness + self.disease
            )
            if fitness_sum <= 0:
                fitness_sum = 1.0

            alt_weight = alt_fitness / fitness_sum
            self_weight = self_fitness / fitness_sum

            # 随机选择
            rand = self.random.random()
            if rand < alt_weight:
                new_types[agent] = PatchType.ALTRUISTIC
            elif rand < alt_weight + self_weight:
                new_types[agent] = PatchType.SELFISH
            else:
                new_types[agent] = PatchType.EMPTY

        # 更新所有 patch 类型
        for agent, new_type in new_types.items():
            agent.patch_type = new_type
            agent.benefit_out = 1 if new_type == PatchType.ALTRUISTIC else 0

    def step(self) -> None:
        """执行一步模拟。"""
        # 步骤 1: 计算适应度
        self._calculate_fitness()

        # 步骤 2: 彩票选择
        self._lottery_selection()

        # 收集数据
        self.datacollector.collect(self)

        # 检查是否应该停止（所有利他主义和自私 patch 都消失）
        if (
            self._count_patches(PatchType.ALTRUISTIC) == 0
            and self._count_patches(PatchType.SELFISH) == 0
        ):
            self.running = False
