"""
Human Behavior Simulation

Simulates realistic human behavior for browser automation:
- Non-linear mouse movements (Bezier curves)
- Variable timing with jitter
- Natural scrolling patterns
- Realistic click patterns
"""

import random
import asyncio
import logging
import math
from typing import Tuple, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MousePoint:
    """A point in mouse movement trajectory."""
    x: float
    y: float
    timestamp: float = 0.0


class HumanBehaviorSimulator:
    """
    Simulates human-like behavior for browser automation.

    Critical for avoiding bot detection.
    """

    def __init__(
        self,
        jitter: float = 0.2,
        mouse_speed_range: Tuple[float, float] = (0.5, 1.5),
        pause_range: Tuple[float, float] = (2.0, 6.0),
    ):
        """
        Initialize behavior simulator.

        Args:
            jitter: Amount of randomness/noise (0.0-1.0)
            mouse_speed_range: Min/max mouse speed multiplier
            pause_range: Min/max pause duration in seconds
        """
        self.jitter = jitter
        self.mouse_speed_range = mouse_speed_range
        self.pause_range = pause_range

        logger.info(f"Initialized HumanBehaviorSimulator: jitter={jitter}")

    async def human_pause(
        self,
        min_seconds: Optional[float] = None,
        max_seconds: Optional[float] = None,
    ) -> None:
        """
        Pause for a human-like random duration.

        Args:
            min_seconds: Minimum pause duration (uses default if None)
            max_seconds: Maximum pause duration (uses default if None)
        """
        min_s = min_seconds or self.pause_range[0]
        max_s = max_seconds or self.pause_range[1]

        # Add jitter
        duration = random.uniform(min_s, max_s)
        duration *= random.uniform(1.0 - self.jitter, 1.0 + self.jitter)

        logger.debug(f"Human pause: {duration:.2f}s")
        await asyncio.sleep(duration)

    def generate_bezier_curve(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        num_points: int = 20,
    ) -> List[MousePoint]:
        """
        Generate a Bezier curve for mouse movement.

        Creates natural, non-linear mouse trajectories.

        Args:
            start: Starting (x, y) coordinates
            end: Ending (x, y) coordinates
            num_points: Number of points in the curve

        Returns:
            List of MousePoint objects
        """
        x0, y0 = start
        x3, y3 = end

        # Generate random control points for cubic Bezier
        # Control points create the curve's shape
        distance = math.sqrt((x3 - x0) ** 2 + (y3 - y0) ** 2)

        # Control points offset perpendicular to the direct line
        angle = math.atan2(y3 - y0, x3 - x0)
        perpendicular = angle + math.pi / 2

        # Random offset distance (proportional to movement distance)
        offset1 = random.uniform(-distance * 0.2, distance * 0.2)
        offset2 = random.uniform(-distance * 0.2, distance * 0.2)

        # First control point (1/3 along the path)
        x1 = x0 + (x3 - x0) / 3 + offset1 * math.cos(perpendicular)
        y1 = y0 + (y3 - y0) / 3 + offset1 * math.sin(perpendicular)

        # Second control point (2/3 along the path)
        x2 = x0 + 2 * (x3 - x0) / 3 + offset2 * math.cos(perpendicular)
        y2 = y0 + 2 * (y3 - y0) / 3 + offset2 * math.sin(perpendicular)

        # Generate points along the curve
        points = []
        for i in range(num_points + 1):
            t = i / num_points

            # Cubic Bezier formula: B(t) = (1-t)³P0 + 3(1-t)²tP1 + 3(1-t)t²P2 + t³P3
            x = (
                (1 - t) ** 3 * x0
                + 3 * (1 - t) ** 2 * t * x1
                + 3 * (1 - t) * t ** 2 * x2
                + t ** 3 * x3
            )
            y = (
                (1 - t) ** 3 * y0
                + 3 * (1 - t) ** 2 * t * y1
                + 3 * (1 - t) * t ** 2 * y2
                + t ** 3 * y3
            )

            # Add micro-jitter
            if i > 0 and i < num_points:  # Not first or last point
                x += random.uniform(-2, 2) * self.jitter
                y += random.uniform(-2, 2) * self.jitter

            points.append(MousePoint(x=x, y=y))

        return points

    async def move_mouse_human_like(
        self,
        page,  # Playwright page object
        target_x: float,
        target_y: float,
    ) -> None:
        """
        Move mouse to target coordinates with human-like movement.

        Args:
            page: Playwright page object
            target_x: Target X coordinate
            target_y: Target Y coordinate
        """
        # Get current mouse position (approximate - start from center if unknown)
        # Note: Playwright doesn't expose current mouse position, so we track it
        # For MVP, we'll just move directly but along a curve

        # Add random offset to target (humans don't click exact center)
        offset_x = random.uniform(-5, 5)
        offset_y = random.uniform(-5, 5)
        final_x = target_x + offset_x
        final_y = target_y + offset_y

        # For simplicity in MVP, use Playwright's built-in move
        # In production, you'd move along the Bezier curve
        await page.mouse.move(final_x, final_y)

        # Small pause before click (micro-adjustment time)
        await asyncio.sleep(random.uniform(0.1, 0.3) * (1 + self.jitter))

    async def human_scroll(
        self,
        page,  # Playwright page object
        direction: str = "down",
        intensity: int = 3,
    ) -> None:
        """
        Scroll page with human-like behavior.

        Args:
            page: Playwright page object
            direction: "down" or "up"
            intensity: Number of scroll actions (1-10)
        """
        delta_y = 100 if direction == "down" else -100

        for i in range(intensity):
            # Variable scroll distance
            scroll_amount = delta_y * random.uniform(0.7, 1.3)

            # Scroll
            await page.mouse.wheel(0, scroll_amount)

            # Pause during scrolling (humans don't scroll at constant speed)
            if i < intensity - 1:  # Not the last scroll
                pause = random.uniform(0.3, 0.8) * (1 + self.jitter)
                await asyncio.sleep(pause)

        # Pause after scrolling (reading time)
        await self.human_pause(1.0, 3.0)

    async def human_type(
        self,
        page,  # Playwright page object
        text: str,
        typing_speed_range: Tuple[float, float] = (0.1, 0.3),
    ) -> None:
        """
        Type text with human-like speed variation.

        Args:
            page: Playwright page object
            text: Text to type
            typing_speed_range: Min/max delay between keystrokes
        """
        for char in text:
            await page.keyboard.type(char)

            # Variable typing speed
            delay = random.uniform(*typing_speed_range) * (1 + self.jitter)
            await asyncio.sleep(delay)

    def should_perform_action(self, probability: float) -> bool:
        """
        Decide whether to perform an action based on probability.

        Args:
            probability: Probability of action (0.0-1.0)

        Returns:
            True if action should be performed
        """
        return random.random() < probability

    def random_watch_time(self, min_seconds: int, max_seconds: int) -> int:
        """
        Generate random watch time for videos.

        Uses a distribution that favors shorter times (more realistic).

        Args:
            min_seconds: Minimum watch time
            max_seconds: Maximum watch time

        Returns:
            Watch time in seconds
        """
        # Use exponential distribution to favor shorter times
        # Most people don't watch full videos
        mean = (min_seconds + max_seconds) / 3  # Skew toward lower end

        time = random.expovariate(1 / mean)
        time = max(min_seconds, min(max_seconds, time))

        return int(time)

    def random_index(self, max_index: int, bias_toward_top: bool = True) -> int:
        """
        Select a random index with optional bias toward lower indices.

        Args:
            max_index: Maximum index (exclusive)
            bias_toward_top: Whether to bias toward index 0

        Returns:
            Selected index
        """
        if not bias_toward_top:
            return random.randint(0, max_index - 1)

        # Use triangular distribution to bias toward 0
        # More likely to click top results (realistic behavior)
        return int(random.triangular(0, max_index - 1, 0))

    async def random_micro_pause(self) -> None:
        """Very short pause (micro-adjustment, reading, thinking)."""
        await asyncio.sleep(random.uniform(0.2, 0.8) * (1 + self.jitter))

    async def reading_pause(self, content_length: int = 1000) -> None:
        """
        Pause proportional to content length (simulating reading).

        Args:
            content_length: Length of content in characters
        """
        # Average reading speed: ~250 words/min = ~1250 chars/min = ~21 chars/sec
        # Add randomness
        reading_time = content_length / random.uniform(15, 30)

        # Cap at reasonable max
        reading_time = min(reading_time, 30)

        await asyncio.sleep(reading_time * (1 + self.jitter))

    def log_action(self, action: str, details: str = "") -> None:
        """
        Log a simulated action.

        Args:
            action: Action type
            details: Additional details
        """
        logger.debug(f"[HUMAN ACTION] {action}: {details}")
