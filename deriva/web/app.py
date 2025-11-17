"""
Deriva Web Application

FastAPI-based web interface for controlling Deriva.
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from config.settings import get_settings, Settings
from deriva.core.semantic_drift import SemanticDriftEngine
from deriva.core.query_generator import QueryGenerator
from deriva.core.interest_analyzer import InterestAnalyzer
from deriva.injectors.youtube import YouTubeInjector
from deriva.storage.database import Database, ActivityLog
from deriva.scheduler.jobs import DriftScheduler

logger = logging.getLogger(__name__)


# Pydantic models for API
class DriftSessionRequest(BaseModel):
    chaos_level: Optional[float] = None
    seeds: Optional[list[str]] = None
    concepts_per_session: Optional[int] = None


class SeedConceptRequest(BaseModel):
    seed: str


class ConfigUpdateRequest(BaseModel):
    chaos_level: Optional[float] = None
    drift_distance: Optional[list[int]] = None
    concepts_per_session: Optional[int] = None
    youtube_enabled: Optional[bool] = None
    videos_per_query: Optional[int] = None
    schedule_frequency: Optional[str] = None


# Global state
class AppState:
    """Global application state."""
    def __init__(self):
        self.settings: Settings = get_settings()
        self.current_session: Optional[dict] = None
        self.is_running: bool = False
        self.websocket_clients: list[WebSocket] = []
        self.scheduler: Optional[DriftScheduler] = None


app_state = AppState()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""

    app = FastAPI(
        title="Deriva",
        description="Break your algorithmic filter bubble through semantic drift",
        version="0.1.0",
    )

    # Setup paths
    web_dir = Path(__file__).parent
    static_dir = web_dir / "static"
    templates_dir = web_dir / "templates"

    # Mount static files
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    # Setup templates
    templates = Jinja2Templates(directory=str(templates_dir))

    # ============================================================================
    # HTML Routes
    # ============================================================================

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        """Main dashboard page."""
        return templates.TemplateResponse("index.html", {"request": request})

    @app.get("/config", response_class=HTMLResponse)
    async def config_page(request: Request):
        """Configuration page."""
        return templates.TemplateResponse("config.html", {"request": request})

    @app.get("/logs", response_class=HTMLResponse)
    async def logs_page(request: Request):
        """Logs and activity page."""
        return templates.TemplateResponse("logs.html", {"request": request})

    @app.get("/visualization", response_class=HTMLResponse)
    async def visualization_page(request: Request):
        """Drift visualization page."""
        return templates.TemplateResponse("visualization.html", {"request": request})

    # ============================================================================
    # API Routes - Status
    # ============================================================================

    @app.get("/api/status")
    async def get_status():
        """Get current Deriva status."""
        db_path = Path(app_state.settings.database_url.replace("sqlite:///", ""))

        # Get statistics
        stats = {}
        with Database(db_path) as db:
            stats = db.get_statistics(days=7)

        # Get next run time
        next_run = None
        if app_state.scheduler:
            next_run_time = app_state.scheduler.get_next_run_time()
            if next_run_time:
                next_run = next_run_time.isoformat()

        return {
            "is_running": app_state.is_running,
            "current_session": app_state.current_session,
            "settings": {
                "chaos_level": app_state.settings.drift.chaos_level,
                "drift_distance": app_state.settings.drift.drift_distance,
                "concepts_per_session": app_state.settings.drift.concepts_per_session,
                "youtube_enabled": app_state.settings.platforms.youtube.enabled,
                "schedule_frequency": app_state.settings.schedule.frequency,
            },
            "statistics": stats,
            "next_run": next_run,
        }

    # ============================================================================
    # API Routes - Drift Sessions
    # ============================================================================

    @app.post("/api/drift/start")
    async def start_drift_session(request: DriftSessionRequest):
        """Start a drift session."""
        if app_state.is_running:
            raise HTTPException(status_code=400, detail="Session already running")

        # Create task to run drift
        asyncio.create_task(run_drift_session_async(request))

        return {"status": "started", "message": "Drift session started"}

    @app.post("/api/drift/stop")
    async def stop_drift_session():
        """Stop current drift session."""
        if not app_state.is_running:
            raise HTTPException(status_code=400, detail="No session running")

        app_state.is_running = False
        app_state.current_session = None

        return {"status": "stopped", "message": "Drift session stopped"}

    # ============================================================================
    # API Routes - Seeds
    # ============================================================================

    @app.get("/api/seeds")
    async def get_seeds():
        """Get current seed concepts."""
        analyzer = InterestAnalyzer()
        seeds = analyzer.get_seed_concepts(num_seeds=1000)
        return {"seeds": seeds}

    @app.post("/api/seeds")
    async def add_seed(request: SeedConceptRequest):
        """Add a seed concept."""
        analyzer = InterestAnalyzer()
        analyzer.add_seed_concept(request.seed)

        await broadcast_message({
            "type": "seed_added",
            "seed": request.seed,
        })

        return {"status": "added", "seed": request.seed}

    @app.delete("/api/seeds/{seed}")
    async def remove_seed(seed: str):
        """Remove a seed concept."""
        analyzer = InterestAnalyzer()
        analyzer.remove_seed_concept(seed)

        await broadcast_message({
            "type": "seed_removed",
            "seed": seed,
        })

        return {"status": "removed", "seed": seed}

    # ============================================================================
    # API Routes - Configuration
    # ============================================================================

    @app.get("/api/config")
    async def get_config():
        """Get current configuration."""
        return {
            "drift": {
                "chaos_level": app_state.settings.drift.chaos_level,
                "drift_distance": app_state.settings.drift.drift_distance,
                "concepts_per_session": app_state.settings.drift.concepts_per_session,
                "queries_per_concept": app_state.settings.drift.queries_per_concept,
            },
            "platforms": {
                "youtube": {
                    "enabled": app_state.settings.platforms.youtube.enabled,
                    "videos_per_query": app_state.settings.platforms.youtube.videos_per_query,
                    "min_watch_time": app_state.settings.platforms.youtube.min_watch_time,
                    "max_watch_time": app_state.settings.platforms.youtube.max_watch_time,
                },
            },
            "schedule": {
                "frequency": app_state.settings.schedule.frequency,
                "preferred_hours": app_state.settings.schedule.preferred_hours,
            },
        }

    @app.post("/api/config")
    async def update_config(request: ConfigUpdateRequest):
        """Update configuration."""
        if request.chaos_level is not None:
            app_state.settings.drift.chaos_level = request.chaos_level

        if request.drift_distance is not None:
            app_state.settings.drift.drift_distance = request.drift_distance

        if request.concepts_per_session is not None:
            app_state.settings.drift.concepts_per_session = request.concepts_per_session

        if request.youtube_enabled is not None:
            app_state.settings.platforms.youtube.enabled = request.youtube_enabled

        if request.videos_per_query is not None:
            app_state.settings.platforms.youtube.videos_per_query = request.videos_per_query

        if request.schedule_frequency is not None:
            app_state.settings.schedule.frequency = request.schedule_frequency

        # Save to file
        config_path = Path("config/user_config.json")
        app_state.settings.save_to_file(config_path)

        await broadcast_message({
            "type": "config_updated",
        })

        return {"status": "updated", "message": "Configuration saved"}

    # ============================================================================
    # API Routes - Logs
    # ============================================================================

    @app.get("/api/logs/recent")
    async def get_recent_logs(limit: int = 50):
        """Get recent activity logs."""
        db_path = Path(app_state.settings.database_url.replace("sqlite:///", ""))

        with Database(db_path) as db:
            activities = db.get_recent_activities(limit=limit)

            return {
                "logs": [
                    {
                        "id": a.id,
                        "timestamp": a.timestamp.isoformat(),
                        "platform": a.platform,
                        "query": a.query,
                        "concept": a.concept,
                        "action": a.action,
                        "success": a.success,
                    }
                    for a in activities
                ]
            }

    @app.get("/api/logs/stats")
    async def get_statistics(days: int = 7):
        """Get statistics."""
        db_path = Path(app_state.settings.database_url.replace("sqlite:///", ""))

        with Database(db_path) as db:
            stats = db.get_statistics(days=days)
            return stats

    # ============================================================================
    # WebSocket for Real-time Updates
    # ============================================================================

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        """WebSocket endpoint for real-time updates."""
        await websocket.accept()
        app_state.websocket_clients.append(websocket)

        try:
            while True:
                # Keep connection alive
                data = await websocket.receive_text()
                # Echo back for ping/pong
                await websocket.send_json({"type": "pong"})
        except WebSocketDisconnect:
            app_state.websocket_clients.remove(websocket)

    # ============================================================================
    # Helper Functions
    # ============================================================================

    async def broadcast_message(message: dict):
        """Broadcast message to all connected WebSocket clients."""
        disconnected = []
        for client in app_state.websocket_clients:
            try:
                await client.send_json(message)
            except:
                disconnected.append(client)

        # Remove disconnected clients
        for client in disconnected:
            app_state.websocket_clients.remove(client)

    async def run_drift_session_async(request: DriftSessionRequest):
        """Run drift session in background."""
        app_state.is_running = True
        app_state.current_session = {
            "start_time": datetime.now().isoformat(),
            "status": "running",
        }

        await broadcast_message({
            "type": "session_started",
            "session": app_state.current_session,
        })

        try:
            # Override settings if provided
            settings = app_state.settings
            if request.chaos_level is not None:
                settings.drift.chaos_level = request.chaos_level

            # Get seeds
            if request.seeds:
                seed_concepts = request.seeds
            else:
                analyzer = InterestAnalyzer()
                seed_concepts = analyzer.get_seed_concepts(num_seeds=3)

            await broadcast_message({
                "type": "session_update",
                "message": f"Using seeds: {', '.join(seed_concepts)}",
            })

            # Perform drift
            drift_engine = SemanticDriftEngine(
                chaos_level=settings.drift.chaos_level,
                drift_distance=tuple(settings.drift.drift_distance),
            )

            await broadcast_message({
                "type": "session_update",
                "message": "Performing semantic drift...",
            })

            drifted_concepts = drift_engine.drift(
                seed_concepts=seed_concepts,
                num_concepts=settings.drift.concepts_per_session,
            )

            concept_titles = [c.title for c in drifted_concepts]

            await broadcast_message({
                "type": "session_update",
                "message": f"Found concepts: {', '.join(concept_titles)}",
                "concepts": concept_titles,
            })

            # Generate queries
            query_gen = QueryGenerator(
                queries_per_concept=settings.drift.queries_per_concept,
            )

            queries = query_gen.generate_queries(concept_titles, platform="youtube")

            await broadcast_message({
                "type": "session_update",
                "message": f"Generated {len(queries)} queries",
            })

            # Inject into YouTube
            if settings.platforms.youtube.enabled:
                await broadcast_message({
                    "type": "session_update",
                    "message": "Starting YouTube injection...",
                })

                async with YouTubeInjector(
                    headless=settings.headless,
                    videos_per_query=settings.platforms.youtube.videos_per_query,
                    min_watch_time=settings.platforms.youtube.min_watch_time,
                    max_watch_time=settings.platforms.youtube.max_watch_time,
                ) as injector:
                    stats = await injector.inject(queries)

                    await broadcast_message({
                        "type": "session_update",
                        "message": f"YouTube injection complete. Queries: {stats['queries_processed']}, Videos: {stats['videos_watched']}",
                        "stats": stats,
                    })

                    # Log to database
                    db_path = Path(settings.database_url.replace("sqlite:///", ""))
                    with Database(db_path) as db:
                        for query in queries:
                            db.log_activity(ActivityLog(
                                platform="youtube",
                                query=query.text,
                                concept=query.concept,
                                action="search",
                                success=True,
                            ))

                        db.log_drift_session(
                            seed_concepts=seed_concepts,
                            drifted_concepts=concept_titles,
                            chaos_level=settings.drift.chaos_level,
                            drift_distance=tuple(settings.drift.drift_distance),
                            num_queries=stats['queries_processed'],
                            duration_seconds=0,  # TODO: Calculate
                            success=stats['errors'] == 0,
                        )

            app_state.current_session["status"] = "completed"
            await broadcast_message({
                "type": "session_completed",
                "session": app_state.current_session,
            })

        except Exception as e:
            logger.error(f"Error in drift session: {e}")
            app_state.current_session["status"] = "error"
            app_state.current_session["error"] = str(e)

            await broadcast_message({
                "type": "session_error",
                "error": str(e),
            })

        finally:
            app_state.is_running = False

    return app


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=8000)
