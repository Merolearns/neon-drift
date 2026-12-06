"""Firing must match the configured cooldown.

Resetting the fire timer to the full cooldown threw away each
frame's overshoot, so the real interval quantized up to whole
frames: rapid fire managed 120 shots in 10s instead of the ~142
its 0.07s cooldown promises - the powerup was ~16% weaker than
designed. The timer now carries the remainder forward.
"""

import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame

import config
from player import Player


class NoKeys:
    def __getitem__(self, key):
        return False


def _shots_over(player, seconds):
    shots = 0
    for _ in range(int(seconds * 60)):
        if player.has("rapid"):
            player.power_timers["rapid"] = 999  # keep it active
        shots += len(player.update(1 / 60, NoKeys()))
    return shots


def test_rapid_fire_matches_configured_cooldown():
    pygame.init()
    try:
        p = Player(480, 600)
        p.add_powerup("rapid")
        shots = _shots_over(p, 10)
        # 10s at one shot per RAPID_FIRE_CD, first shot immediate
        assert shots >= int(10 / config.RAPID_FIRE_CD)
    finally:
        pygame.quit()


def test_normal_fire_matches_configured_cooldown():
    pygame.init()
    try:
        p = Player(480, 600)
        shots = _shots_over(p, 10)
        assert shots >= int(10 / config.PLAYER_FIRE_CD)
    finally:
        pygame.quit()
