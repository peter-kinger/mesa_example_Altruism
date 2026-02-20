# Altruism 模型设计文档

## 1. 模型说明

### 1.1 模型背景

Altruism 是一个进化生物学模型，用于研究在社交和环境条件影响下，利他主义（altruistic）和自私（selfish）两种性状的适应度竞争。该模型展示了在正常环境下，自私个体通常占优；但在恶劣环境条件下，利他主义群体能够生存甚至占主导地位。

### 1.2 核心机制

#### 网格结构
- 模型运行在二维网格上，每个 patch 代表一个空间位置
- 每个 patch 与其上下左右四个邻居形成"十字形"邻域（5 个 patch）

#### Agent 类型
- **Altruistic (A)**: 利他主义个体，颜色为粉色（pink）
- **Selfish (S)**: 自私个体，颜色为绿色（green）
- **Empty (Void)**: 空位置，颜色为黑色（black）

#### Fitness 计算

每个 patch 根据其类型和邻域环境计算适应度：

- **Altruistic (A)**:
  ```
  fitness = 1 - cost + (邻域中 A 的数量 / 5) * benefit
  ```

- **Selfish (S)**:
  ```
  fitness = 1 + (邻域中 A 的数量 / 5) * benefit
  ```

- **Empty (Void)**:
  ```
  fitness = harshness
  ```

其中：
- `cost`: 利他主义的成本（Altruism-Cost）
- `benefit`: 从利他主义中获得的收益（Benefit-From-Altruism）
- `harshness`: 环境恶劣程度，影响空位置的适应度

#### Lottery 机制

每个 patch 位置通过"遗传彩票"决定下一代的类型：

1. **收集邻域适应度**: 中心 patch 及其四个邻居的适应度被分类统计
   - `alt_fitness`: 所有 A 类型 patch 的适应度之和
   - `self_fitness`: 所有 S 类型 patch 的适应度之和
   - `harsh_fitness`: 所有空位置的适应度之和

2. **计算权重**: 
   ```
   fitness_sum = alt_fitness + self_fitness + harsh_fitness + disease
   alt_weight = alt_fitness / fitness_sum
   self_weight = self_fitness / fitness_sum
   harsh_weight = (harsh_fitness + disease) / fitness_sum
   ```

3. **随机选择**: 生成 0-1 之间的随机数
   - 如果 < `alt_weight`: 变为 A
   - 如果 < `alt_weight + self_weight`: 变为 S
   - 否则: 变为 Empty

### 1.3 关键参数

- **altruistic-probability**: 初始利他主义个体的比例
- **selfish-probability**: 初始自私个体的比例
- **altruism-cost**: 利他主义的成本（通常 0.0-1.0）
- **benefit-from-altruism**: 从利他主义中获得的收益（通常 0.0-1.0）
- **harshness**: 环境恶劣程度，影响空位置的适应度（通常 0.0-1.0）
- **disease**: 疾病因素，增加个体死亡概率（通常 0.0-1.0）

### 1.4 模型行为

- **正常环境**（harshness=0, disease=0）: 自私个体通常占优，利他主义群体被淘汰
- **恶劣环境**（harshness>0 或 disease>0）: 利他主义群体能够生存，甚至占主导地位
- **演化动态**: 通过 fitness 差异和 lottery 机制，种群比例随时间演化

## 2. 实现愿景

### 2.1 纯 Python 实现（v0.1）

**目标**: 实现模型的核心逻辑，简洁、易理解、易维护

**特点**:
- 使用 `numpy` 进行高效的网格操作和数值计算
- 使用 `matplotlib` 进行可视化（可选）
- 最小化依赖，保持代码简洁
- 清晰的模块化设计，便于理解和扩展


### 2.2 Mesa 框架实现（v0.2+）

**目标**: 提供完整的交互式可视化界面

**特点**:
- 基于 Mesa 框架的 Agent-based 建模
- Web 界面实时可视化
- 参数实时调整
- 数据收集和分析工具

**适用场景**:
- 教学演示
- 交互式实验
- 参数空间探索
- 模型展示

### 2.3 实现方式对比

| 特性 | 纯 Python | Mesa |
|------|-----------|------|
| 代码复杂度 | 低 | 中 |
| 依赖数量 | 少（numpy + matplotlib） | 多（mesa + 相关依赖） |
| 性能 | 高（numpy 优化） | 中（框架开销） |
| 可视化 | 静态/简单动画 | 交互式 Web 界面 |
| 参数调整 | 代码/配置文件 | 实时滑块 |
| 适用场景 | 研究、原型 | 教学、演示 |

