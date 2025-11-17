"""
YouTube Injector

Automates YouTube browsing with human-like behavior to inject drift queries.
"""

import logging
import random
from typing import List, Optional
from urllib.parse import quote_plus

from deriva.injectors.base import BaseInjector
from deriva.core.query_generator import SearchQuery

logger = logging.getLogger(__name__)


class YouTubeInjector(BaseInjector):
    """
    YouTube-specific injector.

    Searches queries, watches videos, simulates human interaction.
    """

    def __init__(
        self,
        headless: bool = False,
        user_data_dir: Optional[str] = None,
        videos_per_query: int = 2,
        min_watch_time: int = 12,
        max_watch_time: int = 75,
        scroll_intensity: tuple = (3, 5),
        click_related_probability: float = 0.6,
        **kwargs,
    ):
        """
        Initialize YouTube injector.

        Args:
            headless: Run browser in headless mode
            user_data_dir: Browser user data directory
            videos_per_query: Number of videos to watch per query
            min_watch_time: Minimum watch time in seconds
            max_watch_time: Maximum watch time in seconds
            scroll_intensity: (min, max) number of scrolls
            click_related_probability: Probability of clicking related videos
        """
        super().__init__(headless, user_data_dir, **kwargs)

        self.videos_per_query = videos_per_query
        self.min_watch_time = min_watch_time
        self.max_watch_time = max_watch_time
        self.scroll_intensity = scroll_intensity
        self.click_related_probability = click_related_probability

        logger.info(
            f"Initialized YouTubeInjector: "
            f"videos_per_query={videos_per_query}, "
            f"watch_time={min_watch_time}-{max_watch_time}s"
        )

    async def inject(self, queries: List[SearchQuery]) -> dict:
        """
        Inject queries into YouTube.

        Args:
            queries: List of SearchQuery objects

        Returns:
            Dict with stats (queries_processed, videos_watched, etc.)
        """
        stats = {
            "queries_processed": 0,
            "videos_watched": 0,
            "total_watch_time": 0,
            "errors": 0,
        }

        logger.info(f"Starting YouTube injection with {len(queries)} queries")

        for i, query in enumerate(queries):
            logger.info(f"Processing query {i+1}/{len(queries)}: {query.text}")

            try:
                success = await self._process_single_query(query)

                if success:
                    stats["queries_processed"] += 1
                else:
                    stats["errors"] += 1

            except Exception as e:
                logger.error(f"Error processing query '{query.text}': {e}")
                stats["errors"] += 1

            # Pause between queries (unless last one)
            if i < len(queries) - 1:
                await self.random_pause_between_queries()

        logger.info(f"YouTube injection complete: {stats}")

        return stats

    async def _process_single_query(self, query: SearchQuery) -> bool:
        """
        Process a single YouTube query.

        1. Navigate to search results
        2. Scroll through results
        3. Select and watch videos
        4. Optionally click related videos

        Args:
            query: SearchQuery object

        Returns:
            True if successful
        """
        try:
            # Navigate to search results
            search_url = f"https://www.youtube.com/results?search_query={quote_plus(query.text)}"
            logger.debug(f"Navigating to: {search_url}")

            await self.page.goto(search_url, wait_until="networkidle")

            # Wait for results to load
            await self.page.wait_for_selector("ytd-video-renderer", timeout=10000)

            # Human pause (scanning results)
            await self.behavior.human_pause(2.0, 4.0)

            # Scroll through results
            scroll_count = random.randint(*self.scroll_intensity)
            await self.behavior.human_scroll(self.page, direction="down", intensity=scroll_count)

            # Watch videos
            for video_num in range(self.videos_per_query):
                logger.debug(f"Watching video {video_num + 1}/{self.videos_per_query}")

                success = await self._watch_video()

                if not success:
                    logger.warning(f"Failed to watch video {video_num + 1}")
                    continue

                # Decide whether to click related video or go back
                if video_num < self.videos_per_query - 1:
                    if self.behavior.should_perform_action(self.click_related_probability):
                        logger.debug("Clicking related video")
                        await self._click_related_video()
                    else:
                        logger.debug("Going back to search results")
                        await self.page.go_back()
                        await self.page.wait_for_load_state("networkidle")
                        await self.behavior.human_pause(1.0, 2.0)

            return True

        except Exception as e:
            logger.error(f"Error in _process_single_query: {e}")
            return False

    async def _watch_video(self) -> bool:
        """
        Select and watch a video from search results.

        Returns:
            True if successful
        """
        try:
            # Get all video links
            video_links = await self.page.query_selector_all("ytd-video-renderer a#video-title")

            if not video_links:
                logger.warning("No video links found")
                return False

            # Select video (bias toward top results)
            max_index = min(len(video_links), 10)  # Only consider top 10
            video_index = self.behavior.random_index(max_index, bias_toward_top=True)

            logger.debug(f"Selecting video at index {video_index}/{len(video_links)}")

            # Click video
            video_link = video_links[video_index]
            await video_link.click()

            # Wait for video page to load
            await self.page.wait_for_load_state("networkidle")
            await self.behavior.human_pause(2.0, 4.0)

            # Wait for video player
            await self.page.wait_for_selector("video", timeout=10000)

            # Generate random watch time
            watch_time = self.behavior.random_watch_time(
                self.min_watch_time,
                self.max_watch_time
            )

            logger.debug(f"Watching for {watch_time} seconds")

            # Watch video (with occasional actions)
            elapsed = 0
            while elapsed < watch_time:
                # Random actions during watching
                action_roll = random.random()

                if action_roll < 0.05:  # 5% chance: pause briefly
                    logger.debug("Pausing video briefly")
                    await self.page.keyboard.press("k")  # Pause/play
                    await self.behavior.human_pause(1.0, 3.0)
                    await self.page.keyboard.press("k")  # Resume

                elif action_roll < 0.15:  # 10% chance: skip ahead
                    logger.debug("Skipping ahead")
                    await self.page.keyboard.press("l")  # Skip 10s forward

                elif action_roll < 0.20:  # 5% chance: scroll comments
                    logger.debug("Scrolling comments")
                    await self.behavior.human_scroll(self.page, direction="down", intensity=2)

                # Wait a bit
                chunk = min(5, watch_time - elapsed)
                await self.behavior.human_pause(chunk, chunk)
                elapsed += chunk

            logger.debug(f"Finished watching ({elapsed}s)")

            return True

        except Exception as e:
            logger.error(f"Error in _watch_video: {e}")
            return False

    async def _click_related_video(self) -> bool:
        """
        Click a related video from the sidebar.

        Returns:
            True if successful
        """
        try:
            # Scroll to related videos section
            await self.behavior.human_scroll(self.page, direction="down", intensity=2)

            # Get related video links
            related_links = await self.page.query_selector_all(
                "ytd-compact-video-renderer a#thumbnail, ytd-watch-next-secondary-results-renderer a#thumbnail"
            )

            if not related_links:
                logger.warning("No related videos found")
                return False

            # Select random related video (slight bias toward top)
            max_index = min(len(related_links), 5)
            related_index = self.behavior.random_index(max_index, bias_toward_top=True)

            logger.debug(f"Clicking related video at index {related_index}")

            # Click
            await related_links[related_index].click()

            # Wait for new page
            await self.page.wait_for_load_state("networkidle")
            await self.behavior.human_pause(1.0, 2.0)

            return True

        except Exception as e:
            logger.error(f"Error in _click_related_video: {e}")
            return False

    async def _scroll_to_comments(self) -> None:
        """Scroll down to comments section."""
        try:
            # Scroll to comments
            comments_selector = "ytd-comments#comments"
            await self.page.wait_for_selector(comments_selector, timeout=5000)

            comments_element = await self.page.query_selector(comments_selector)
            if comments_element:
                await comments_element.scroll_into_view_if_needed()
                await self.behavior.human_pause(1.0, 2.0)

        except Exception as e:
            logger.debug(f"Could not scroll to comments: {e}")
