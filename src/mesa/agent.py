"""Mesa Agent 定义：Patch Agent。"""

from __future__ import annotations

from enum import IntEnum
from typing import TYPE_CHECKING

from mesa import Agent

if TYPE_CHECKING:
    from src.mesa.model import AltruismModel


class PatchType(IntEnum):
    """网格中的 patch 类型枚举。"""

    EMPTY = 0  # 空位置（黑色）
    ALTRUISTIC = 1  # 利他主义 patch（粉色）
    SELFISH = 2  # 自私 patch（绿色）


class Patch(Agent):
    """表示网格中的一个 patch（位置）的 Agent。"""

    def __init__(
        self,
        model: "AltruismModel",
        patch_type: PatchType = PatchType.EMPTY,
    ) -> None:
        """初始化 Patch Agent。

        Args:
            model: 模型实例
            patch_type: Patch 类型（默认为空位置）
        
        Note:
            unique_id 在 Mesa 3.0 中会自动分配，不需要手动传递。
        """
        super().__init__(model)
        self.patch_type = patch_type
        self.fitness = 0.0
        self.benefit_out = 1 if patch_type == PatchType.ALTRUISTIC else 0

    def step(self) -> None:
        """Agent 的步进方法（由模型统一调用）。"""
        # Patch 的更新逻辑在模型中统一处理
        pass

    def get_color(self) -> str:
        """获取 patch 对应的颜色（用于可视化）。

        Returns:
            颜色字符串
        """
        if self.patch_type == PatchType.ALTRUISTIC:
            return "#FF69B4"  # 粉色
        elif self.patch_type == PatchType.SELFISH:
            return "#00FF00"  # 绿色
        else:
            return "#000000"  # 黑色
