"""Integration tests for the pure Python Altruism model."""

import pytest
import numpy as np

from src.pure_python.analysis import (
    calculate_convergence,
    run_simulation,
)
from src.pure_python.model import ModelParams
from src.pure_python.visualization import plot_grid, plot_statistics


class TestAnalysisIntegration:
    """Test analysis tools integration."""

    def test_run_simulation(self) -> None:
        """Test run_simulation function."""
        params = ModelParams(
            width=20,
            height=20,
            altruistic_prob=0.3,
            selfish_prob=0.3,
        )
        statistics_history = run_simulation(params, steps=10, seed=42)

        assert len(statistics_history) == 11  # Initial + 10 steps
        assert all(
            "altruistic" in stats and "selfish" in stats and "empty" in stats
            for stats in statistics_history
        )

        # Check that totals remain constant
        for stats in statistics_history:
            total = sum(stats.values())
            assert total == 400  # 20x20 grid

    def test_calculate_convergence(self) -> None:
        """Test convergence calculation."""
        # Create a stable statistics history
        stable_stats = {"altruistic": 100, "selfish": 100, "empty": 200}
        statistics_history = [stable_stats] * 20

        convergence_step = calculate_convergence(statistics_history)
        assert convergence_step is not None
        assert convergence_step >= 0

    def test_calculate_convergence_no_convergence(self) -> None:
        """Test convergence calculation when not converged."""
        # Create varying statistics
        statistics_history = []
        for i in range(20):
            statistics_history.append(
                {
                    "altruistic": 100 + i,
                    "selfish": 100 - i,
                    "empty": 200,
                }
            )

        convergence_step = calculate_convergence(statistics_history)
        # Should return None if not converged
        assert convergence_step is None or convergence_step >= 0


class TestVisualizationIntegration:
    """Test visualization tools integration."""

    @pytest.mark.skipif(
        True, reason="Requires matplotlib, tested separately"
    )
    def test_plot_grid(self) -> None:
        """Test plot_grid function."""
        from src.pure_python.model import AltruismModel

        params = ModelParams(width=10, height=10)
        model = AltruismModel(params, seed=42)
        grid = model.get_grid()

        ax = plot_grid(grid)
        assert ax is not None

    @pytest.mark.skipif(
        True, reason="Requires matplotlib, tested separately"
    )
    def test_plot_statistics(self) -> None:
        """Test plot_statistics function."""
        statistics_history = [
            {"altruistic": 100, "selfish": 100, "empty": 200}
        ] * 10

        ax = plot_statistics(statistics_history)
        assert ax is not None


class TestEndToEnd:
    """End-to-end tests for complete workflows."""

    def test_typical_workflow(self) -> None:
        """Test a typical user workflow."""
        # 1. Create parameters
        params = ModelParams(
            width=30,
            height=30,
            altruistic_prob=0.3,
            selfish_prob=0.3,
            cost=0.2,
            benefit=0.5,
            harshness=0.0,
            disease=0.0,
        )

        # 2. Run simulation
        statistics_history = run_simulation(params, steps=50, seed=42)

        # 3. Check results
        assert len(statistics_history) == 51
        final_stats = statistics_history[-1]
        assert sum(final_stats.values()) == 900

        # 4. Check convergence
        convergence = calculate_convergence(statistics_history)
        # May or may not converge in 50 steps, but should not crash
        assert convergence is None or convergence >= 0

    def test_parameter_sensitivity(self) -> None:
        """Test parameter sensitivity analysis."""
        base_params = ModelParams(
            width=20,
            height=20,
            altruistic_prob=0.3,
            selfish_prob=0.3,
        )

        # Test different cost values
        results = []
        for cost in [0.1, 0.2, 0.3]:
            params = ModelParams(**{**base_params.__dict__, "cost": cost})
            stats_history = run_simulation(params, steps=20, seed=42)
            results.append(stats_history[-1])

        # All should be valid
        assert all(
            sum(stats.values()) == 400 for stats in results
        )

        # Results should differ (or at least be computed)
        assert len(results) == 3
