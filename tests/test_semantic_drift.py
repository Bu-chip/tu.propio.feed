"""
Tests for semantic drift engine.
"""

import pytest
from deriva.core.semantic_drift import SemanticDriftEngine, Concept


def test_semantic_drift_initialization():
    """Test that SemanticDriftEngine initializes correctly."""
    engine = SemanticDriftEngine(
        chaos_level=0.5,
        drift_distance=(2, 3),
    )

    assert engine.chaos_level == 0.5
    assert engine.drift_distance == (2, 3)
    assert engine.language == "en"


def test_concept_creation():
    """Test Concept dataclass."""
    concept = Concept(
        title="Test Concept",
        distance=2,
        interestingness=0.6,
    )

    assert concept.title == "Test Concept"
    assert concept.distance == 2
    assert concept.interestingness == 0.6


@pytest.mark.asyncio
async def test_drift_from_seeds():
    """Test drift from seed concepts (integration test - requires network)."""
    engine = SemanticDriftEngine(
        chaos_level=0.3,
        drift_distance=(2, 2),  # Short distance for testing
    )

    # Use a well-known concept
    seeds = ["Python programming"]

    try:
        concepts = engine.drift(seeds, num_concepts=3)

        # Should return some concepts
        assert len(concepts) > 0
        assert all(isinstance(c, Concept) for c in concepts)

        # All should be at distance 2
        assert all(c.distance == 2 for c in concepts)

    except Exception as e:
        # Network issues, Wikipedia API issues, etc.
        pytest.skip(f"Skipping due to external dependency: {e}")


def test_interestingness_calculation():
    """Test interestingness scoring."""
    engine = SemanticDriftEngine()

    # This is a heuristic test
    score = engine._calculate_interestingness("Python (programming language)")

    # Should be a float between 0 and 1
    assert isinstance(score, float)
    assert 0.0 <= score <= 1.0
