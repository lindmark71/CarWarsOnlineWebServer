"""
Adds games.action_time_limit_seconds: how long the game waits, after the last action, for the next player to choose a speed, move or
fire before that player is skipped. A whole number of seconds: one of the Create Game dialog's choices (30 seconds to 1 week);
NULL (the default) means no limit - wait forever. ("Action", not "turn": a turn means something else in Car Wars.)
Renames the column from its first name, turn_timeout_seconds, if a database already has that. Safe to run more than once.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'carwars.db')


def migrate():
    if not os.path.exists(DB_PATH):
        print('Database not found. Run create_database.py first.')
        return
    conn = sqlite3.connect(DB_PATH)
    existing = [row[1] for row in conn.execute('PRAGMA table_info(games)').fetchall()]
    if 'action_time_limit_seconds' in existing:
        print('Nothing to migrate - "action_time_limit_seconds" column already exists.')
    elif 'turn_timeout_seconds' in existing:
        conn.execute('ALTER TABLE games RENAME COLUMN turn_timeout_seconds TO action_time_limit_seconds')
        conn.commit()
        print('Column "turn_timeout_seconds" renamed to "action_time_limit_seconds".')
    else:
        conn.execute('ALTER TABLE games ADD COLUMN action_time_limit_seconds INTEGER DEFAULT NULL')
        conn.commit()
        print('Migration complete. Column "action_time_limit_seconds" added to games table (NULL: no limit).')
    conn.close()


if __name__ == '__main__':
    migrate()
