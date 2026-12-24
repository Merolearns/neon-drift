"""An invulnerable ship must not eat enemy bullets for free.

The bullet path marked the bullet dead before resolving damage, and
hit() returns None while invulnerable - so during the mercy window
after a hit the ship vacuumed up every bullet that touched it. The
ram path already had this guard; the bullet path now matches it.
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


def _fresh_game():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    game = Game(screen)
    game.start_game()
    game.enemies = []
    game.bullets = []
    game.powerups = []
    game.spawn_queue = []
    return game


def _shoot(game):
    bullet = Bullet(game.player.pos.x, game.player.pos.y, 0, 260,
                    friendly=False)
    game.bullets = [bullet]
    game._collisions()
    return bullet


def test_invulnerable_player_does_not_consume_enemy_bullet():
    game = _fresh_game()
    game.player.invuln = 5.0
    lives = game.player.lives
    bullet = _shoot(game)
    assert not bullet.dead
    assert game.player.lives == lives
    assert game.state == "playing"
    pygame.quit()


def test_vulnerable_player_still_loses_life_and_bullet():
    game = _fresh_game()
    game.player.invuln = 0
    lives = game.player.lives
    bullet = _shoot(game)
    assert bullet.dead
    assert game.player.lives == lives - 1
    pygame.quit()
