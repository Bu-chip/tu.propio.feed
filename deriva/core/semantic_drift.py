"""
Semantic Drift Engine

Performs random walks on knowledge graphs (Wikipedia/Wikidata) to find
tangentially related concepts at controlled distances.
"""

import random
import logging
from typing import List, Set, Dict, Tuple, Optional
from dataclasses import dataclass
import wikipedia
import networkx as nx
from SPARQLWrapper import SPARQLWrapper, JSON

logger = logging.getLogger(__name__)


@dataclass
class Concept:
    """Represents a concept in the knowledge graph."""
    title: str
    qid: Optional[str] = None  # Wikidata QID
    distance: int = 0
    interestingness: float = 0.5
    properties: Dict[str, any] = None

    def __post_init__(self):
        if self.properties is None:
            self.properties = {}

    def __hash__(self):
        return hash(self.title)

    def __eq__(self, other):
        return isinstance(other, Concept) and self.title == other.title


class SemanticDriftEngine:
    """
    Engine for semantic drift using Wikipedia and Wikidata.

    Performs controlled random walks to discover tangentially related concepts.
    """

    def __init__(
        self,
        chaos_level: float = 0.5,
        drift_distance: Tuple[int, int] = (2, 3),
        min_interestingness: float = 0.3,
        max_interestingness: float = 0.8,
        use_wikidata: bool = True,
        use_wikipedia: bool = True,
        language: str = "en",
    ):
        """
        Initialize the semantic drift engine.

        Args:
            chaos_level: Randomness level (0.0 = deterministic, 1.0 = maximum chaos)
            drift_distance: Min and max distance in graph hops
            min_interestingness: Minimum interestingness score (filters too obscure)
            max_interestingness: Maximum interestingness score (filters too popular)
            use_wikidata: Whether to use Wikidata SPARQL queries
            use_wikipedia: Whether to use Wikipedia API
            language: Language code for Wikipedia
        """
        self.chaos_level = chaos_level
        self.drift_distance = drift_distance
        self.min_interestingness = min_interestingness
        self.max_interestingness = max_interestingness
        self.use_wikidata = use_wikidata
        self.use_wikipedia = use_wikipedia
        self.language = language

        # Set Wikipedia language
        wikipedia.set_lang(language)

        # Wikidata SPARQL endpoint
        self.wikidata_endpoint = SPARQLWrapper("https://query.wikidata.org/sparql")
        self.wikidata_endpoint.setReturnFormat(JSON)

        # Cache for graph traversal
        self.graph_cache: nx.Graph = nx.Graph()
        self.visited_concepts: Set[str] = set()

        logger.info(
            f"Initialized SemanticDriftEngine: chaos={chaos_level}, "
            f"distance={drift_distance}, language={language}"
        )

    def drift(
        self,
        seed_concepts: List[str],
        num_concepts: int = 5,
    ) -> List[Concept]:
        """
        Perform semantic drift from seed concepts.

        Args:
            seed_concepts: Starting concepts/keywords
            num_concepts: Number of tangential concepts to return

        Returns:
            List of tangentially related concepts
        """
        logger.info(f"Starting drift from seeds: {seed_concepts}")

        all_drifted_concepts: List[Concept] = []

        for seed in seed_concepts:
            try:
                concepts = self._drift_from_single_seed(seed, num_concepts)
                all_drifted_concepts.extend(concepts)
            except Exception as e:
                logger.error(f"Error drifting from '{seed}': {e}")
                continue

        # Deduplicate and score
        unique_concepts = self._deduplicate_and_score(all_drifted_concepts)

        # Filter by interestingness
        filtered = [
            c for c in unique_concepts
            if self.min_interestingness <= c.interestingness <= self.max_interestingness
        ]

        # Sort by interestingness with chaos
        filtered.sort(
            key=lambda c: c.interestingness + random.uniform(-self.chaos_level, self.chaos_level)
        )

        # Return top N
        result = filtered[:num_concepts]

        logger.info(f"Drift complete: {len(result)} concepts found")
        for c in result:
            logger.debug(f"  - {c.title} (distance={c.distance}, score={c.interestingness:.2f})")

        return result

    def _drift_from_single_seed(self, seed: str, num_concepts: int) -> List[Concept]:
        """Perform drift from a single seed concept."""
        # Get Wikipedia page
        try:
            page = wikipedia.page(seed, auto_suggest=True)
        except wikipedia.exceptions.DisambiguationError as e:
            # Pick a random option from disambiguation
            page = wikipedia.page(random.choice(e.options[:5]))
        except wikipedia.exceptions.PageError:
            logger.warning(f"Page not found for '{seed}'")
            return []

        seed_concept = Concept(
            title=page.title,
            distance=0,
            interestingness=0.5,
        )

        # Build local graph from links
        concepts = self._random_walk_wikipedia(seed_concept, num_concepts * 2)

        return concepts

    def _random_walk_wikipedia(self, start: Concept, max_concepts: int) -> List[Concept]:
        """
        Perform random walk on Wikipedia links.

        Args:
            start: Starting concept
            max_concepts: Maximum concepts to explore

        Returns:
            List of concepts at desired distance
        """
        concepts_at_distance: Dict[int, List[Concept]] = {i: [] for i in range(6)}
        concepts_at_distance[0] = [start]

        visited = {start.title}
        queue = [(start, 0)]

        min_dist, max_dist = self.drift_distance

        while queue and len(visited) < max_concepts:
            current, distance = queue.pop(0)

            if distance >= max_dist:
                continue

            # Get links from Wikipedia page
            try:
                page = wikipedia.page(current.title, auto_suggest=False)
                links = page.links
            except Exception as e:
                logger.debug(f"Error fetching links for '{current.title}': {e}")
                continue

            # Randomly sample links (chaos-controlled)
            num_links_to_follow = max(
                3,
                int(10 * (1 + self.chaos_level))
            )
            sampled_links = random.sample(
                links,
                min(num_links_to_follow, len(links))
            )

            for link in sampled_links:
                if link not in visited:
                    visited.add(link)

                    new_concept = Concept(
                        title=link,
                        distance=distance + 1,
                        interestingness=self._calculate_interestingness(link),
                    )

                    concepts_at_distance[distance + 1].append(new_concept)

                    if distance + 1 < max_dist:
                        queue.append((new_concept, distance + 1))

        # Collect concepts at desired distance
        result = []
        for dist in range(min_dist, max_dist + 1):
            result.extend(concepts_at_distance[dist])

        return result

    def _calculate_interestingness(self, title: str) -> float:
        """
        Calculate interestingness score for a concept.

        Higher score = more popular/well-known
        Lower score = more obscure

        We want medium scores (sweet spot).
        """
        try:
            # Try to get page summary (faster than full page)
            page = wikipedia.page(title, auto_suggest=False)

            # Heuristics:
            # - Length of summary (longer = more developed = more popular)
            # - Number of sections
            # - Presence of references

            summary_length = len(page.summary)
            num_sections = len(page.sections)

            # Normalize to 0-1 range
            # Popular pages: 5000+ chars, 10+ sections
            # Obscure pages: < 500 chars, < 3 sections

            length_score = min(1.0, summary_length / 5000)
            section_score = min(1.0, num_sections / 10)

            # Average
            score = (length_score + section_score) / 2

            return score

        except Exception:
            # If we can't fetch, assume medium interestingness
            return 0.5

    def _deduplicate_and_score(self, concepts: List[Concept]) -> List[Concept]:
        """Remove duplicates and finalize scores."""
        seen = {}
        for concept in concepts:
            if concept.title not in seen:
                seen[concept.title] = concept
            else:
                # Keep the one with better distance or score
                existing = seen[concept.title]
                if concept.distance < existing.distance:
                    seen[concept.title] = concept
                elif concept.distance == existing.distance and concept.interestingness > existing.interestingness:
                    seen[concept.title] = concept

        return list(seen.values())

    def get_wikidata_qid(self, title: str) -> Optional[str]:
        """
        Get Wikidata QID for a Wikipedia page title.

        Args:
            title: Wikipedia page title

        Returns:
            Wikidata QID (e.g., "Q5") or None
        """
        if not self.use_wikidata:
            return None

        try:
            query = f"""
            SELECT ?item WHERE {{
              ?article schema:about ?item ;
                schema:isPartOf <https://{self.language}.wikipedia.org/> ;
                schema:name "{title}"@{self.language} .
            }}
            LIMIT 1
            """

            self.wikidata_endpoint.setQuery(query)
            results = self.wikidata_endpoint.query().convert()

            if results["results"]["bindings"]:
                qid_url = results["results"]["bindings"][0]["item"]["value"]
                qid = qid_url.split("/")[-1]
                return qid

        except Exception as e:
            logger.debug(f"Error fetching Wikidata QID for '{title}': {e}")

        return None

    def explore_wikidata_properties(self, qid: str, num_hops: int = 2) -> List[str]:
        """
        Explore Wikidata properties to find related concepts.

        This is an alternative/complementary approach to Wikipedia link walking.

        Args:
            qid: Wikidata QID (e.g., "Q5" for human)
            num_hops: Number of property hops to explore

        Returns:
            List of related concept titles
        """
        if not self.use_wikidata:
            return []

        try:
            # SPARQL query to get related items via properties
            query = f"""
            SELECT DISTINCT ?relatedLabel WHERE {{
              wd:{qid} ?prop ?related .
              ?related rdfs:label ?relatedLabel .
              FILTER(LANG(?relatedLabel) = "{self.language}")
            }}
            LIMIT 50
            """

            self.wikidata_endpoint.setQuery(query)
            results = self.wikidata_endpoint.query().convert()

            related_titles = [
                binding["relatedLabel"]["value"]
                for binding in results["results"]["bindings"]
            ]

            return related_titles

        except Exception as e:
            logger.error(f"Error exploring Wikidata properties for {qid}: {e}")
            return []
