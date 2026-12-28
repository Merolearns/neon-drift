"""SQLite high-score table. Top 10, name + score + wave reached."""

import os
import sqlite3

import config


class ScoreDB:
    def __init__(self, path=None):
        self.path = path or config.db_path()
        # the default path's folder is made by config.db_path, but a
        # NEON_DRIFT_DB override (or a custom path) can point somewhere
        # new - sqlite won't create missing folders, it just fails
        parent = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(parent, exist_ok=True)
        try:
            self._init()
        except sqlite3.DatabaseError:
            # a corrupted/truncated db (crash mid-write, disk hiccup)
            # bricked every launch - the game builds ScoreDB before the
            # menu. Move the bad file aside and start fresh instead;
            # the old scores are gone, but the game runs.
            os.replace(self.path, self.path + ".corrupt")
            self._init()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _init(self):
        with self._connect() as con:
            con.execute(
                """CREATE TABLE IF NOT EXISTS scores (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT NOT NULL,
                       score INTEGER NOT NULL,
                       wave INTEGER NOT NULL,
                       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                   )"""
            )

    def add_score(self, name, score, wave):
        name = (name or "ACE").strip()[: config.MAX_NAME_LEN] or "ACE"
        with self._connect() as con:
            con.execute(
                "INSERT INTO scores (name, score, wave) VALUES (?, ?, ?)",
                (name.upper(), int(score), int(wave)),
            )
            # the table is only ever read as a top-10, so drop anything
            # below it - otherwise it grows by a row per game forever
            con.execute(
                "DELETE FROM scores WHERE id NOT IN "
                "(SELECT id FROM scores ORDER BY score DESC, "
                "created_at ASC LIMIT ?)",
                (config.SCORE_TABLE_SIZE,),
            )

    def top(self, limit=config.SCORE_TABLE_SIZE):
        with self._connect() as con:
            rows = con.execute(
                "SELECT name, score, wave FROM scores "
                "ORDER BY score DESC, created_at ASC LIMIT ?",
                (limit,),
            ).fetchall()
        return rows

    def qualifies(self, score):
        """True if the score makes the table (or the table isn't full).

        A scoreless run never counts - a 0 is not a high score, even
        when the table still has empty slots.
        """
        if score <= 0:
            return False
        rows = self.top()
        return len(rows) < config.SCORE_TABLE_SIZE or score > rows[-1][1]

    def best(self):
        rows = self.top(1)
        return rows[0][1] if rows else 0
