"""Power-up pickups must stay on screen where the player can reach them.

The sideways drift (vel.x up to +-20) used to carry a pickup dropped
near an edge off-screen: at x=975 the closest a player clamped to
WIDTH - PLAYER_RADIUS can get is 29px away, but pickup needs under
28px - so the pickup sat invisible and uncollectible until it expired.
Pickups now bounce off the side walls.
"""

import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame

import config
from powerups import PowerUp


def test_powerup_stays_collectible_at_edges():
    pygame.init()
    try:
        for start_x, vel_x in ((config.WIDTH - 5, 20), (5, -20)):
            p = PowerUp(start_x, 100, kind="spread")
            p.vel.x = vel_x
            # step a full lifetime at 60fps; on every frame the pickup
            # must stay inside the walls and within reach of some
            # player position (the player is clamped to
            # [PLAYER_RADIUS, WIDTH - PLAYER_RADIUS])
            reach = p.radius + config.PLAYER_RADIUS
            for _ in range(int(config.POWERUP_LIFETIME * 60)):
                p.update(1 / 60)
                assert p.radius <= p.pos.x <= config.WIDTH - p.radius
                nearest_player_x = max(
                    config.PLAYER_RADIUS,
                    min(config.WIDTH - config.PLAYER_RADIUS, p.pos.x))
                assert abs(p.pos.x - nearest_player_x) < reach
    finally:
        pygame.quit()
