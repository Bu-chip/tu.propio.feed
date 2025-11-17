"""
Base Injector Class

Abstract base class for platform-specific injectors.
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from deriva.simulation.human_behavior import HumanBehaviorSimulator
from deriva.core.query_generator import SearchQuery

logger = logging.getLogger(__name__)


class BaseInjector(ABC):
    """
    Abstract base class for platform injectors.

    Each platform (YouTube, Reddit, Google, Instagram) implements this interface.
    """

    def __init__(
        self,
        headless: bool = False,
        user_data_dir: Optional[str] = None,
        behavior_simulator: Optional[HumanBehaviorSimulator] = None,
    ):
        """
        Initialize base injector.

        Args:
            headless: Whether to run browser in headless mode (False = visible)
            user_data_dir: Path to browser user data directory (for persistent sessions)
            behavior_simulator: HumanBehaviorSimulator instance
        """
        self.headless = headless
        self.user_data_dir = user_data_dir
        self.behavior = behavior_simulator or HumanBehaviorSimulator()

        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

        logger.info(f"Initialized {self.__class__.__name__}: headless={headless}")

    async def __aenter__(self):
        """Async context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.stop()

    async def start(self) -> None:
        """Start browser and create page."""
        logger.info("Starting browser...")

        self.playwright = await async_playwright().start()

        # Launch browser
        launch_args = {
            "headless": self.headless,
            "args": [
                "--disable-blink-features=AutomationControlled",  # Hide automation
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        }

        self.browser = await self.playwright.chromium.launch(**launch_args)

        # Create context
        context_args = {
            "viewport": {"width": 1920, "height": 1080},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }

        if self.user_data_dir:
            context_args["storage_state"] = self.user_data_dir

        self.context = await self.browser.new_context(**context_args)

        # Hide webdriver property
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        # Create page
        self.page = await self.context.new_page()

        logger.info("Browser started successfully")

    async def stop(self) -> None:
        """Stop browser and cleanup."""
        logger.info("Stopping browser...")

        if self.page:
            await self.page.close()

        if self.context:
            await self.context.close()

        if self.browser:
            await self.browser.close()

        if self.playwright:
            await self.playwright.stop()

        logger.info("Browser stopped")

    @abstractmethod
    async def inject(self, queries: List[SearchQuery]) -> dict:
        """
        Inject queries into the platform.

        Args:
            queries: List of SearchQuery objects

        Returns:
            Dictionary with injection results/stats
        """
        pass

    @abstractmethod
    async def _process_single_query(self, query: SearchQuery) -> bool:
        """
        Process a single query.

        Args:
            query: SearchQuery object

        Returns:
            True if successful, False otherwise
        """
        pass

    async def random_pause_between_queries(self) -> None:
        """Pause between queries to appear more human."""
        await self.behavior.human_pause(5.0, 15.0)
