"""Performance tests for the Altruism model."""

import time

import numpy as np
import pytest

from src.pure_python.model import AltruismModel, ModelParams


class TestPerformance:
    """Performance tests."""

    def test_large_grid_performance(self) -> None:
        """Test performance with large grid."""
        params = ModelParams(
            width=200,
            height=200,
            altruistic_prob=0.3,
            selfish_prob=0.3,
        )
        model = AltruismModel(params, seed=42)

        # Time a single step
        start = time.time()
        model.step()
        elapsed = time.time() - start

        # Should complete in reasonable time (< 1 second for 200x200)
        assert elapsed < 1.0, f"Step took {elapsed:.3f}s, expected < 1.0s"

    def test_vectorization_benefit(self) -> None:
        """Verify that vectorization is being used."""
        params = ModelParams(width=100, height=100)
        model = AltruismModel(params, seed=42)

        # Time multiple steps
        steps = 10
        start = time.time()
        for _ in range(steps):
            model.step()
        elapsed = time.time() - start

        # Average time per step should be reasonable
        avg_time = elapsed / steps
        assert (
            avg_time < 0.5
        ), f"Average step time {avg_time:.3f}s is too slow"

    def test_memory_efficiency(self) -> None:
        """Test that grid uses efficient data types."""
        params = ModelParams(width=100, height=100)
        model = AltruismModel(params, seed=42)

        # Grid should use int8 (1 byte per cell)
        assert model.grid.dtype == np.int8
        assert model.grid.nbytes == 100 * 100 * 1  # 10,000 bytes

    def test_fitness_calculation_efficiency(self) -> None:
        """Test fitness calculation performance."""
        params = ModelParams(width=150, height=150)
        model = AltruismModel(params, seed=42)

        # Time fitness calculation
        start = time.time()
        fitness = model._calculate_fitness()
        elapsed = time.time() - start

        # Should be fast (< 0.1s for 150x150)
        assert elapsed < 0.1, f"Fitness calculation took {elapsed:.3f}s"

        # Result should be correct shape and type
        assert fitness.shape == (150, 150)
        assert fitness.dtype == np.float64

    def test_batch_simulation_performance(self) -> None:
        """Test performance of running multiple simulations."""
        params = ModelParams(width=50, height=50)
        num_simulations = 5
        steps_per_sim = 20

        start = time.time()
        for _ in range(num_simulations):
            model = AltruismModel(params, seed=None)
            for _ in range(steps_per_sim):
                model.step()
        elapsed = time.time() - start

        # Should complete in reasonable time
        total_steps = num_simulations * steps_per_sim
        avg_time = elapsed / total_steps
        assert (
            avg_time < 0.01
        ), f"Average step time {avg_time:.4f}s is too slow"
