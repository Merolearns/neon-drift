"""Pause must freeze the world, banner included.

update() ran the starfield, particles, banner timer and shake decay
before the state check, so pausing as a wave started let the "WAVE N"
banner expire behind the pause overlay - resume and it was never seen.
"""

import os
import sys
import tempfile

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["NEON_DRIFT_DB"] = os.path.join(tempfile.mkdtemp(), "scores.db")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame

import config
from game import Game


class FakeKeys:
    def __getitem__(self, _):
        return False


def test_pause_freezes_banner_shake_and_starfield():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    game = Game(screen)
    game.start_game()
    game.shake = config.SHAKE_MAX
    banner_t = game.banner_t
    star_ys = [s["y"] for s in game.starfield.stars]
    assert banner_t > 0

    game.state = "paused"
    for _ in range(180):  # 3 seconds paused
        game.update(1 / 60, FakeKeys())
    assert game.banner_t == banner_t
    assert game.shake == config.SHAKE_MAX
    assert [s["y"] for s in game.starfield.stars] == star_ys

    # control: ambient animation still runs outside pause
    game.state = "menu"
    game.update(1 / 60, FakeKeys())
    assert [s["y"] for s in game.starfield.stars] != star_ys
    pygame.quit()
