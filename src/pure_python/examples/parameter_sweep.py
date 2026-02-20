"""Altruism 模型的参数扫描示例。"""

from src.pure_python.analysis import run_simulation
from src.pure_python.model import ModelParams

try:
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("matplotlib and numpy are required for this example")
    print("Install them with: pip install matplotlib numpy")
    exit(1)


def main() -> None:
    """运行参数扫描示例。"""
    # 定义参数范围
    cost_values = [0.1, 0.2, 0.3, 0.4]
    benefit_values = [0.3, 0.5, 0.7]

    results = []

    print("正在运行参数扫描...")
    for cost in cost_values:
        for benefit in benefit_values:
            params = ModelParams(
                width=30,
                height=30,
                altruistic_prob=0.3,
                selfish_prob=0.3,
                cost=cost,
                benefit=benefit,
                harshness=0.0,
                disease=0.0,
            )

            statistics_history = run_simulation(params, steps=50, seed=42)
            final_stats = statistics_history[-1]

            results.append(
                {
                    "cost": cost,
                    "benefit": benefit,
                    "final_altruistic": final_stats["altruistic"],
                    "final_selfish": final_stats["selfish"],
                    "final_empty": final_stats["empty"],
                }
            )

            print(
                f"  cost={cost:.1f}, benefit={benefit:.1f} -> "
                f"利他:{final_stats['altruistic']}, "
                f"自私:{final_stats['selfish']}, "
                f"空:{final_stats['empty']}"
            )

    # 可视化结果
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # 准备热力图数据
    cost_array = np.array([r["cost"] for r in results])
    benefit_array = np.array([r["benefit"] for r in results])
    alt_array = np.array([r["final_altruistic"] for r in results])
    self_array = np.array([r["final_selfish"] for r in results])
    empty_array = np.array([r["final_empty"] for r in results])

    # 创建热力图
    for idx, (data, title) in enumerate(
        [
            (alt_array, "最终利他主义数量"),
            (self_array, "最终自私数量"),
            (empty_array, "最终空位置数量"),
        ]
    ):
        # 重塑数据用于热力图
        unique_costs = np.unique(cost_array)
        unique_benefits = np.unique(benefit_array)
        heatmap_data = np.zeros((len(unique_costs), len(unique_benefits)))

        for i, cost in enumerate(unique_costs):
            for j, benefit in enumerate(unique_benefits):
                mask = (cost_array == cost) & (benefit_array == benefit)
                if np.any(mask):
                    heatmap_data[i, j] = data[mask][0]

        im = axes[idx].imshow(
            heatmap_data,
            aspect="auto",
            cmap="viridis",
            origin="lower",
        )
        axes[idx].set_xticks(range(len(unique_benefits)))
        axes[idx].set_xticklabels([f"{b:.1f}" for b in unique_benefits])
        axes[idx].set_yticks(range(len(unique_costs)))
        axes[idx].set_yticklabels([f"{c:.1f}" for c in unique_costs])
        axes[idx].set_xlabel("收益 (Benefit)")
        axes[idx].set_ylabel("成本 (Cost)")
        axes[idx].set_title(title)
        plt.colorbar(im, ax=axes[idx])

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
