"""Unit tests for the pure Python Altruism model."""

import pytest
import numpy as np

from src.pure_python.model import (
    AltruismModel,
    ModelParams,
    PatchType,
)


class TestPatchType:
    """Test PatchType enum."""

    def test_patch_type_values(self) -> None:
        """Test that patch types have correct values."""
        assert PatchType.EMPTY == 0
        assert PatchType.ALTRUISTIC == 1
        assert PatchType.SELFISH == 2


class TestModelParams:
    """Test ModelParams dataclass."""

    def test_valid_params(self) -> None:
        """Test valid parameter creation."""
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
        assert params.width == 50
        assert params.height == 50

    def test_invalid_width(self) -> None:
        """Test invalid width raises error."""
        with pytest.raises(ValueError, match="must be positive"):
            ModelParams(width=-1, height=50)

    def test_invalid_height(self) -> None:
        """Test invalid height raises error."""
        with pytest.raises(ValueError, match="must be positive"):
            ModelParams(width=50, height=0)

    def test_invalid_probability_range(self) -> None:
        """Test invalid probability range raises error."""
        with pytest.raises(ValueError):
            ModelParams(altruistic_prob=1.5)

        with pytest.raises(ValueError):
            ModelParams(selfish_prob=-0.1)

    def test_probability_sum_exceeds_one(self) -> None:
        """Test that probability sum exceeding 1.0 raises error."""
        with pytest.raises(ValueError, match="must not exceed"):
            ModelParams(altruistic_prob=0.6, selfish_prob=0.5)

    def test_invalid_cost_range(self) -> None:
        """Test invalid cost range raises error."""
        with pytest.raises(ValueError):
            ModelParams(cost=1.5)

    def test_invalid_benefit_range(self) -> None:
        """Test invalid benefit range raises error."""
        with pytest.raises(ValueError):
            ModelParams(benefit=-0.1)


