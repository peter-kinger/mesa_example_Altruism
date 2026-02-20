---
name: Altruism 模型纯 Python 实现计划
overview: 实现 Altruism 模型的纯 Python 版本（v0.1），包括核心模型逻辑、可视化工具、测试和示例代码。采用 numpy 进行高效计算，matplotlib 进行可视化，确保代码简洁、健壮且易于维护。
todos:
  - id: setup-dependencies
    content: 更新 pyproject.toml，添加 numpy 和 matplotlib 依赖
    status: completed
  - id: create-directory-structure
    content: 创建 src/pure_python/ 目录结构及所有必要文件
    status: completed
  - id: implement-enum-types
    content: 实现 PatchType 枚举类（Empty, Altruistic, Selfish）
    status: completed
  - id: implement-params-class
    content: 实现 ModelParams 数据类，包含参数验证
    status: completed
  - id: implement-model-init
    content: 实现 AltruismModel.__init__ 和 initialize 方法
    status: completed
  - id: implement-fitness-calculation
    content: 实现 fitness 计算的向量化方法（_calculate_fitness）
    status: completed
  - id: implement-neighbor-collection
    content: 实现邻域适应度收集方法（_collect_neighbor_fitness）
    status: completed
  - id: implement-lottery-selection
    content: 实现 lottery 选择机制（_lottery_selection）
    status: completed
  - id: implement-step-method
    content: 整合 step 方法，调用上述三个子步骤
    status: completed
  - id: implement-statistics
    content: 实现 get_statistics 和 get_grid 方法
    status: completed
  - id: implement-visualization
    content: 实现可视化模块（plot_grid, animate_simulation, plot_statistics）
    status: completed
  - id: implement-analysis
    content: 实现数据分析工具（run_simulation, calculate_convergence）
    status: completed
  - id: create-basic-example
    content: 创建基础示例代码（basic_simulation.py）
    status: completed
  - id: create-parameter-sweep
    content: 创建参数扫描示例（parameter_sweep.py）
    status: completed
  - id: write-unit-tests
    content: 编写单元测试覆盖核心功能
    status: completed
  - id: write-integration-tests
    content: 编写集成测试验证完整流程
    status: completed
  - id: add-documentation
    content: 添加完整的 docstrings 和类型提示
    status: completed
  - id: verify-performance
    content: 验证性能，确保向量化操作正常工作
    status: completed
isProject: false
---

# Altruism 模型纯 Python 实现详细计划

## 阶段 1: 项目基础设置

### 1.1 更新依赖配置

- **文件**: `pyproject.toml`
- **任务**: 
  - 在 `[project.dependencies]` 中添加 `numpy>=1.24.0,<2.0.0`
  - 在 `[project.optional-dependencies]` 中添加 `visualization` 组，包含 `matplotlib>=3.7.0,<4.0.0`
  - 确保 Python 版本要求为 `>=3.10,<3.14`

### 1.2 创建项目目录结构

- **目录**: `src/pure_python/`
- **文件**:
  - `__init__.py` - 包初始化
  - `model.py` - 核心模型类
  - `visualization.py` - 可视化工具
  - `analysis.py` - 数据分析工具
  - `examples/__init__.py` - 示例目录
  - `examples/basic_simulation.py` - 基础示例
  - `examples/parameter_sweep.py` - 参数扫描示例

## 阶段 2: 核心模型实现

### 2.1 定义 Agent 类型枚举

- **文件**: `src/pure_python/model.py`
- **实现**:
  ```python
  from enum import IntEnum

  class PatchType(IntEnum):
      EMPTY = 0    # 空位置（黑色）
      ALTRUISTIC = 1  # 利他主义（粉色）
      SELFISH = 2   # 自私（绿色）
  ```
- **用途**: 类型安全，避免魔法数字

### 2.2 实现参数配置类

- **文件**: `src/pure_python/model.py`
- **实现**: 使用 `@dataclass` 定义 `ModelParams`
- **字段**:
  - `width: int` - 网格宽度
  - `height: int` - 网格高度
  - `altruistic_prob: float` - 初始利他主义比例
  - `selfish_prob: float` - 初始自私比例
  - `cost: float` - 利他主义成本
  - `benefit: float` - 利他主义收益
  - `harshness: float` - 环境恶劣程度
  - `disease: float` - 疾病因素
- **验证**: 在 `__post_init__` 中验证参数范围（0.0-1.0）

### 2.3 实现核心模型类 `AltruismModel`

- **文件**: `src/pure_python/model.py`
- **类结构**:
  ```python
  class AltruismModel:
      def __init__(self, params: ModelParams, seed: Optional[int] = None)
      def initialize(self) -> None
      def step(self) -> None
      def get_statistics(self) -> Dict[str, int]
      def get_grid(self) -> NDArray[np.int8]
  ```

#### 2.3.1 初始化方法

- 设置随机种子（如果提供）
- 创建网格数组（`numpy.ndarray`, dtype=`int8`）
- 调用 `initialize()` 初始化网格状态

#### 2.3.2 网格初始化 (`initialize`)

- 根据 `altruistic_prob` 和 `selfish_prob` 随机分配初始状态
- 使用 `numpy.random.choice` 进行向量化初始化
- 确保概率总和不超过 1.0

#### 2.3.3 单步演化 (`step`)

实现三个子步骤：

