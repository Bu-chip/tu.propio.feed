"""
Tests for query generator.
"""

import pytest
from deriva.core.query_generator import QueryGenerator, SearchQuery


def test_query_generator_initialization():
    """Test QueryGenerator initializes correctly."""
    gen = QueryGenerator(queries_per_concept=3)

    assert gen.queries_per_concept == 3


def test_generate_queries():
    """Test query generation."""
    gen = QueryGenerator(queries_per_concept=2)

    concepts = ["whale communication", "bioacoustics"]
    queries = gen.generate_queries(concepts, platform="youtube")

    # Should generate 2 queries per concept = 4 total
    assert len(queries) == 4

    # All should be SearchQuery objects
    assert all(isinstance(q, SearchQuery) for q in queries)

    # All should target youtube
    assert all(q.platform == "youtube" for q in queries)


def test_query_variations():
    """Test that queries have variations."""
    gen = QueryGenerator(queries_per_concept=5)

    concepts = ["machine learning"]
    queries = gen.generate_queries(concepts, platform="youtube")

    # Get query texts
    query_texts = [q.text for q in queries]

    # Should have variations (not all identical)
    # Due to randomness, at least some should be different
    unique_queries = set(query_texts)
    assert len(unique_queries) > 1  # At least some variation


def test_language_selection():
    """Test language selection."""
    gen = QueryGenerator(
        queries_per_concept=1,
        allow_multilingual=False,
    )

    concepts = ["test"]
    queries = gen.generate_queries(concepts)

    # All should be English
    assert all(q.language == "en" for q in queries)
