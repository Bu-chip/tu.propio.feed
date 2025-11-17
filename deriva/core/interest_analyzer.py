"""
Interest Analyzer

Extracts seed concepts from user's current behavior/interests.
This is a placeholder for MVP - manual seed entry.

Future: Analyze browser history, YouTube watch history, etc.
"""

import logging
from typing import List, Optional
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class InterestAnalyzer:
    """
    Analyzes user behavior to extract seed concepts.

    MVP: Manual entry
    Future: Browser history analysis, platform API integration
    """

    def __init__(self, seeds_file: Optional[Path] = None):
        """
        Initialize interest analyzer.

        Args:
            seeds_file: Path to JSON file with manual seed concepts
        """
        self.seeds_file = seeds_file or Path("data/seeds.json")
        logger.info(f"Initialized InterestAnalyzer: seeds_file={self.seeds_file}")

    def get_seed_concepts(self, num_seeds: int = 5) -> List[str]:
        """
        Get seed concepts for drift.

        MVP: Read from file
        Future: Analyze browser history, platform APIs

        Args:
            num_seeds: Number of seed concepts to return

        Returns:
            List of seed concept strings
        """
        # Try to load from file
        if self.seeds_file.exists():
            try:
                with open(self.seeds_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    seeds = data.get("seeds", [])

                if seeds:
                    logger.info(f"Loaded {len(seeds)} seeds from file")
                    return seeds[:num_seeds]

            except Exception as e:
                logger.error(f"Error loading seeds from file: {e}")

        # Default seeds for testing
        default_seeds = [
            "whale communication",
            "animal bioacoustics",
            "machine learning",
            "oceanography",
            "signal processing",
        ]

        logger.warning(f"Using default seeds: {default_seeds}")
        return default_seeds[:num_seeds]

    def save_seed_concepts(self, seeds: List[str]) -> None:
        """
        Save seed concepts to file.

        Args:
            seeds: List of seed concepts
        """
        self.seeds_file.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "seeds": seeds,
            "timestamp": None,  # Could add timestamp
        }

        with open(self.seeds_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved {len(seeds)} seeds to {self.seeds_file}")

    def add_seed_concept(self, seed: str) -> None:
        """
        Add a single seed concept.

        Args:
            seed: Seed concept string
        """
        current_seeds = self.get_seed_concepts(num_seeds=1000)  # Get all

        if seed not in current_seeds:
            current_seeds.append(seed)
            self.save_seed_concepts(current_seeds)
            logger.info(f"Added new seed: {seed}")

    def remove_seed_concept(self, seed: str) -> None:
        """
        Remove a seed concept.

        Args:
            seed: Seed concept to remove
        """
        current_seeds = self.get_seed_concepts(num_seeds=1000)

        if seed in current_seeds:
            current_seeds.remove(seed)
            self.save_seed_concepts(current_seeds)
            logger.info(f"Removed seed: {seed}")

    # Future methods for automatic analysis:

    def analyze_youtube_history(self) -> List[str]:
        """
        Analyze YouTube watch history to extract concepts.

        Future implementation: Use YouTube Data API or browser history.
        """
        raise NotImplementedError("YouTube history analysis not yet implemented")

    def analyze_reddit_history(self) -> List[str]:
        """
        Analyze Reddit browsing to extract concepts.

        Future implementation: Use Reddit API or browser history.
        """
        raise NotImplementedError("Reddit history analysis not yet implemented")

    def analyze_google_searches(self) -> List[str]:
        """
        Analyze Google search history to extract concepts.

        Future implementation: Browser history parsing.
        """
        raise NotImplementedError("Google search analysis not yet implemented")
