"""
Deriva CLI

Command-line interface for running drift sessions, managing configuration, and viewing logs.
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.logging import RichHandler
from datetime import datetime

from config.settings import get_settings, Settings
from deriva.core.semantic_drift import SemanticDriftEngine
from deriva.core.query_generator import QueryGenerator
from deriva.core.interest_analyzer import InterestAnalyzer
from deriva.injectors.youtube import YouTubeInjector
from deriva.storage.database import Database, ActivityLog
from deriva.scheduler.jobs import DriftScheduler

# Setup rich console
console = Console()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True, console=console)]
)

logger = logging.getLogger("deriva")


@click.group()
@click.option("--debug", is_flag=True, help="Enable debug logging")
@click.option("--config", type=click.Path(exists=True), help="Path to config file")
@click.pass_context
def cli(ctx, debug, config):
    """
    🌊 DERIVA - Break your algorithmic filter bubble

    Semantic drift system for epistemic expansion.
    """
    # Setup context
    ctx.ensure_object(dict)

    # Load settings
    config_path = Path(config) if config else Path("config/user_config.json")
    settings = get_settings(config_path)

    if debug:
        settings.debug = True
        logging.getLogger().setLevel(logging.DEBUG)

    ctx.obj["settings"] = settings

    # Ensure database is initialized
    with Database(Path(settings.database_url.replace("sqlite:///", ""))) as db:
        db.initialize_schema()


@cli.command()
@click.option("--manual", is_flag=True, help="Run single session (don't schedule)")
@click.option("--chaos", type=float, help="Chaos level override (0.0-1.0)")
@click.option("--seeds", help="Comma-separated seed concepts")
@click.pass_context
def run(ctx, manual, chaos, seeds):
    """
    Run a drift session.

    By default, runs a single session. Use --schedule to run continuously.
    """
    settings: Settings = ctx.obj["settings"]

    # Override chaos if specified
    if chaos is not None:
        settings.drift.chaos_level = chaos

    # Override seeds if specified
    seed_list = None
    if seeds:
        seed_list = [s.strip() for s in seeds.split(",")]

    console.print("\n[bold cyan]🌊 DERIVA - Starting drift session[/bold cyan]\n")

    # Run drift session
    asyncio.run(run_drift_session(settings, seed_list))

    console.print("\n[bold green]✓ Drift session complete[/bold green]\n")


async def run_drift_session(settings: Settings, custom_seeds: Optional[list] = None):
    """
    Execute a complete drift session.

    1. Get seed concepts
    2. Perform semantic drift
    3. Generate queries
    4. Inject into platforms
    5. Log results
    """
    start_time = datetime.now()

    # Step 1: Get seed concepts
    console.print("[yellow]1. Analyzing interests...[/yellow]")

    analyzer = InterestAnalyzer()

    if custom_seeds:
        seed_concepts = custom_seeds
        console.print(f"   Using custom seeds: {seed_concepts}")
    else:
        seed_concepts = analyzer.get_seed_concepts(num_seeds=3)
        console.print(f"   Seed concepts: {seed_concepts}")

    # Step 2: Semantic drift
    console.print("\n[yellow]2. Performing semantic drift...[/yellow]")

    drift_engine = SemanticDriftEngine(
        chaos_level=settings.drift.chaos_level,
        drift_distance=tuple(settings.drift.drift_distance),
        min_interestingness=settings.drift.min_interestingness,
        max_interestingness=settings.drift.max_interestingness,
        use_wikidata=settings.drift.use_wikidata,
        use_wikipedia=settings.drift.use_wikipedia,
        language=settings.drift.language,
    )

    drifted_concepts = drift_engine.drift(
        seed_concepts=seed_concepts,
        num_concepts=settings.drift.concepts_per_session,
    )

    console.print(f"   Found {len(drifted_concepts)} tangential concepts:")
    for concept in drifted_concepts:
        console.print(f"      • {concept.title} (distance={concept.distance}, score={concept.interestingness:.2f})")

    # Step 3: Generate queries
    console.print("\n[yellow]3. Generating search queries...[/yellow]")

    query_gen = QueryGenerator(
        queries_per_concept=settings.drift.queries_per_concept,
        allow_multilingual=settings.drift.allow_multilingual,
        multilingual_probability=settings.drift.multilingual_probability,
    )

    concept_titles = [c.title for c in drifted_concepts]

    # Step 4: Inject into platforms
    total_stats = {"queries": 0, "videos": 0, "errors": 0}

    # YouTube
    if settings.platforms.youtube.enabled:
        console.print("\n[yellow]4. Injecting into YouTube...[/yellow]")

        youtube_queries = query_gen.generate_queries(concept_titles, platform="youtube")
        console.print(f"   Generated {len(youtube_queries)} queries")

        async with YouTubeInjector(
            headless=settings.headless,
            videos_per_query=settings.platforms.youtube.videos_per_query,
            min_watch_time=settings.platforms.youtube.min_watch_time,
            max_watch_time=settings.platforms.youtube.max_watch_time,
            scroll_intensity=tuple(settings.platforms.youtube.scroll_intensity),
            click_related_probability=settings.platforms.youtube.click_related_probability,
        ) as injector:
            stats = await injector.inject(youtube_queries)

            console.print(f"   Queries processed: {stats['queries_processed']}")
            console.print(f"   Videos watched: {stats['videos_watched']}")
            console.print(f"   Errors: {stats['errors']}")

            total_stats["queries"] += stats["queries_processed"]
            total_stats["videos"] += stats.get("videos_watched", 0)
            total_stats["errors"] += stats["errors"]

            # Log to database
            db_path = Path(settings.database_url.replace("sqlite:///", ""))
            with Database(db_path) as db:
                for query in youtube_queries:
                    db.log_activity(ActivityLog(
                        platform="youtube",
                        query=query.text,
                        concept=query.concept,
                        action="search",
                        success=True,
                    ))

    # Step 5: Log session
    end_time = datetime.now()
    duration = int((end_time - start_time).total_seconds())

    db_path = Path(settings.database_url.replace("sqlite:///", ""))
    with Database(db_path) as db:
        db.log_drift_session(
            seed_concepts=seed_concepts,
            drifted_concepts=concept_titles,
            chaos_level=settings.drift.chaos_level,
            drift_distance=tuple(settings.drift.drift_distance),
            num_queries=total_stats["queries"],
            duration_seconds=duration,
            success=total_stats["errors"] == 0,
        )

    # Summary
    console.print("\n[bold green]Session Summary:[/bold green]")
    console.print(f"   Duration: {duration}s")
    console.print(f"   Total queries: {total_stats['queries']}")
    console.print(f"   Total videos: {total_stats['videos']}")
    console.print(f"   Errors: {total_stats['errors']}")


@cli.command()
@click.option("--recent", is_flag=True, help="Show recent activities")
@click.option("--stats", is_flag=True, help="Show statistics")
@click.option("--days", default=7, help="Number of days for stats")
@click.pass_context
def logs(ctx, recent, stats, days):
    """View activity logs and statistics."""
    settings: Settings = ctx.obj["settings"]

    db_path = Path(settings.database_url.replace("sqlite:///", ""))

    with Database(db_path) as db:
        if recent:
            # Show recent activities
            console.print("\n[bold cyan]Recent Activities[/bold cyan]\n")

            activities = db.get_recent_activities(limit=20)

            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Time", style="dim")
            table.add_column("Platform")
            table.add_column("Concept")
            table.add_column("Query")
            table.add_column("Action")
            table.add_column("Status")

            for activity in activities:
                table.add_row(
                    activity.timestamp.strftime("%Y-%m-%d %H:%M"),
                    activity.platform,
                    activity.concept[:30] if activity.concept else "",
                    activity.query[:40] if activity.query else "",
                    activity.action,
                    "✓" if activity.success else "✗",
                )

            console.print(table)

        if stats:
            # Show statistics
            console.print(f"\n[bold cyan]Statistics (last {days} days)[/bold cyan]\n")

            statistics = db.get_statistics(days=days)

            console.print(f"Total activities: {statistics.get('total_activities', 0)}")
            console.print(f"Successful: {statistics.get('successful_activities', 0)}")
            console.print(f"Active days: {statistics.get('active_days', 0)}")
            console.print(f"Platforms used: {statistics.get('platforms_used', 0)}")
            console.print(f"Unique concepts: {statistics.get('unique_concepts', 0)}")


@cli.command()
@click.option("--format", type=click.Choice(["csv"]), default="csv", help="Export format")
@click.option("--output", type=click.Path(), default="deriva_export.csv", help="Output file")
@click.option("--days", type=int, help="Number of days to export (all if not specified)")
@click.pass_context
def export(ctx, format, output, days):
    """Export activity data."""
    settings: Settings = ctx.obj["settings"]

    db_path = Path(settings.database_url.replace("sqlite:///", ""))

    with Database(db_path) as db:
        output_path = Path(output)
        db.export_to_csv(output_path, days=days)

        console.print(f"\n[green]✓ Exported to {output_path}[/green]\n")


@cli.command()
@click.argument("seed")
@click.pass_context
def add_seed(ctx, seed):
    """Add a seed concept to your interests."""
    settings: Settings = ctx.obj["settings"]

    analyzer = InterestAnalyzer()
    analyzer.add_seed_concept(seed)

    console.print(f"\n[green]✓ Added seed concept: {seed}[/green]\n")


@cli.command()
@click.pass_context
def seeds(ctx):
    """List current seed concepts."""
    analyzer = InterestAnalyzer()
    current_seeds = analyzer.get_seed_concepts(num_seeds=1000)

    console.print("\n[bold cyan]Current Seed Concepts[/bold cyan]\n")

    for i, seed in enumerate(current_seeds, 1):
        console.print(f"{i}. {seed}")

    console.print()


@cli.command()
@click.pass_context
def init(ctx):
    """Initialize Deriva (setup database, create config)."""
    settings: Settings = ctx.obj["settings"]

    console.print("\n[bold cyan]🌊 Initializing Deriva[/bold cyan]\n")

    # Create default config if doesn't exist
    config_path = Path("config/user_config.json")

    if not config_path.exists():
        console.print("Creating default configuration...")
        settings.save_to_file(config_path)
        console.print(f"   ✓ Config saved to {config_path}")

    # Initialize database
    db_path = Path(settings.database_url.replace("sqlite:///", ""))

    console.print("Initializing database...")
    with Database(db_path) as db:
        db.initialize_schema()
        console.print(f"   ✓ Database initialized at {db_path}")

    # Create default seeds
    seeds_path = Path("data/seeds.json")
    if not seeds_path.exists():
        console.print("Creating default seeds...")
        analyzer = InterestAnalyzer(seeds_file=seeds_path)
        default_seeds = [
            "whale communication",
            "animal bioacoustics",
            "machine learning",
        ]
        analyzer.save_seed_concepts(default_seeds)
        console.print(f"   ✓ Seeds saved to {seeds_path}")

    console.print("\n[green]✓ Deriva initialized successfully[/green]")
    console.print("\n[yellow]Next steps:[/yellow]")
    console.print("   1. Edit your seed concepts: deriva seeds")
    console.print("   2. Run a drift session: deriva run --manual")
    console.print("   3. View activity logs: deriva logs --recent\n")


@cli.command()
@click.option("--host", default="127.0.0.1", help="Host to bind to")
@click.option("--port", default=8000, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
@click.pass_context
def web(ctx, host, port, reload):
    """Start the web interface."""
    import uvicorn
    from deriva.web.app import create_app

    console.print(f"\n[bold cyan]🌊 Starting Deriva Web Interface[/bold cyan]\n")
    console.print(f"   URL: [bold]http://{host}:{port}[/bold]\n")
    console.print("   Press CTRL+C to stop\n")

    app = create_app()
    uvicorn.run(app, host=host, port=port, reload=reload)


def main():
    """Main entry point."""
    cli(obj={})


if __name__ == "__main__":
    main()
