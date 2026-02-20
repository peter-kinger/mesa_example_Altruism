"""启动 Mesa 模型的 Web 可视化服务器。

通过 Mesa 3.0 的 Solara 可视化栈，快速搭建空间视图与统计曲线：

* `SpaceRenderer`：负责渲染网格与代理位置（使用 Matplotlib 后端）。
* `make_plot_component`：将数据收集器中的指标绘制成时间序列。
* `SolaraViz`：将空间视图、图表与可配置参数组合成交互式页面。

运行方式：

从项目根目录运行（推荐）：
```bash
cd mesa_example_Altruism
solara run src/mesa/run.py
```

或从当前目录运行：
```bash
cd src/mesa
solara run run.py
```

或在 Notebook 中直接执行本文件。
"""

from __future__ import annotations

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径，以支持从不同目录运行
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from mesa.visualization import SolaraViz, SpaceRenderer, make_plot_component
from mesa.visualization.components import AgentPortrayalStyle

from src.mesa.agent import Patch, PatchType
from src.mesa.model import AltruismModel


def agent_portrayal(agent: Patch) -> AgentPortrayalStyle:
    """定义 Agent 的可视化方式。

    Args:
        agent: Patch Agent 实例

    Returns:
        AgentPortrayalStyle 对象
    """
    color = agent.get_color()
    return AgentPortrayalStyle(color=color, size=50)


# 模型参数配置
model_params = {
    "width": {
        "type": "SliderInt",
        "value": 50,
        "label": "网格宽度:",
        "min": 10,
        "max": 100,
        "step": 1,
    },
    "height": {
        "type": "SliderInt",
        "value": 50,
        "label": "网格高度:",
        "min": 10,
        "max": 100,
        "step": 1,
    },
    "altruistic_prob": {
        "type": "SliderFloat",
        "value": 0.3,
        "label": "初始利他主义比例:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
    "selfish_prob": {
        "type": "SliderFloat",
        "value": 0.3,
        "label": "初始自私比例:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
    "cost": {
        "type": "SliderFloat",
        "value": 0.2,
        "label": "利他主义成本:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
    "benefit": {
        "type": "SliderFloat",
        "value": 0.5,
        "label": "利他主义收益:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
    "harshness": {
        "type": "SliderFloat",
        "value": 0.0,
        "label": "环境恶劣程度:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
    "disease": {
        "type": "SliderFloat",
        "value": 0.0,
        "label": "疾病因素:",
        "min": 0.0,
        "max": 1.0,
        "step": 0.1,
    },
}

# 创建初始模型实例
altruism_model = AltruismModel(
    width=50,
    height=50,
    altruistic_prob=0.3,
    selfish_prob=0.3,
    cost=0.2,
    benefit=0.5,
    harshness=0.0,
    disease=0.0,
)

# 创建空间渲染器
renderer = SpaceRenderer(model=altruism_model, backend="matplotlib").render(
    agent_portrayal=agent_portrayal
)

# 创建图表组件（显示三种类型的数量变化）
AltruisticPlot = make_plot_component("Altruistic", page=1)
SelfishPlot = make_plot_component("Selfish", page=1)
EmptyPlot = make_plot_component("Empty", page=1)

# 创建 Solara 可视化页面
page = SolaraViz(
    altruism_model,
    renderer,
    components=[AltruisticPlot, SelfishPlot, EmptyPlot],
    model_params=model_params,
    name="Altruism 模型",
)

# 在 Notebook 中直接显示页面（在 Solara 服务器下会自动处理）
page