1. **计算 Fitness** (`_calculate_fitness`)
  - 创建 fitness 数组（与网格同尺寸）
  - 使用向量化操作计算每个 patch 的 fitness：
    - Altruistic: `1 - cost + (neighbor_alt_count / 5) * benefit`
    - Selfish: `1 + (neighbor_alt_count / 5) * benefit`
    - Empty: `harshness`
  - 使用 `numpy.roll` 或手动索引计算邻域（上下左右 4 个邻居）
2. **收集邻域适应度** (`_collect_neighbor_fitness`)
  - 对每个 patch，收集其自身及 4 个邻居的适应度
  - 按类型分类统计：
    - `alt_fitness`: 所有 Altruistic 类型的适应度之和
    - `self_fitness`: 所有 Selfish 类型的适应度之和
    - `harsh_fitness`: 所有 Empty 类型的适应度之和
3. **Lottery 选择** (`_lottery_selection`)
  - 计算权重：
    - `fitness_sum = alt_fitness + self_fitness + harsh_fitness + disease`
    - `alt_weight = alt_fitness / fitness_sum`
    - `self_weight = self_fitness / fitness_sum`
  - 使用 `numpy.random.random` 生成随机数
  - 根据权重区间更新网格状态

#### 2.3.4 统计方法 (`get_statistics`)

- 使用 `numpy.bincount` 或 `numpy.unique` 统计各类型数量
- 返回字典: `{"altruistic": int, "selfish": int, "empty": int}`

#### 2.3.5 网格访问 (`get_grid`)

- 返回当前网格状态的副本（避免外部修改）

### 2.4 边界处理

- 使用周期性边界条件（`numpy.roll`）或固定边界
- 在邻域计算时处理边界情况

## 阶段 3: 可视化工具

### 3.1 实现可视化模块

- **文件**: `src/pure_python/visualization.py`
- **函数**:
  ```python
  def plot_grid(grid: NDArray[np.int8], ax: Optional[Axes] = None) -> Axes
  def animate_simulation(model: AltruismModel, steps: int, interval: int = 100)
  def plot_statistics(statistics_history: List[Dict[str, int]])
  ```

#### 3.1.1 网格可视化 (`plot_grid`)

- 使用 `matplotlib.pyplot.imshow` 显示网格
- 颜色映射：
  - Altruistic (1) → 粉色 (`#FF69B4`)
  - Selfish (2) → 绿色 (`#00FF00`)
  - Empty (0) → 黑色 (`#000000`)
- 返回 `Axes` 对象以便进一步定制

#### 3.1.2 动画可视化 (`animate_simulation`)

- 使用 `matplotlib.animation.FuncAnimation`
- 每 `interval` 毫秒更新一次
- 显示当前步数和统计信息

#### 3.1.3 统计图表 (`plot_statistics`)

- 绘制各类型数量随时间变化的折线图
- 使用不同颜色区分三种类型

## 阶段 4: 数据分析工具

### 4.1 实现分析模块

- **文件**: `src/pure_python/analysis.py`
- **函数**:
  ```python
  def run_simulation(params: ModelParams, steps: int) -> List[Dict[str, int]]
  def calculate_convergence(statistics_history: List[Dict[str, int]]) -> int
  def analyze_parameter_sensitivity(...)
  ```

### 4.2 批量运行工具

- 支持多参数组合的批量运行
- 返回结果数据框或字典列表

## 阶段 5: 示例代码

### 5.1 基础示例

- **文件**: `src/pure_python/examples/basic_simulation.py`
- **内容**:
  - 创建模型实例
  - 运行指定步数
  - 显示最终状态
  - 绘制统计图表

### 5.2 参数扫描示例

- **文件**: `src/pure_python/examples/parameter_sweep.py`
- **内容**:
  - 定义参数范围
  - 批量运行多个配置
  - 收集结果
  - 可视化参数影响

## 阶段 6: 测试

### 6.1 单元测试

- **文件**: `tests/test_pure_python_model.py`
- **测试用例**:
  - 测试网格初始化（验证概率分布）
  - 测试 fitness 计算（验证公式正确性）
  - 测试 lottery 机制（验证权重计算）
  - 测试边界条件处理
  - 测试随机种子可复现性
  - 测试统计方法准确性

### 6.2 集成测试

- 测试完整演化流程
- 测试可视化函数（使用 `pytest-mpl` 进行图像比较）

### 6.3 性能测试

- 测试大规模网格（如 500x500）的性能
- 验证向量化操作的优势

## 阶段 7: 文档和类型提示

### 7.1 代码文档

- 所有公共函数和类使用 Google style docstrings
- 包含参数说明、返回值、示例用法

### 7.2 类型提示

- 所有函数参数和返回值添加完整类型提示
- 使用 `from __future__ import annotations` 支持延迟求值

## 技术要点

### 性能优化

- 使用 `numpy` 向量化操作，避免 Python 循环
- 网格使用 `int8` 类型（3 种状态只需 1 字节）
- 预分配所有数组，避免动态扩展
- 使用 `numpy.roll` 或切片操作进行邻域计算

### 健壮性

- 参数验证（范围检查、类型检查）
- 错误处理（清晰的异常消息）
- 随机种子支持（可复现性）
- 边界条件处理

### 代码质量

- 遵循 PEP 8 代码风格
- 使用类型提示
- 模块化设计
- 清晰的命名和注释

