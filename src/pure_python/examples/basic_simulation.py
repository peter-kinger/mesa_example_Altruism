"""Altruism 模型的基础模拟示例。"""

from src.pure_python.analysis import run_simulation
from src.pure_python.model import ModelParams
from src.pure_python.visualization import plot_grid, plot_statistics

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("matplotlib is required for this example")
    print("Install it with: pip install matplotlib")
    exit(1)


def main() -> None:
    """运行基础模拟示例。"""
    # 创建模型参数
    params = ModelParams(
        width=50,
        height=50,
        altruistic_prob=0.3,
        selfish_prob=0.3,
        cost=0.2,
        benefit=0.5,
        harshness=0.0,
        disease=0.0,
    )

    # 运行模拟
    print("正在运行模拟...")
    statistics_history = run_simulation(params, steps=100, seed=42)

    # 显示最终统计信息
    final_stats = statistics_history[-1]
    print(f"\n最终统计:")
    print(f"  利他主义: {final_stats['altruistic']}")
    print(f"  自私: {final_stats['selfish']}")
    print(f"  空位置: {final_stats['empty']}")

    # 创建可视化
    from src.pure_python.model import AltruismModel

    model = AltruismModel(params, seed=42)
    for _ in range(100):
        model.step()

    # 绘制最终网格
    fig, axes = plt.subplots(1, 2, figsize=(16, 8))

    plot_grid(model.get_grid(), ax=axes[0], title="最终网格状态")
    plot_statistics(statistics_history, ax=axes[1])

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
