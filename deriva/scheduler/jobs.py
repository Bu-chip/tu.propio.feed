"""
Drift Scheduler

Manages scheduled drift sessions using APScheduler.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
import asyncio

from config.settings import Settings

logger = logging.getLogger(__name__)


class DriftScheduler:
    """
    Manages scheduled drift sessions.

    Uses APScheduler to run drift sessions at configured intervals.
    """

    def __init__(self, settings: Settings):
        """
        Initialize drift scheduler.

        Args:
            settings: Settings object
        """
        self.settings = settings
        self.scheduler = AsyncIOScheduler()

        logger.info("Initialized DriftScheduler")

    def start(self, drift_function) -> None:
        """
        Start the scheduler with the given drift function.

        Args:
            drift_function: Async function to run for each drift session
        """
        # Parse frequency
        frequency = self.settings.schedule.frequency

        if frequency == "manual":
            logger.info("Manual mode - scheduler not started")
            return

        # Add job based on frequency
        if frequency.endswith("h"):
            # Hourly interval
            hours = int(frequency[:-1])
            trigger = IntervalTrigger(hours=hours)

            self.scheduler.add_job(
                drift_function,
                trigger=trigger,
                id="drift_job",
                name="Drift Session",
                max_instances=1,  # Only one instance running at a time
            )

            logger.info(f"Scheduled drift every {hours} hour(s)")

        elif frequency.endswith("d"):
            # Daily at preferred hours
            days = int(frequency[:-1])

            if days == 1 and self.settings.schedule.preferred_hours:
                # Daily at specific hours
                hours = self.settings.schedule.preferred_hours

                # Pick random hour from preferred
                import random
                hour = random.choice(hours)

                # Add randomization (jitter)
                if self.settings.schedule.randomize_time:
                    minute = random.randint(0, self.settings.schedule.max_jitter_minutes)
                else:
                    minute = 0

                trigger = CronTrigger(hour=hour, minute=minute)

                self.scheduler.add_job(
                    drift_function,
                    trigger=trigger,
                    id="drift_job",
                    name="Drift Session",
                    max_instances=1,
                )

                logger.info(f"Scheduled drift daily at {hour:02d}:{minute:02d}")

            else:
                # Multi-day interval
                trigger = IntervalTrigger(days=days)

                self.scheduler.add_job(
                    drift_function,
                    trigger=trigger,
                    id="drift_job",
                    name="Drift Session",
                    max_instances=1,
                )

                logger.info(f"Scheduled drift every {days} day(s)")

        else:
            logger.error(f"Invalid frequency format: {frequency}")
            return

        # Start scheduler
        self.scheduler.start()
        logger.info("Scheduler started")

    def stop(self) -> None:
        """Stop the scheduler."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")

    def run_now(self, drift_function) -> None:
        """
        Run drift session immediately (outside of schedule).

        Args:
            drift_function: Async function to run
        """
        logger.info("Running drift session now (manual trigger)")

        # Run in event loop
        loop = asyncio.get_event_loop()
        loop.run_until_complete(drift_function())

    def get_next_run_time(self) -> Optional[datetime]:
        """
        Get the next scheduled run time.

        Returns:
            Next run time or None
        """
        job = self.scheduler.get_job("drift_job")

        if job:
            return job.next_run_time

        return None
