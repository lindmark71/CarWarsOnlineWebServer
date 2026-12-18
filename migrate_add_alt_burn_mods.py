"""
Adds games.alt_burn_mods: 1 when the game uses the Optional Fire Rules ("burn mods", rulebook p.43 - fire modifiers that add up and
burn on for some turns, rolled on 2d), 0 (the default) for the standard fire rules. Safe to run more than once.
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
    if 'alt_burn_mods' not in existing:
        conn.execute('ALTER TABLE games ADD COLUMN alt_burn_mods INTEGER NOT NULL DEFAULT 0')
        conn.commit()
        print('Migration complete. Column "alt_burn_mods" added to games table (default 0: standard fire rules).')
    else:
        print('Nothing to migrate - "alt_burn_mods" column already exists.')
    conn.close()


if __name__ == '__main__':
    migrate()
