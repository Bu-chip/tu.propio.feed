"""
Basic Usage Example - Deriva

This example demonstrates how to use Deriva programmatically
(without the CLI).
"""

import asyncio
from pathlib import Path

from config.settings import Settings
from deriva.core.semantic_drift import SemanticDriftEngine
from deriva.core.query_generator import QueryGenerator
from deriva.injectors.youtube import YouTubeInjector
from deriva.storage.database import Database, ActivityLog


async def main():
    """
    Run a basic drift session programmatically.
    """
    print("🌊 Deriva - Basic Usage Example\n")

    # 1. Setup
    print("1. Loading configuration...")
    settings = Settings()  # Uses defaults

    # Override some settings
    settings.drift.chaos_level = 0.6
    settings.platforms.youtube.videos_per_query = 1  # Just 1 video for demo

    print(f"   Chaos level: {settings.drift.chaos_level}")
    print(f"   Drift distance: {settings.drift.drift_distance}")

    # 2. Define seed concepts
    print("\n2. Defining seed concepts...")
    seed_concepts = [
        "whale communication",
        "bioacoustics",
    ]
    print(f"   Seeds: {seed_concepts}")

    # 3. Perform semantic drift
    print("\n3. Performing semantic drift...")

    drift_engine = SemanticDriftEngine(
        chaos_level=settings.drift.chaos_level,
        drift_distance=tuple(settings.drift.drift_distance),
    )

    drifted_concepts = drift_engine.drift(
        seed_concepts=seed_concepts,
        num_concepts=3,  # Just 3 concepts for demo
    )

    print(f"   Found {len(drifted_concepts)} tangential concepts:")
    for concept in drifted_concepts:
        print(f"      • {concept.title} (distance={concept.distance})")

    # 4. Generate queries
    print("\n4. Generating search queries...")

    query_gen = QueryGenerator(queries_per_concept=2)

    concept_titles = [c.title for c in drifted_concepts]
    queries = query_gen.generate_queries(concept_titles, platform="youtube")

    print(f"   Generated {len(queries)} queries:")
    for query in queries[:5]:  # Show first 5
        print(f"      • {query.text}")

    # 5. Inject into YouTube
    print("\n5. Injecting into YouTube...")
    print("   (This will open a browser window and watch videos)")

    # Uncomment to actually run injection:
    # async with YouTubeInjector(
    #     headless=False,
    #     videos_per_query=1,
    #     min_watch_time=10,
    #     max_watch_time=20,
    # ) as injector:
    #     stats = await injector.inject(queries)
    #     print(f"\n   Results:")
    #     print(f"      Queries processed: {stats['queries_processed']}")
    #     print(f"      Videos watched: {stats['videos_watched']}")
    #     print(f"      Errors: {stats['errors']}")

    print("   [Skipped for demo - uncomment code to run]")

    # 6. Log to database
    print("\n6. Logging to database...")

    db_path = Path("data/deriva_example.db")

    with Database(db_path) as db:
        db.initialize_schema()

        # Log some activities
        for query in queries[:3]:
            db.log_activity(ActivityLog(
                platform="youtube",
                query=query.text,
                concept=query.concept,
                action="search",
                success=True,
            ))

        print(f"   Logged {min(3, len(queries))} activities to {db_path}")

    # 7. View statistics
    print("\n7. Statistics:")

    with Database(db_path) as db:
        stats = db.get_statistics(days=7)
        print(f"   Total activities: {stats.get('total_activities', 0)}")
        print(f"   Unique concepts: {stats.get('unique_concepts', 0)}")

    print("\n✓ Example complete!")
    print("\nNext steps:")
    print("  - Uncomment the injection code to actually run it")
    print("  - Adjust settings in the code")
    print("  - Check the database: data/deriva_example.db")
    print("  - Use the CLI for full features: python -m deriva run --manual")


if __name__ == "__main__":
    asyncio.run(main())