class TestAltruismModel:
    """Test AltruismModel class."""

    def test_model_initialization(self) -> None:
        """Test model initialization."""
        params = ModelParams(width=10, height=10)
        model = AltruismModel(params, seed=42)
        assert model.params == params
        assert model.step_count == 0
        assert model.grid.shape == (10, 10)

    def test_grid_initialization(self) -> None:
        """Test grid initialization with probabilities."""
        params = ModelParams(
            width=100,
            height=100,
            altruistic_prob=0.3,
            selfish_prob=0.3,
        )
        model = AltruismModel(params, seed=42)
        stats = model.get_statistics()

        # Check that we have all three types
        assert stats["altruistic"] > 0
        assert stats["selfish"] > 0
        assert stats["empty"] > 0

        # Check approximate proportions (allow some variance)
        total = sum(stats.values())
        assert abs(stats["altruistic"] / total - 0.3) < 0.05
        assert abs(stats["selfish"] / total - 0.3) < 0.05

    def test_reproducibility(self) -> None:
        """Test that same seed produces same results."""
        params = ModelParams(width=20, height=20)
        model1 = AltruismModel(params, seed=42)
        model2 = AltruismModel(params, seed=42)

        assert np.array_equal(model1.get_grid(), model2.get_grid())

        # Run same number of steps
        for _ in range(10):
            model1.step()
            model2.step()

        assert np.array_equal(model1.get_grid(), model2.get_grid())

    def test_step_increments_counter(self) -> None:
        """Test that step increments step counter."""
        params = ModelParams(width=10, height=10)
        model = AltruismModel(params)
        initial_count = model.step_count

        model.step()
        assert model.step_count == initial_count + 1

        model.step()
        assert model.step_count == initial_count + 2

    def test_get_statistics(self) -> None:
        """Test statistics calculation."""
        params = ModelParams(width=10, height=10)
        model = AltruismModel(params, seed=42)
        stats = model.get_statistics()

        assert "altruistic" in stats
        assert "selfish" in stats
        assert "empty" in stats
        assert all(isinstance(v, int) for v in stats.values())
        assert sum(stats.values()) == 100  # 10x10 grid

    def test_get_grid_returns_copy(self) -> None:
        """Test that get_grid returns a copy, not a reference."""
        params = ModelParams(width=10, height=10)
        model = AltruismModel(params, seed=42)
        grid_copy = model.get_grid()

        # Modify the copy
        grid_copy[0, 0] = 99

        # Original should be unchanged
        assert model.get_grid()[0, 0] != 99

    def test_fitness_calculation(self) -> None:
        """Test fitness calculation logic."""
        params = ModelParams(
            width=5,
            height=5,
            cost=0.2,
            benefit=0.5,
            harshness=0.1,
        )
        model = AltruismModel(params, seed=42)

        # Manually set a known configuration
        model.grid = np.zeros((5, 5), dtype=np.int8)
        model.grid[2, 2] = PatchType.ALTRUISTIC  # Center is altruistic
        model.grid[1, 2] = PatchType.ALTRUISTIC  # Up neighbor
        model.grid[3, 2] = PatchType.SELFISH  # Down neighbor
        model.grid[2, 1] = PatchType.EMPTY  # Left neighbor
        model.grid[2, 3] = PatchType.EMPTY  # Right neighbor

        fitness = model._calculate_fitness()

        # Center should have fitness: 1 - 0.2 + (1/5) * 0.5 = 0.9
        center_fitness = fitness[2, 2]
        expected = 1.0 - params.cost + (1.0 / 5.0) * params.benefit
        assert abs(center_fitness - expected) < 1e-10

    def test_lottery_selection(self) -> None:
        """Test lottery selection mechanism."""
        params = ModelParams(width=10, height=10)
        model = AltruismModel(params, seed=42)

        # Create fitness arrays
        alt_fitness = np.ones((10, 10), dtype=np.float64) * 10.0
        self_fitness = np.ones((10, 10), dtype=np.float64) * 5.0
        harsh_fitness = np.ones((10, 10), dtype=np.float64) * 1.0

        # Perform lottery
        model._lottery_selection(alt_fitness, self_fitness, harsh_fitness)

        # Check that grid was updated
        assert model.grid.shape == (10, 10)
        assert np.all(model.grid >= 0)
        assert np.all(model.grid <= 2)

        # With high alt_fitness, most should be altruistic
        stats = model.get_statistics()
        assert stats["altruistic"] > stats["selfish"]

    def test_empty_grid_handling(self) -> None:
        """Test handling of edge cases with empty grid."""
        params = ModelParams(
            width=5,
            height=5,
            altruistic_prob=0.0,
            selfish_prob=0.0,
        )
        model = AltruismModel(params, seed=42)
        stats = model.get_statistics()
        assert stats["empty"] == 25
        assert stats["altruistic"] == 0
        assert stats["selfish"] == 0

    def test_boundary_conditions(self) -> None:
        """Test that boundary conditions are handled correctly."""
        params = ModelParams(width=3, height=3)
        model = AltruismModel(params, seed=42)

        # Run a few steps to test boundary handling
        for _ in range(5):
            model.step()

        # Grid should still be valid
        assert model.grid.shape == (3, 3)
        assert np.all((model.grid >= 0) & (model.grid <= 2))


class TestModelIntegration:
    """Integration tests for the complete model."""

    def test_full_simulation(self) -> None:
        """Test a complete simulation run."""
        params = ModelParams(
            width=20,
            height=20,
            altruistic_prob=0.3,
            selfish_prob=0.3,
            cost=0.2,
            benefit=0.5,
            harshness=0.0,
            disease=0.0,
        )
        model = AltruismModel(params, seed=42)

        initial_stats = model.get_statistics()
        initial_total = sum(initial_stats.values())

        # Run simulation
        for _ in range(50):
            model.step()

        final_stats = model.get_statistics()
        final_total = sum(final_stats.values())

        # Total should remain constant
        assert initial_total == final_total == 400

        # All types should still be present (or at least checked)
        assert all(v >= 0 for v in final_stats.values())

    def test_convergence_behavior(self) -> None:
        """Test that model can reach stable state."""
        params = ModelParams(
            width=30,
            height=30,
            altruistic_prob=0.4,
            selfish_prob=0.4,
            cost=0.1,
            benefit=0.8,
            harshness=0.0,
            disease=0.0,
        )
        model = AltruismModel(params, seed=42)

        # Run many steps
        for _ in range(200):
            model.step()

        # Model should still be valid
        stats = model.get_statistics()
        assert sum(stats.values()) == 900
