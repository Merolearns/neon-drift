"""A dead ship must not collect a power-up on the fatal frame.

The collision pass handled enemy bullets before power-ups with no
alive check in between, so a fatal hit and a pickup on the same
frame still granted the pickup - shield charges and a timer bar
showed on the game-over screen.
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
from game import Bullet, Game
from powerups import PowerUp


class FakeKeys:
    def __getitem__(self, _):
        return False


def _fresh_game():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    game = Game(screen)
    game.start_game()
    game.enemies.clear()
    game.bullets.clear()
    game.powerups.clear()
    game.spawn_queue = []
    return game


def test_dead_ship_does_not_collect_powerup():
    game = _fresh_game()
    game.player.lives = 1
    game.player.invuln = 0
    x, y = game.player.pos.x, game.player.pos.y
    game.bullets.append(Bullet(x, y, 0, 0, friendly=False))
    pickup = PowerUp(x, y, kind="shield")
    game.powerups.append(pickup)
    game.update(1 / 60, FakeKeys())
    assert game.state == "gameover"
    assert not pickup.dead
    assert game.player.shield_charges == 0
    assert "shield" not in game.player.power_timers
    pygame.quit()


def test_living_ship_still_collects_powerup():
    game = _fresh_game()
    game.player.lives = 3
    game.player.invuln = 0
    pickup = PowerUp(game.player.pos.x, game.player.pos.y, kind="shield")
    game.powerups.append(pickup)
    game.update(1 / 60, FakeKeys())
    assert pickup.dead
    assert game.player.shield_charges == config.SHIELD_CHARGES
    pygame.quit()
