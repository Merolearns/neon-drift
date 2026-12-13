"""The wave jingle must play once per wave, including the first.

start_game called _next_wave() (which plays the jingle) and then
played it again itself, so wave 1 got the sound twice while every
later wave got it once.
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


def test_wave_jingle_plays_once_at_game_start():
    pygame.init()
    screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
    game = Game(screen)
    plays = []
    game.sounds.wave = lambda: plays.append(1)
    game.start_game()
    assert game.wave == 1
    assert len(plays) == 1
    # and once more for the next wave, not zero or two
    game._next_wave()
    assert len(plays) == 2
    pygame.quit()
