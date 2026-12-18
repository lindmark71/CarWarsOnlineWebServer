"""
Adds dropped_images.z_layer: whether a dropped image is drawn beneath the cars (-1: mines, spikes, oil, debris, obstacles...)
or above them (+1: smoke, flame clouds, tear gas). map_renderer.py draws in layers: the map, things beneath the cars,
the cars, the maneuver ghost, then things above the cars. Safe to run more than once.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'carwars.db')

ABOVE_CARS = ('smoke.bmp', 'flame_cloud.bmp', 'tear_gas.bmp')    # clouds hang over the cars; everything else lies on the road


def migrate():
    if not os.path.exists(DB_PATH):
        print('Database not found. Run create_database.py first.')
        return
    conn = sqlite3.connect(DB_PATH)
    existing = [row[1] for row in conn.execute('PRAGMA table_info(dropped_images)').fetchall()]
    if 'z_layer' not in existing:
        conn.execute('ALTER TABLE dropped_images ADD COLUMN z_layer INTEGER NOT NULL DEFAULT -1')
        print('Column "z_layer" added to dropped_images (default -1: beneath the cars).')
    else:
        print('Column "z_layer" already exists.')
    for name in ABOVE_CARS:
        conn.execute('UPDATE dropped_images SET z_layer = 1 WHERE name = ?', (name,))
    conn.commit()
    for name, z in conn.execute('SELECT name, z_layer FROM dropped_images ORDER BY z_layer DESC, name'):
        print(f"  {'above' if z > 0 else 'beneath'} cars: {name}")
    conn.close()


if __name__ == '__main__':
    migrate()
