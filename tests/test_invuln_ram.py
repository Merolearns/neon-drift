"""An invulnerable ship must not clear ramming enemies for free.

The ram path marked the enemy dead before asking the player to take
the hit, and hit() returns None while invulnerable - so during the
mercy window after a hit the ship could plow through a whole wave,
deleting every enemy it touched at no cost.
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
from enemies import make_enemy
from game import Game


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


def _ram(game):
    enemy = make_enemy("drifter", game.player.pos.x, game.player.pos.y, 1)
    game.enemies = [enemy]
    game._collisions()
    return enemy


def test_invulnerable_ram_leaves_enemy_alive():
    game = _fresh_game()
    game.player.invuln = 5.0
    lives = game.player.lives
    enemy = _ram(game)
    assert not enemy.dead
    assert game.player.lives == lives
    assert game.state == "playing"
    pygame.quit()


def test_vulnerable_ram_still_costs_a_life_and_kills_enemy():
    game = _fresh_game()
    game.player.invuln = 0
    lives = game.player.lives
    enemy = _ram(game)
    assert enemy.dead
    assert game.player.lives == lives - 1
    pygame.quit()
