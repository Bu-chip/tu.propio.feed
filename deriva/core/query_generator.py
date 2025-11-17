"""
Query Generator

Transforms tangential concepts into search queries for different platforms.
"""

import random
import logging
from typing import List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SearchQuery:
    """Represents a search query for a platform."""
    text: str
    platform: str
    concept: str
    modifiers: List[str]
    language: str = "en"


class QueryGenerator:
    """
    Generates search queries from tangential concepts.

    Adds context, modifiers, and variations to make queries realistic.
    """

    # Query modifiers by category
    MODIFIERS = {
        "youtube": [
            "documentary",
            "tutorial",
            "explained",
            "how it works",
            "history of",
            "deep dive",
            "introduction to",
            "advanced",
            "beginner guide",
            "live",
            "interview",
            "lecture",
            "demonstration",
            "analysis",
            "review",
            "comparison",
        ],
        "google": [
            "what is",
            "how to",
            "why",
            "history",
            "definition",
            "examples",
            "explained",
            "guide",
            "research",
            "study",
            "paper",
            "article",
        ],
        "reddit": [
            "discussion",
            "community",
            "advice",
            "experiences",
            "recommendations",
            "beginner",
            "advanced",
            "tips",
            "resources",
        ],
        "instagram": [
            "art",
            "photo",
            "photography",
            "aesthetic",
            "beautiful",
            "creative",
            "inspiration",
        ],
    }

    # Temporal modifiers
    TEMPORAL = [
        "2024",
        "2023",
        "recent",
        "latest",
        "classic",
        "vintage",
        "modern",
        "contemporary",
        "historical",
    ]

    # Technical level modifiers
    TECHNICAL_LEVEL = [
        "beginner",
        "intermediate",
        "advanced",
        "expert",
        "simple",
        "technical",
        "in-depth",
        "overview",
    ]

    # Alternative languages (for occasional variety)
    LANGUAGES = {
        "en": 1.0,
        "es": 0.05,
        "fr": 0.02,
        "de": 0.02,
        "it": 0.01,
    }

    def __init__(
        self,
        queries_per_concept: int = 2,
        allow_multilingual: bool = False,
        multilingual_probability: float = 0.1,
    ):
        """
        Initialize query generator.

        Args:
            queries_per_concept: Number of query variations per concept
            allow_multilingual: Whether to generate queries in other languages
            multilingual_probability: Probability of non-English query
        """
        self.queries_per_concept = queries_per_concept
        self.allow_multilingual = allow_multilingual
        self.multilingual_probability = multilingual_probability

        logger.info(f"Initialized QueryGenerator: queries_per_concept={queries_per_concept}")

    def generate_queries(
        self,
        concepts: List[str],
        platform: str = "youtube",
    ) -> List[SearchQuery]:
        """
        Generate search queries from concepts.

        Args:
            concepts: List of concept strings
            platform: Target platform (youtube, google, reddit, instagram)

        Returns:
            List of SearchQuery objects
        """
        queries = []

        for concept in concepts:
            for _ in range(self.queries_per_concept):
                query = self._generate_single_query(concept, platform)
                queries.append(query)

        logger.info(f"Generated {len(queries)} queries for {len(concepts)} concepts")

        return queries

    def _generate_single_query(self, concept: str, platform: str) -> SearchQuery:
        """Generate a single query variation."""

        # Determine language
        language = self._select_language()

        # Base query is the concept
        query_text = concept

        # Add modifiers based on platform
        modifiers = []

        # Platform-specific modifier (80% chance)
        if random.random() < 0.8:
            modifier = random.choice(self.MODIFIERS.get(platform, []))
            modifiers.append(modifier)

            # Position: before or after concept
            if random.random() < 0.5:
                query_text = f"{modifier} {query_text}"
            else:
                query_text = f"{query_text} {modifier}"

        # Temporal modifier (20% chance)
        if random.random() < 0.2:
            temporal = random.choice(self.TEMPORAL)
            modifiers.append(temporal)
            query_text = f"{query_text} {temporal}"

        # Technical level modifier (30% chance)
        if random.random() < 0.3:
            level = random.choice(self.TECHNICAL_LEVEL)
            modifiers.append(level)
            query_text = f"{query_text} {level}"

        # Translate if non-English (simplified - just flag it)
        if language != "en":
            # In a real implementation, you'd use a translation API
            # For now, just mark it
            query_text = f"{query_text}"  # Keep English for MVP

        return SearchQuery(
            text=query_text,
            platform=platform,
            concept=concept,
            modifiers=modifiers,
            language=language,
        )

    def _select_language(self) -> str:
        """Select query language based on probabilities."""
        if not self.allow_multilingual:
            return "en"

        if random.random() > self.multilingual_probability:
            return "en"

        # Weighted random selection
        languages = list(self.LANGUAGES.keys())
        weights = list(self.LANGUAGES.values())

        return random.choices(languages, weights=weights)[0]

    def add_custom_modifier(self, platform: str, modifier: str) -> None:
        """
        Add a custom modifier for a platform.

        Args:
            platform: Platform name
            modifier: Modifier text
        """
        if platform not in self.MODIFIERS:
            self.MODIFIERS[platform] = []

        self.MODIFIERS[platform].append(modifier)
        logger.debug(f"Added custom modifier '{modifier}' for {platform}")
