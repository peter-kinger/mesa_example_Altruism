
## 3. 技术栈

### 3.1 纯 Python 实现

**核心依赖**:
- `numpy>=1.24.0`: 网格数据结构、数组计算、随机数生成
- `matplotlib>=3.7.0`: 可视化（可选但推荐）

**标准库**:
- `dataclasses`: 模型参数配置
- `typing`: 类型提示
- `collections.abc`: 抽象基类

**设计原则**:
- **最小化依赖**: 只使用必要的库
- **性能优先**: 利用 numpy 的向量化操作
- **代码清晰**: 模块化设计，易于理解

### 3.2 Mesa 实现

**核心依赖**:
- `mesa>=2.1.0`: Agent-based 建模框架
- `mesa.visualization`: Web 可视化
- 纯 Python 实现的所有依赖

### 3.3 开发工具

- **测试**: pytest
- **代码质量**: black, isort, ruff, mypy
- **文档**: Google style docstrings

## 4. 用户接口

### 4.1 纯 Python 版本

#### 命令行接口

```python
from src.core.altruism_pure import AltruismModel

# 创建模型
model = AltruismModel(
    width=50,
    height=50,
    altruistic_prob=0.3,
    selfish_prob=0.3,
    cost=0.2,
    benefit=0.5,
    harshness=0.0,
    disease=0.0
)

# 运行模型
for step in range(100):
    model.step()
    if step % 10 == 0:
        model.visualize()  # 可选：可视化当前状态
```

#### 参数配置

使用 `dataclasses` 定义配置：

```python
@dataclass
class ModelParams:
    width: int = 50
    height: int = 50
    altruistic_prob: float = 0.3
    selfish_prob: float = 0.3
    cost: float = 0.2
    benefit: float = 0.5
    harshness: float = 0.0
    disease: float = 0.0
```

#### 数据输出

- 网格状态（numpy array）
- 种群统计（每步的 A/S/Empty 数量）
- Fitness 分布（可选）

### 4.2 Mesa 版本

#### Web 界面

- 实时可视化网格
- 参数滑块（altruistic-probability, cost, benefit, harshness, disease）
- 运行/暂停/重置控制
- 数据图表（种群比例随时间变化）

#### 程序接口

```python
from src.core.altruism_mesa import AltruismMesaModel

model = AltruismMesaModel(
    width=50,
    height=50,
    altruistic_prob=0.3,
    # ... 其他参数
)


```

## 5. 项目结构（规划）

```
src/
├── pure_python/ # 纯 Python 实现
│ ├── model.py # 模型核心逻辑
│ ├── visualization.py # 可视化工具
│ ├── analysis.py # 数据分析工具
│ └── examples/ # 示例代码
│ ├── basic_simulation.py
│ └── parameter_sweep.py
└── mesa/ # Mesa 框架实现
├── run.py # 运行脚本（启动 Web 服务器）
├── parameter_sweep.py # 参数扫描
├── model.py # Mesa 模型实现
└── agent.py # Agent 定义
```

## 6. 未来扩展

- 批量实验和参数扫描
- 统计分析工具
- 性能优化（并行计算）
- 更多可视化选项
- 与 NetLogo 结果的对比验证