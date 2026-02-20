"""使用 Mesa 进行参数扫描的示例。"""

from __future__ import annotations

from mesa.batchrunner import BatchRunner

from src.mesa.agent import PatchType
from src.mesa.model import AltruismModel


def main() -> None:
    """运行参数扫描。"""
    # 定义固定参数
    fixed_params = {
        "width": 30,
        "height": 30,
        "altruistic_prob": 0.3,
        "selfish_prob": 0.3,
    }

    # 定义可变参数范围
    variable_params = {
        "cost": [0.1, 0.2, 0.3, 0.4],
        "benefit": [0.3, 0.5, 0.7],
        "harshness": [0.0, 0.2],
        "disease": [0.0, 0.1],
    }

    # 定义数据收集器
    model_reporters = {
        "Altruistic": lambda m: m._count_patches(PatchType.ALTRUISTIC),
        "Selfish": lambda m: m._count_patches(PatchType.SELFISH),
        "Empty": lambda m: m._count_patches(PatchType.EMPTY),
    }

    # 创建批处理运行器
    batch_run = BatchRunner(
        AltruismModel,
        variable_parameters=variable_params,
        fixed_parameters=fixed_params,
        iterations=5,  # 每个参数组合运行 5 次
        max_steps=100,  # 最多运行 100 步
        model_reporters=model_reporters,
    )

    # 运行批处理
    print("正在运行参数扫描...")
    batch_run.run_all()

    # 获取结果
    run_data = batch_run.get_model_vars_dataframe()
    agent_data = batch_run.get_agent_vars_dataframe()

    # 保存结果
    run_data.to_csv("mesa_parameter_sweep_results.csv", index=False)
    print(f"\n结果已保存到 mesa_parameter_sweep_results.csv")
    print(f"共运行 {len(run_data)} 个实验")

    # 显示部分结果
    print("\n前 10 个实验结果:")
    print(
        run_data[
            [
                "cost",
                "benefit",
                "harshness",
                "disease",
                "Altruistic",
                "Selfish",
                "Empty",
            ]
        ].head(10)
    )


if __name__ == "__main__":
    main()
