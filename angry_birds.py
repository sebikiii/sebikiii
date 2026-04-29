"""Minimal Angry Birds game module.

This module provides a tiny, dependency-free simulation with birds, pigs,
obstacles, and a level stepper that can be imported into larger projects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from math import hypot
from typing import List


@dataclass
class Bird:
    """A launched bird projectile."""

    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    radius: float = 0.25
    active: bool = True

    def step(self, dt: float, gravity: float = 9.81) -> None:
        """Advance bird physics by `dt` seconds."""
        if not self.active:
            return
        self.vy -= gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y < 0:
            self.y = 0
            self.active = False


@dataclass
class Pig:
    """A pig target in the level."""

    x: float
    y: float
    radius: float = 0.3
    alive: bool = True


@dataclass
class Obstacle:
    """A circular obstacle that blocks bird movement."""

    x: float
    y: float
    radius: float = 0.35


@dataclass
class Level:
    """Small Angry Birds-inspired game simulation."""

    pigs: List[Pig] = field(default_factory=list)
    obstacles: List[Obstacle] = field(default_factory=list)
    birds: List[Bird] = field(default_factory=list)
    score: int = 0

    def launch_bird(self, speed: float, angle_degrees: float) -> Bird:
        """Create and launch a bird from the origin with speed/angle."""
        from math import cos, radians, sin

        angle = radians(angle_degrees)
        bird = Bird(vx=speed * cos(angle), vy=speed * sin(angle), y=0.5)
        self.birds.append(bird)
        return bird

    def step(self, dt: float = 0.016) -> None:
        """Advance all entities and resolve collisions."""
        for bird in self.birds:
            bird.step(dt)
            if not bird.active:
                continue

            for obstacle in self.obstacles:
                if _overlap(bird.x, bird.y, bird.radius, obstacle.x, obstacle.y, obstacle.radius):
                    bird.active = False
                    break

            if not bird.active:
                continue

            for pig in self.pigs:
                if pig.alive and _overlap(bird.x, bird.y, bird.radius, pig.x, pig.y, pig.radius):
                    pig.alive = False
                    bird.active = False
                    self.score += 100
                    break

    def is_cleared(self) -> bool:
        """Return True when all pigs are defeated."""
        return all(not pig.alive for pig in self.pigs)


def _overlap(x1: float, y1: float, r1: float, x2: float, y2: float, r2: float) -> bool:
    return hypot(x1 - x2, y1 - y2) <= (r1 + r2)
